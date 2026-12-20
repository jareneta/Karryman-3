"""Karryman · réplica del S&P 500 con las 10 mayores empresas por capitalización (docs/V24_TOP10_REPLICA.md). Descriptivo. Requiere SEC_CONTACT."""
import argparse
import json
import os
import time

import numpy as np
import pandas as pd

import sec_fundamentals as sec
import v24_backtest as vb
import v24_fund2 as f2
import v24_fundamentales as fu
import v24_regimen as rg
from sic_coverage import base_ticker

N = 10
MAX_CAP = 1.0e13
FEE = 0.001
WINS = [('2011_2014', ('2011-01-01', '2014-12-31')), ('2015_2020', rg.S1), ('2021_2026', rg.S2), ('todo', ('2011-01-01', rg.END_2015))]


def top_n(cap, n=N):
    """Matriz booleana con las n mayores capitalizaciones de cada fecha."""
    rank = cap.rank(axis=1, ascending=False, method='first')
    return (rank <= n) & cap.notna()


def weights(sel, cap, fwd, cap_weighted=True):
    w = (cap.where(sel) if cap_weighted else sel.astype(float).where(sel)).where(fwd.notna())
    return w.div(w.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)


def returns(w, fwd, fee=FEE):
    turn = w.diff().abs().sum(axis=1)
    turn.iloc[0] = w.iloc[0].sum()
    gross = (w * fwd.fillna(0.0)).sum(axis=1).where(w.sum(axis=1) > 0)
    return gross - fee * turn, turn


def metrics(r, spy):
    r, s = r.dropna(), spy.reindex(r.dropna().index)
    if len(r) < 6:
        return {}
    st = fu.stats(r)
    b = np.cov(r, s)[0, 1] / np.var(s, ddof=1)
    st.update({'vol_anual_pct': round(float(r.std() * np.sqrt(12) * 100), 1), 'beta_vs_spy': round(float(b), 2), 'correlacion_vs_spy': round(float(np.corrcoef(r, s)[0, 1]), 3),
               'error_seguimiento_anual_pct': round(float((r - s).std() * np.sqrt(12) * 100), 1)})
    return st


def run(close, raw, member, spy, fund, volume=None):
    sig = fu.month_ends(close.index[close.index >= '2010-11-01'])
    sig = sig[(sig >= pd.Timestamp('2010-12-31')) & (sig <= pd.Timestamp(rg.END_2015))]
    cols = list(close.columns)
    sh = pd.DataFrame(np.nan, index=sig, columns=cols)
    for c in cols:
        rows = (fund.get(c) or fund.get(base_ticker(c)) or {}).get('rows')
        if rows:
            sh[c] = f2.shares_daily(rows, sig).to_numpy()
    rawp = raw.reindex(columns=cols).reindex(sig, method='ffill', tolerance=pd.Timedelta(days=5))
    mem = member.reindex(index=sig, columns=cols).fillna(False).astype(bool)
    cap = (rawp * sh).where(mem & close.reindex(sig).notna())
    cap = cap.where(cap <= MAX_CAP)                                  # capitalización imposible (> 10 billones) = dato erróneo
    fwd, keep = fu.forward_returns(close, list(sig))
    cap, mem = cap.reindex(fwd.index), mem.reindex(fwd.index)
    spy_r = pd.Series({d: spy.iloc[min(spy.index.get_loc(x), len(spy) - 1)] / spy.iloc[spy.index.get_loc(e)] - 1 for d, e, x in keep})
    sel = top_n(cap)
    out = {'cobertura_capitalizacion_pct': round(float(cap.notna().to_numpy().sum() / max(mem.to_numpy().sum(), 1) * 100), 1), 'ventanas': {}}
    rc, tc = returns(weights(sel, cap, fwd, True), fwd)
    re, te = returns(weights(sel, cap, fwd, False), fwd)
    share = (cap.where(sel).sum(axis=1) / cap.sum(axis=1)) * 100
    for name, (a, b) in WINS:
        ix = fwd.index[(fwd.index >= pd.Timestamp(a)) & (fwd.index <= pd.Timestamp(b))]
        out['ventanas'][name] = {'Top10_cap': metrics(rc[ix], spy_r[ix]), 'Top10_igual': metrics(re[ix], spy_r[ix]), 'SPY': fu.stats(spy_r[ix]),
                                 'rotacion_media_mensual_pct': round(float(tc[ix].mean() * 100), 1), 'cuota_top10_en_capitalizacion_con_datos_pct': round(float(share[ix].mean()), 1)}
    ix = fwd.index[(fwd.index >= pd.Timestamp('2011-01-01'))]
    sample = {}
    for d in ('2011-01-31', '2015-01-30', '2018-12-31', '2021-12-31', '2024-12-31', '2026-09-30'):
        t = cap.index[cap.index.get_indexer([pd.Timestamp(d)], method='nearest')[0]]
        sample[str(t.date())] = [f'{c} ({cap.loc[t, c] / 1e9:.0f} mil M$)' for c in cap.loc[t].nlargest(N).index]
    out['top10_en_fechas_de_muestra'] = sample
    if volume is not None:
        dv = (close * volume).where(member.reindex(index=close.index, columns=close.columns).fillna(False)).rolling(20, min_periods=10).mean().reindex(sig).reindex(fwd.index)
        miss = {}
        for d in sample:
            tt = pd.Timestamp(d)
            big = dv.loc[tt].nlargest(20).index
            miss[d] = [c for c in big if pd.isna(cap.loc[tt, c])][:12]
        out['diagnostico_grandes_por_volumen_sin_capitalizacion'] = miss
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', default='snapshot-2026-11')
    ap.add_argument('--output', default='data/v24_top10.json')
    a = ap.parse_args()
    t0 = time.time()
    paths, sha = vb.download_sp500data(a.tag)
    p, member, bench, info = vb.load_sp500data(paths['prices.parquet'], paths['membership_intervals.parquet'], start='2009-06-01', end=rg.END_2015)
    close = p['close']
    raw = f2.raw_closes(paths['prices.parquet'], '2010-06-01', rg.END_2015)
    bases = sorted({base_ticker(c) for c in close.columns})
    fund, _ = sec.fetch_many(bases)
    splits = f2.load_splits(paths['prices.parquet'])
    fund = f2.fund_by_label(fund, list(close.columns), splits)
    out = {'commit': os.environ.get('GITHUB_SHA'), 'registro': 'docs/V24_TOP10_REPLICA.md', 'datos': {'tag': a.tag, 'sha256': sha}, 'universo': info}
    out.update(run(close, raw, member, bench.reindex(close.index).ffill(), fund, p['volume']))
    out['splits_verificacion'] = {k: [(str(d.date()), r) for d, r in splits.get(k, []) if d >= pd.Timestamp('2009-01-01')] for k in ('AAPL', 'C', 'GE', 'NVDA', 'TSLA', 'GOOGL')}
    print('RESUMEN_TOP10 ' + json.dumps(out, default=float), flush=True)
    os.makedirs(os.path.dirname(a.output) or '.', exist_ok=True)
    json.dump(out, open(a.output, 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
