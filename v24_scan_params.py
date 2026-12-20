"""Karryman · barrido de 32 parámetros con relación con la rentabilidad futura (docs/V24_BARRIDO_PARAMETROS.md). Investigación. Requiere SEC_CONTACT."""
import argparse
import json
import math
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
from v24_scan import bh

PERIODS = {'descubrimiento_2015_2020': rg.S1, 'replicacion1_2021_2026': rg.S2, 'replicacion2_2011_2014': ('2011-01-01', '2014-12-31')}
MIN_N = 30
PRICE = ['mom_12_1', 'mom_6_1', 'mom_3', 'ret_1m', 'dist_max_252', 'vol_60', 'max_ret_21', 'amihud_60', 'log_vol_dolares_60', 'precio_sma200', 'vol_21_252', 'precio_sma50', 'dias_al_alza_60']
FUND = ['rev_yoy', 'rev_accel', 'om', 'gm', 'om_chg', 'gm_chg', 'ni_margin', 'cfo_margin', 'dil_chg', 'lev', 'cash_assets', 'rev_streak', 'roa']
VAL = ['ep', 'sp', 'cfo_yield', 'devengos', 'log_cap', 'rot_activos']
ALL = PRICE + FUND + VAL


def price_features(close, volume, sig):
    """Parámetros de precio y volumen con datos hasta el cierre de cada fecha de señal."""
    ret = close.pct_change()
    dv = close * volume
    f = {'mom_12_1': close.shift(21) / close.shift(252) - 1, 'mom_6_1': close.shift(21) / close.shift(126) - 1, 'mom_3': close / close.shift(63) - 1,
         'ret_1m': close / close.shift(21) - 1, 'dist_max_252': close / close.rolling(252, min_periods=200).max() - 1,
         'vol_60': ret.rolling(60, min_periods=40).std(), 'max_ret_21': ret.rolling(21, min_periods=15).max(),
         'amihud_60': (ret.abs() / dv.replace(0, np.nan)).rolling(60, min_periods=40).mean(),
         'log_vol_dolares_60': np.log(dv.rolling(60, min_periods=40).mean().replace(0, np.nan)), 'precio_sma200': close / close.rolling(200).mean() - 1,
         'vol_21_252': volume.rolling(21, min_periods=15).mean() / volume.rolling(252, min_periods=200).mean(), 'precio_sma50': close / close.rolling(50).mean() - 1,
         'dias_al_alza_60': (ret > 0).astype(float).where(ret.notna()).rolling(60, min_periods=40).mean()}
    return {k: v.reindex(sig) for k, v in f.items()}


def fund_features(fund, raw, close, sig):
    """Parámetros fundamentales, de valoración y de tamaño (datos públicos a cada fecha)."""
    cols = list(close.columns)
    feats = {k: pd.DataFrame(np.nan, index=sig, columns=cols) for k in sec.FEATURES}
    ttm = {k: pd.DataFrame(np.nan, index=sig, columns=cols) for k in f2.TTM_COLS}
    shares = pd.DataFrame(np.nan, index=sig, columns=cols)
    for c in cols:
        rows = (fund.get(c) or fund.get(base_ticker(c)) or {}).get('rows')
        if not rows:
            continue
        d, v = sec.fund_features(rows, sig)
        for k in sec.FEATURES:
            feats[k][c] = d[k].where(pd.Series(v, index=sig)).to_numpy()
        t = f2.ttm_daily(rows, sig)
        for k in f2.TTM_COLS:
            ttm[k][c] = t[k].to_numpy()
        shares[c] = f2.shares_daily(rows, sig).to_numpy()
    rawp = raw.reindex(columns=cols).reindex(sig, method='ffill', tolerance=pd.Timedelta(days=5))
    cap = (rawp * shares).where(lambda x: x <= 1.0e13)
    ep = (ttm['ttm_ni'] / cap).where(ttm['ttm_ni'] > 0)
    out = {k: feats[k] for k in ('rev_yoy', 'rev_accel', 'om', 'gm', 'om_chg', 'gm_chg', 'ni_margin', 'cfo_margin', 'dil_chg', 'lev', 'cash_assets', 'rev_streak')}
    out['roa'] = ttm['ttm_ni'] / ttm['assets']
    out.update({'ep': ep, 'sp': (ttm['ttm_rev'] / cap).where(ttm['ttm_rev'] > 0), 'cfo_yield': ttm['ttm_cfo'] / cap, 'devengos': (ttm['ttm_ni'] - ttm['ttm_cfo']) / ttm['assets'],
                'log_cap': np.log(cap.where(cap > 0)), 'rot_activos': ttm['ttm_rev'] / ttm['assets']})
    return out


def test_series(s):
    s = s.dropna()
    n = len(s)
    if n < 12 or s.std() == 0:
        return {'n': int(n), 'media': float(s.mean()) if n else None, 't': None, 'p': None}
    t = float(s.mean() / s.std() * math.sqrt(n))
    return {'n': int(n), 'media': round(float(s.mean()), 5), 't': round(t, 2), 'p': round(math.erfc(abs(t) / math.sqrt(2)), 5)}


def spread_series(x, fwd):
    q5, q1 = fu.quintiles(x)
    return fwd.where(q5).mean(axis=1) - fwd.where(q1).mean(axis=1)


def evaluate(chars, fwd, mem):
    """chars: dict nombre -> DataFrame (señal x acciones). Devuelve por parámetro y periodo la media del IC y del spread con su t y p."""
    res = {}
    for name, x in chars.items():
        x = x.reindex(fwd.index).where(mem.reindex(fwd.index))
        ic = fu.ic_series(x, fwd, MIN_N)
        sp = spread_series(x.where(x.notna().sum(axis=1) >= MIN_N), fwd)
        res[name] = {}
        for pn, (a, b) in PERIODS.items():
            ix = fwd.index[(fwd.index >= pd.Timestamp(a)) & (fwd.index <= pd.Timestamp(b))]
            res[name][pn] = {'ic': test_series(ic.reindex(ix)), 'spread': test_series(sp.reindex(ix))}
    return res


def decide(res):
    names = list(res)
    d = 'descubrimiento_2015_2020'
    p = [res[n][d]['ic']['p'] if res[n][d]['ic']['p'] is not None else np.nan for n in names]
    rej = bh(p, 0.05)
    cands = [n for n, r in zip(names, rej) if r]
    out = {'n_parametros': len(names), 'candidatos_BH_descubrimiento': cands, 'tabla': res, 'decision': {}}
    robust = []
    for n in cands:
        a, b, c = res[n][d], res[n]['replicacion1_2021_2026'], res[n]['replicacion2_2011_2014']
        sg = np.sign(a['ic']['media'])
        z = b['ic']['t']
        p1 = (math.erfc(abs(z) / math.sqrt(2)) / 2) if z is not None and np.sign(z) == sg else 1.0
        rep = bool(np.sign(b['ic']['media']) == sg and p1 < 0.05 / max(len(cands), 1) and np.sign(c['ic']['media'] or 0) == sg and np.sign(c['spread']['media'] or 0) == sg)
        positive = bool(sg > 0 and all(res[n][k]['ic']['media'] > 0 and res[n][k]['spread']['media'] > 0 for k in PERIODS))
        big = bool(a['spread']['media'] is not None and a['spread']['media'] >= 0.002 and b['spread']['media'] >= 0.002)
        out['decision'][n] = {'signo_descubrimiento': int(sg), 'p_unilateral_replicacion1': round(p1, 5), 'replicado': rep, 'positivo_en_los_tres_periodos': positive, 'spread_ge_0.20pct': big,
                              'relacion_positiva_robusta': bool(rep and positive and big)}
        if rep and positive and big:
            robust.append(n)
    out['relacion_positiva_robusta'] = robust
    out['top5_por_periodo_no_interpretar'] = {pn: sorted([(n, res[n][pn]['ic']['t']) for n in names if res[n][pn]['ic']['t'] is not None], key=lambda z: -abs(z[1]))[:5] for pn in PERIODS}
    return out


def run(close, volume, raw, member, fund):
    sig = fu.month_ends(close.index[close.index >= '2010-11-01'])
    sig = sig[(sig >= pd.Timestamp('2010-12-31')) & (sig <= pd.Timestamp(rg.END_2015))]
    chars = {**price_features(close, volume, sig), **fund_features(fund, raw, close, sig)}
    fwd, _ = fu.forward_returns(close, list(sig))
    mem = member.reindex(index=sig, columns=close.columns).fillna(False).astype(bool).reindex(fwd.index) & close.reindex(sig).notna().reindex(fwd.index)
    res = evaluate({k: chars[k] for k in ALL}, fwd, mem)
    out = decide(res)
    out['cobertura_media_por_parametro_pct'] = {k: round(float(chars[k].reindex(fwd.index).where(mem).notna().to_numpy().sum() / max(mem.to_numpy().sum(), 1) * 100), 1) for k in ALL}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', default='snapshot-2026-11')
    ap.add_argument('--output', default='data/v24_scan_params.json')
    a = ap.parse_args()
    t0 = time.time()
    paths, sha = vb.download_sp500data(a.tag)
    p, member, bench, info = vb.load_sp500data(paths['prices.parquet'], paths['membership_intervals.parquet'], start='2009-06-01', end=rg.END_2015)
    close = p['close']
    raw = f2.raw_closes(paths['prices.parquet'], '2010-06-01', rg.END_2015)
    fund, _ = sec.fetch_many(sorted({base_ticker(c) for c in close.columns}))
    fund = f2.fund_by_label(fund, list(close.columns), f2.load_splits(paths['prices.parquet']))
    print(f'SEC listo · {time.time()-t0:.0f}s', flush=True)
    out = {'commit': os.environ.get('GITHUB_SHA'), 'registro': 'docs/V24_BARRIDO_PARAMETROS.md', 'datos': {'tag': a.tag, 'sha256': sha}, 'universo': info}
    out.update(run(close, p['volume'], raw, member, fund))
    print('RESUMEN_BARRIDO ' + json.dumps({k: v for k, v in out.items() if k != 'tabla'}, default=float), flush=True)
    os.makedirs(os.path.dirname(a.output) or '.', exist_ok=True)
    json.dump(out, open(a.output, 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
