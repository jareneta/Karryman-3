"""Karryman · H18 (calidad a precio razonable) y H19 (calidad de beneficios) según docs/V24_H18_H19_VALORACION_Y_CALIDAD.md.
Investigación únicamente. Requiere SEC_CONTACT."""
import argparse
import json
import os
import time

import numpy as np
import pandas as pd

import sec_fundamentals as sec
import v24_backtest as vb
import v24_fundamentales as fu
import v24_hipotesis as vh
import v24_regimen as rg
from sic_coverage import base_ticker

K = 19
N_PERM = 1000
TTM_STALE = 200
S1, S2, FULL = rg.S1, rg.S2, rg.FULL_2015
REP = ('2011-01-01', '2014-12-31')
TTM_COLS = ['ttm_rev', 'ttm_ni', 'ttm_cfo', 'sh', 'assets']


def _d(s):
    return pd.Timestamp(s)


def ttm_table(rows):
    """TTM (cuatro trimestres consecutivos) con la fecha en que ya es público."""
    rows = sorted(rows, key=lambda r: r['end'])
    out = []
    for i in range(3, len(rows)):
        w = rows[i - 3:i + 1]
        ends = [_d(r['end']) for r in w]
        gaps = [(ends[j + 1] - ends[j]).days for j in range(3)]
        if not (240 <= (ends[3] - ends[0]).days <= 300 and all(60 <= g <= 130 for g in gaps)):
            continue
        rec, filed = {'end': rows[i]['end']}, []
        for k, name in (('rev', 'ttm_rev'), ('ni', 'ttm_ni'), ('cfo', 'ttm_cfo')):
            vals = [r.get(k) for r in w]
            if all(v is not None and not (isinstance(v, float) and np.isnan(v)) for v in vals):
                rec[name] = float(sum(vals))
                filed += [r.get(k + '_filed') for r in w if r.get(k + '_filed')]
        last = rows[i]
        rec['sh'] = last.get('sh') if last.get('sh') and last['sh'] > 0 else np.nan
        rec['assets'] = last.get('assets') if last.get('assets') and last['assets'] > 0 else np.nan
        for k in ('sh', 'assets'):
            if last.get(k + '_filed'):
                filed.append(last[k + '_filed'])
        if not filed:
            continue
        rec['avail'] = max(filed)
        out.append(rec)
    return pd.DataFrame(out)


def ttm_daily(rows, index, stale=TTM_STALE):
    t = ttm_table(rows)
    if t.empty:
        return pd.DataFrame(np.nan, index=index, columns=TTM_COLS)
    for c in TTM_COLS:
        if c not in t:
            t[c] = np.nan
    t['ts'] = pd.to_datetime(t['avail']) + pd.offsets.BDay(1)
    t = t.sort_values('ts').drop_duplicates('ts', keep='last').set_index('ts')
    d = t[TTM_COLS].reindex(index, method='ffill')
    last = pd.Series(t.index, index=t.index).reindex(index, method='ffill')
    age = (pd.Series(index, index=index) - last).dt.days
    d.loc[~(age <= stale).fillna(False).to_numpy(bool)] = np.nan
    return d


def shares_daily(rows, index, stale=TTM_STALE):
    """Acciones medias diluidas vigentes (último trimestre presentado, desde el día hábil siguiente), sin exigir cuatro trimestres completos."""
    pts = [(pd.Timestamp(r['sh_filed']) + pd.offsets.BDay(1), float(r['sh'])) for r in rows
           if r.get('sh') is not None and r.get('sh_filed') and r['sh'] == r['sh'] and r['sh'] > 0]
    if not pts:
        return pd.Series(np.nan, index=index)
    t = pd.Series(dict(sorted(pts))).groupby(level=0).last()
    v = t.reindex(index, method='ffill')
    last = pd.Series(t.index, index=t.index).reindex(index, method='ffill')
    age = (pd.Series(index, index=index) - last).dt.days
    return v.where((age <= stale).fillna(False).to_numpy(bool))


def variables(ttm, raw):
    """ttm: dict nombre -> DataFrame (fechas x acciones); raw: cierre sin ajustar en las mismas fechas."""
    cap = raw * ttm['sh']
    ep = (ttm['ttm_ni'] / cap).where(ttm['ttm_ni'] > 0)
    sp = (ttm['ttm_rev'] / cap).where(ttm['ttm_rev'] > 0)
    acc = (ttm['ttm_ni'] - ttm['ttm_cfo']) / ttm['assets']
    return ep, sp, acc


def top_frac(x, frac=0.2, high=True):
    q = x.quantile(1 - frac if high else frac, axis=1)
    return (x.ge(q, axis=0) if high else x.le(q, axis=0)) & x.notna()


def perm_vs_pool(sel, pool, fwd, n=N_PERM, seed=11):
    rng = np.random.default_rng(seed)
    arrs = []
    for d in sel.index.intersection(fwd.index):
        f = fwd.loc[d].to_numpy(float)
        p = pool.loc[d].to_numpy(bool) & ~np.isnan(f)
        s = sel.loc[d].to_numpy(bool) & p
        if s.sum() >= 5:
            fp = f[p]
            arrs.append((fp, int(s.sum()), float(f[s].mean() - fp.mean())))
    if not arrs:
        return None
    obs = np.mean([a[2] for a in arrs])
    cnt = sum(np.mean([f[rng.permutation(len(f))[:k]].mean() - f.mean() for f, k, _ in arrs]) >= obs for _ in range(n))
    return round((cnt + 1) / (n + 1), 4), round(float(obs), 5)


def evaluate(sel, uni, fwd, spy_r, segs, full, level, alt=None, fee=fu.FEE):
    """Cartera `sel` frente al universo `uni`, SPY y (opcional) una cartera alternativa `alt`, por tramos y en el periodo completo."""
    rs, gs = fu.net_series(sel, fwd, fee)
    ru, _ = fu.net_series(uni, fwd, fee)
    ra = fu.net_series(alt, fwd, fee)[0] if alt is not None else None
    res = {'ventanas': {}}
    for name, (a, b) in segs + [('todo', full)]:
        ix = fwd.index[(fwd.index >= _d(a)) & (fwd.index <= _d(b))]
        if len(ix) < 6:
            continue
        w = {'cartera_neta': fu.stats(rs[ix]), 'cartera_bruta': fu.stats(gs[ix]), 'universo_neto': fu.stats(ru[ix]), 'spy': fu.stats(spy_r[ix]),
             'exceso_vs_universo_mensual_medio': round(float((rs[ix] - ru[ix]).mean()), 5), 'n_cartera_medio': round(float(sel.reindex(ix).sum(axis=1).mean()), 1),
             'n_universo_medio': round(float(uni.reindex(ix).sum(axis=1).mean()), 1)}
        if ra is not None:
            w['alternativa_neta'] = fu.stats(ra[ix])
            w['cartera_menos_alternativa_mensual_medio'] = round(float((rs[ix] - ra[ix]).mean()), 5)
        res['ventanas'][name] = w
    ix = fwd.index[(fwd.index >= _d(full[0])) & (fwd.index <= _d(full[1]))]
    if len(ix) >= 12:
        lo, hi, mean = vh.boot_ci((rs[ix] - ru[ix]).dropna(), level)
        lo2, hi2, mean2 = vh.boot_ci((rs[ix] - spy_r[ix]).dropna(), level)
        res['ic_exceso_vs_universo'] = {'ic': [lo, hi], 'media': mean, 'nivel': level}
        res['ic_exceso_vs_spy'] = {'ic': [lo2, hi2], 'media': mean2}
        res['permutacion'] = perm_vs_pool(sel.reindex(ix), uni.reindex(ix), fwd.loc[ix])
    return res


def _beats(V, res):
    """CAGR neta mayor que SPY, IC de la diferencia con límite inferior > 0 y Sharpe no peor (falso si la cartera está vacía)."""
    w = V.get('todo')
    if not w or not w['cartera_neta'] or 'ic_exceso_vs_spy' not in res:
        return False
    return bool(w['cartera_neta']['cagr_pct'] > w['spy']['cagr_pct'] and res['ic_exceso_vs_spy']['ic'][0] > 0 and w['cartera_neta']['sharpe'] >= w['spy']['sharpe'])


def build(close, raw, member, spy, fund, sig):
    cols = list(close.columns)
    base = {c: base_ticker(c) for c in cols}
    feats = {k: pd.DataFrame(np.nan, index=sig, columns=cols) for k in sec.FEATURES}
    valid = pd.DataFrame(False, index=sig, columns=cols)
    ttm = {k: pd.DataFrame(np.nan, index=sig, columns=cols) for k in TTM_COLS}
    for c in cols:
        rows = (fund.get(c) or fund.get(base[c]) or {}).get('rows')
        if not rows:
            continue
        d, v = sec.fund_features(rows, sig)
        for k in sec.FEATURES:
            feats[k][c] = d[k].to_numpy()
        valid[c] = v
        t = ttm_daily(rows, sig)
        for k in TTM_COLS:
            ttm[k][c] = t[k].to_numpy()
    mem = member.reindex(index=sig, columns=cols).fillna(False).astype(bool)
    px = close.reindex(sig).notna()
    sc, _ = fu.score(fu.criteria(feats), valid)
    sc = sc.where(mem & px)
    rawp = raw.reindex(columns=cols).reindex(sig, method='ffill', tolerance=pd.Timedelta(days=5))
    ep, sp, acc = variables(ttm, rawp)
    ep, sp, acc = (x.where(mem & px) for x in (ep, sp, acc))
    return sc, ep, sp, acc, mem


def run(close, raw, member, spy, fund, level_k=K, n_perm=N_PERM):
    level = 1 - 0.05 / level_k
    sig = fu.month_ends(close.index[close.index >= '2010-11-01'])
    sig = sig[(sig >= pd.Timestamp('2010-12-31')) & (sig <= pd.Timestamp(rg.END_2015))]
    sc, ep, sp, acc, mem = build(close, raw, member, spy, fund, sig)
    fwd, keep = fu.forward_returns(close, list(sig))
    al = lambda x: x.reindex(fwd.index)
    sc, ep, sp, acc, mem = (al(x) for x in (sc, ep, sp, acc, mem))
    spy_r = pd.Series({d: spy.iloc[min(spy.index.get_loc(x), len(spy) - 1)] / spy.iloc[spy.index.get_loc(e)] - 1 for d, e, x in keep})
    q5 = fu.quintiles(sc)[0]
    uni18 = sc.notna()
    pool_ep = sc.notna() & ep.notna()
    med = ep.where(pool_ep).median(axis=1)
    cheap = pool_ep & ep.ge(med, axis=0)
    qv, qe = q5 & cheap, q5 & pool_ep & ~cheap
    segs, full = [('S1_2015_2020', S1), ('S2_2021_2026', S2)], FULL
    out = {'cobertura': {n: {'puntuados_pct': round(float(uni18.loc[(uni18.index >= _d(a)) & (uni18.index <= _d(b))].to_numpy().sum() / max(mem.loc[(mem.index >= _d(a)) & (mem.index <= _d(b))].to_numpy().sum(), 1) * 100), 1),
                              'con_valoracion_pct': round(float(ep.notna().loc[(ep.index >= _d(a)) & (ep.index <= _d(b))].to_numpy().sum() / max(mem.loc[(mem.index >= _d(a)) & (mem.index <= _d(b))].to_numpy().sum(), 1) * 100), 1),
                              'con_devengos_pct': round(float(acc.notna().loc[(acc.index >= _d(a)) & (acc.index <= _d(b))].to_numpy().sum() / max(mem.loc[(mem.index >= _d(a)) & (mem.index <= _d(b))].to_numpy().sum(), 1) * 100), 1)}
                      for n, (a, b) in segs + [('todo', full), ('replica_2011_2014', REP)]}}
    # H18
    h18 = evaluate(qv, uni18, fwd, spy_r, segs, full, level, alt=qe)
    V = h18['ventanas']
    v1 = bool(all(V.get(s, {}).get('exceso_vs_universo_mensual_medio', -1) > 0 for s, _ in segs) and h18.get('ic_exceso_vs_universo', {'ic': [-1]})['ic'][0] > 0)
    v2 = bool(all(V.get(s, {}).get('cartera_menos_alternativa_mensual_medio', -1) > 0 for s, _ in segs))
    v3 = bool(h18['permutacion'] and h18['permutacion'][0] < 0.05 / level_k)
    beat = _beats(V, h18)
    h18['criterios'] = {'V1_exceso_neto': v1, 'V2_la_valoracion_aporta': v2, 'V3_permutacion': v3, 'calidad_a_precio_razonable_rinde_mas': bool(v1 and v2 and v3), 'supera_al_sp500': bool(v1 and v2 and v3 and beat)}
    h18['descriptivo_no_decide'] = {'replica_2011_2014': evaluate(qv, uni18, fwd, spy_r, [], REP, 0.95, alt=qe)['ventanas'],
                                    'barata_sin_calidad_ep_quintil': evaluate(top_frac(ep.where(mem)), ep.where(mem).notna(), fwd, spy_r, segs, full, level)['ventanas'],
                                    'barata_sin_calidad_ventas_quintil': evaluate(top_frac(sp.where(mem)), sp.where(mem).notna(), fwd, spy_r, segs, full, level)['ventanas']}
    # H19
    uni19 = acc.notna()
    lowacc, highacc = top_frac(acc, 0.2, high=False), top_frac(acc, 0.2, high=True)
    h19 = evaluate(lowacc, uni19, fwd, spy_r, segs, full, level, alt=highacc)
    H = h19['ventanas']
    rep = evaluate(lowacc, uni19, fwd, spy_r, [], REP, 0.95, alt=highacc)
    a1 = bool(all(H.get(s, {}).get('exceso_vs_universo_mensual_medio', -1) > 0 for s, _ in segs) and h19.get('ic_exceso_vs_universo', {'ic': [-1]})['ic'][0] > 0)
    a2 = bool(rep.get('ic_exceso_vs_universo') and rep['ventanas'].get('todo', {}).get('exceso_vs_universo_mensual_medio', -1) > 0 and rep['ic_exceso_vs_universo']['ic'][0] > 0)
    a3 = bool(h19['permutacion'] and h19['permutacion'][0] < 0.05 / level_k)
    beat19 = _beats(H, h19)
    h19['replica_2011_2014'] = rep
    h19['criterios'] = {'A1_2015_2026': a1, 'A2_replica_2011_2014': a2, 'A3_permutacion': a3, 'existe_prima_calidad_de_beneficios': bool(a1 and a2 and a3), 'supera_al_sp500': bool(a1 and a2 and a3 and beat19)}
    out['H18'], out['H19'] = h18, h19
    return out


def splits_from_frame(d):
    """{ticker: [(fecha, razón)]} a partir de un DataFrame con date, ticker, stock_splits (4.0 = 4 por 1; 0.1 = contrasplit 1 por 10)."""
    d = d[d['stock_splits'].notna() & (d['stock_splits'] > 0) & (d['stock_splits'] != 1)]
    out = {}
    for dt, t, r in d.sort_values('date')[['date', 'ticker', 'stock_splits']].itertuples(index=False):
        out.setdefault(t, []).append((pd.Timestamp(dt), float(r)))
    return out


def load_splits(path):
    return splits_from_frame(pd.read_parquet(path, columns=['date', 'ticker', 'stock_splits']))


def split_after(splits, date):
    """Producto de las razones de los splits posteriores a `date` (a unidades de hoy)."""
    f = 1.0
    for dt, r in splits or []:
        if dt > pd.Timestamp(date):
            f *= r
    return f


def adjust_rows(rows, splits):
    """Pone BPA y acciones medias en unidades actuales (el precio del archivo ya está ajustado por splits):
    BPA / razón posterior a su presentación; acciones x razón posterior a su presentación."""
    if not splits:
        return rows
    out = []
    for r in rows:
        r = dict(r)
        if r.get('eps') is not None and r.get('eps_filed'):
            r['eps'] = r['eps'] / split_after(splits, r['eps_filed'])
        if r.get('sh') is not None and r.get('sh_filed'):
            r['sh'] = r['sh'] * split_after(splits, r['sh_filed'])
        out.append(r)
    return out


def fund_by_label(fund, cols, splits):
    """Fundamentales por etiqueta de columna con BPA y acciones ajustados por los splits de esa etiqueta."""
    out = {}
    for c in cols:
        d = fund.get(base_ticker(c))
        if d and d.get('rows'):
            out[c] = {**d, 'rows': adjust_rows(d['rows'], splits.get(c))}
    return out


def raw_closes(path, start, end):
    d = pd.read_parquet(path, columns=['date', 'ticker', 'close'], filters=[('date', '>=', pd.Timestamp(start)), ('date', '<=', pd.Timestamp(end))])
    return d.dropna().pivot(index='date', columns='ticker', values='close').sort_index()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', default='snapshot-2026-11')
    ap.add_argument('--output', default='data/v24_fund2.json')
    a = ap.parse_args()
    t0 = time.time()
    paths, sha = vb.download_sp500data(a.tag)
    p, member, bench, info = vb.load_sp500data(paths['prices.parquet'], paths['membership_intervals.parquet'], start='2009-06-01', end=rg.END_2015)
    close = p['close']
    raw = raw_closes(paths['prices.parquet'], '2010-06-01', rg.END_2015)
    bases = sorted({base_ticker(c) for c in close.columns})
    fund, _ = sec.fetch_many(bases)
    fund = fund_by_label(fund, list(close.columns), load_splits(paths['prices.parquet']))
    print(f'SEC: {sum(1 for v in fund.values() if v.get("rows"))} etiquetas con filas · {time.time()-t0:.0f}s', flush=True)
    out = {'commit': os.environ.get('GITHUB_SHA'), 'registro': 'docs/V24_H18_H19_VALORACION_Y_CALIDAD.md', 'datos': {'tag': a.tag, 'sha256': sha}, 'universo': info}
    out.update(run(close, raw, member, bench.reindex(close.index).ffill(), fund))
    print('RESUMEN_H18_H19 ' + json.dumps(out, default=float), flush=True)
    os.makedirs(os.path.dirname(a.output) or '.', exist_ok=True)
    json.dump(out, open(a.output, 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
