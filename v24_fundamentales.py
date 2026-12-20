"""Karryman · H17, fundamentales buenos y éxito de la acción según docs/V24_H17_FUNDAMENTALES.md.
Investigación únicamente. Requiere V24_REGIMEN=2015 y la variable SEC_CONTACT (contacto para la cabecera de la SEC)."""
import argparse
import json
import os
import time

import numpy as np
import pandas as pd

import sec_fundamentals as sec
import v24_backtest as vb
import v24_h5 as h5
import v24_hipotesis as vh
import v24_regimen as rg
from sic_coverage import base_ticker

K = 17
FEE = 0.001
N_PERM = 1000
MIN_EVAL = 6
CRIT = ['ing_10', 'margen_op_10', 'ni_pos', 'cfo_pos', 'bpa_crece', 'dilucion_2', 'calidad_ni_cfo', 'margen_no_cae']


def month_ends(index):
    s = pd.Series(index, index=index)
    return pd.DatetimeIndex(s.groupby([index.year, index.month]).max().values)


def criteria(f):
    """f: dict nombre -> DataFrame (fechas x acciones) de variables fundamentales. Devuelve dict de 8 criterios (1.0 / 0.0 / NaN)."""
    nan = np.nan
    ok = lambda cond, base: cond.astype(float).where(base.notna())
    eps_n = f['eps_neg'] + f['eps_turn'] + f['eps_g25'] + f['eps_low'] + f['eps_fall']
    have_ni, have_cfo = f['ni_margin'].notna(), f['cfo_margin'].notna()
    return {'ing_10': ok(f['rev_yoy'] >= 0.10, f['rev_yoy']), 'margen_op_10': ok(f['om'] >= 0.10, f['om']),
            'ni_pos': f['ni_pos'].where(have_ni), 'cfo_pos': f['cfo_pos'].where(have_cfo),
            'bpa_crece': ((f['eps_turn'] + f['eps_g25'] + f['eps_low']) > 0).astype(float).where(eps_n > 0),
            'dilucion_2': ok(f['dil_chg'] <= 0.02, f['dil_chg']),
            'calidad_ni_cfo': (f['ni_gt_cfo'] == 0).astype(float).where(have_ni & have_cfo), 'margen_no_cae': ok(f['om_chg'] >= 0, f['om_chg'])}


def score(crit, valid, min_eval=MIN_EVAL):
    met = sum(v.fillna(0.0) for v in crit.values())
    n = sum(v.notna().astype(int) for v in crit.values())
    s = (met / n.replace(0, np.nan)).where((n >= min_eval) & valid)
    return s, n


def forward_returns(close, sig_dates):
    """Rentabilidad de comprar al cierre de la sesión siguiente a la señal hasta el cierre de la sesión siguiente a la señal siguiente."""
    idx = close.index
    pos = [idx.get_loc(d) for d in sig_dates]
    filled = close.ffill()
    out, keep = {}, []
    for k, d in enumerate(sig_dates):
        e = pos[k] + 1
        x = min(pos[k + 1] + 1, len(idx) - 1) if k + 1 < len(sig_dates) else len(idx) - 1
        if e >= len(idx) or x <= e or (k + 1 == len(sig_dates)):
            continue
        entry = close.iloc[e]
        out[d] = (filled.iloc[x] / entry - 1).where(entry.notna())
        keep.append((d, idx[e], idx[x]))
    return pd.DataFrame(out).T, keep


def quintiles(s):
    """Q5: puntuación >= percentil 80 de la fecha; Q1: <= percentil 20 (los empates en el corte entran; ver enmienda 1 del registro)."""
    hi, lo = s.quantile(0.8, axis=1), s.quantile(0.2, axis=1)
    return s.ge(hi, axis=0) & s.notna(), s.le(lo, axis=0) & s.notna()


def net_series(sel, fwd, fee=FEE):
    """Cartera equiponderada de las acciones seleccionadas cada mes, neta de costes por rotación."""
    w = sel.astype(float).where(fwd.notna(), 0.0)
    w = w.div(w.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
    turn = w.diff().abs().sum(axis=1)
    turn.iloc[0] = w.iloc[0].sum()
    gross = (w * fwd.fillna(0.0)).sum(axis=1).where(w.sum(axis=1) > 0)
    return gross - fee * turn, gross


def stats(r):
    r = r.dropna()
    if len(r) < 2:
        return {}
    eq = (1 + r).cumprod()
    cagr = eq.iloc[-1] ** (12 / len(r)) - 1
    return {'cagr_pct': round(float(cagr * 100), 2), 'sharpe': round(float(r.mean() / r.std() * np.sqrt(12)), 2),
            'max_dd_mensual_pct': round(float((eq / eq.cummax() - 1).min() * 100), 1), 'meses': int(len(r))}


def ic_series(s, fwd, min_n=30):
    out = {}
    for d in s.index.intersection(fwd.index):
        a, b = s.loc[d], fwd.loc[d]
        m = a.notna() & b.notna()
        if m.sum() >= min_n:
            out[d] = a[m].rank().corr(b[m].rank())
    return pd.Series(out, dtype=float)


def perm_p(s_top, fwd, n=N_PERM, seed=11):
    """P-valor del exceso medio de Q5 frente a carteras aleatorias del mismo tamaño cada mes."""
    rng = np.random.default_rng(seed)
    arrs = []
    for d in s_top.index.intersection(fwd.index):
        f = fwd.loc[d].to_numpy(float)
        top = s_top.loc[d].to_numpy(bool) & ~np.isnan(f)
        ok = ~np.isnan(f)
        if top.sum() >= 5:
            arrs.append((f[ok], int(top.sum()), float(f[top].mean() - f[ok].mean())))
    if not arrs:
        return None
    obs = np.mean([a[2] for a in arrs])
    cnt = 0
    for _ in range(n):
        ex = np.mean([f[rng.permutation(len(f))[:k]].mean() - f.mean() for f, k, _ in arrs])
        cnt += ex >= obs
    return round((cnt + 1) / (n + 1), 4), round(float(obs), 5)


def run(close, member, spy, fund, level, wins, sens=True):
    sig = month_ends(close.index[(close.index >= '2014-12-01')])
    sig = sig[(sig >= pd.Timestamp('2014-12-31')) & (sig <= pd.Timestamp(rg.END_2015))]
    cols = list(close.columns)
    base = {c: base_ticker(c) for c in cols}
    feats = {k: pd.DataFrame(np.nan, index=sig, columns=cols) for k in sec.FEATURES}
    valid = pd.DataFrame(False, index=sig, columns=cols)
    for c in cols:
        rows = (fund.get(c) or fund.get(base[c]) or {}).get('rows')
        if not rows:
            continue
        d, v = sec.fund_features(rows, sig)
        for k in sec.FEATURES:
            feats[k][c] = d[k].to_numpy()
        valid[c] = v
    crit = criteria(feats)
    mem = member.reindex(index=sig, columns=cols).fillna(False).astype(bool)
    sc, n_eval = score(crit, valid)
    sc = sc.where(mem & close.reindex(sig).notna())
    fwd, keep = forward_returns(close, list(sig))
    sc, mem = sc.reindex(fwd.index), mem.reindex(fwd.index)
    q5, q1 = quintiles(sc)
    uni = sc.notna()
    r5, g5 = net_series(q5, fwd)
    r1, _ = net_series(q1, fwd)
    ru, _ = net_series(uni, fwd)
    spy_r = pd.Series({d: spy.iloc[min(spy.index.get_loc(x), len(spy) - 1)] / spy.iloc[spy.index.get_loc(e)] - 1 for d, e, x in keep})
    ic = ic_series(sc, fwd)
    res = {'ventanas': {}, 'cobertura': {}}
    act = member.iloc[-1].reindex(cols).fillna(False).to_numpy(bool)
    for name, (a, b) in wins:
        m = (fwd.index >= pd.Timestamp(a)) & (fwd.index <= pd.Timestamp(b))
        ix = fwd.index[m]
        w = {'Q5_neto': stats(r5[ix]), 'Q5_bruto': stats(g5[ix]), 'Q1_neto': stats(r1[ix]), 'universo_neto': stats(ru[ix]), 'spy': stats(spy_r[ix]),
             'exceso_Q5_vs_universo_mensual_medio': round(float((r5[ix] - ru[ix]).mean()), 5), 'spread_Q5_menos_Q1_mensual_medio': round(float((r5[ix] - r1[ix]).mean()), 5),
             'ic_medio': round(float(ic.reindex(ix).mean()), 4), 'n_acciones_Q5_medio': round(float(q5.loc[ix].sum(axis=1).mean()), 1), 'n_universo_medio': round(float(uni.loc[ix].sum(axis=1).mean()), 1)}
        tot_m, tot_s = mem.loc[ix], uni.loc[ix]
        res['cobertura'][name] = {'miembros_con_puntuacion_pct': round(float(tot_s.to_numpy().sum() / max(tot_m.to_numpy().sum(), 1) * 100), 1),
                                  'activas_pct': round(float(tot_s.loc[:, act].to_numpy().sum() / max(tot_m.loc[:, act].to_numpy().sum(), 1) * 100), 1),
                                  'deslistadas_pct': round(float(tot_s.loc[:, ~act].to_numpy().sum() / max(tot_m.loc[:, ~act].to_numpy().sum(), 1) * 100), 1)}
        w['exito_mes_vs_spy_pct'] = {'Q5': _hit(fwd, q5, spy_r, ix), 'Q1': _hit(fwd, q1, spy_r, ix), 'universo': _hit(fwd, uni, spy_r, ix)}
        res['ventanas'][name] = w
    tn = 'todo'
    ix_all = fwd.index[(fwd.index >= pd.Timestamp(wins[-1][1][0])) & (fwd.index <= pd.Timestamp(wins[-1][1][1]))]
    lo, hi, mean = vh.boot_ci((r5[ix_all] - ru[ix_all]).dropna(), level)
    lo2, hi2, mean2 = vh.boot_ci((r5[ix_all] - spy_r[ix_all]).dropna(), level)
    p = perm_p(q5.loc[ix_all], fwd.loc[ix_all])
    segs = [n for n, _ in wins if n != tn]
    V = res['ventanas']
    f1 = bool(all(V[s]['exceso_Q5_vs_universo_mensual_medio'] > 0 for s in segs) and lo > 0)
    f2 = bool(all(V[s]['ic_medio'] > 0 and V[s]['spread_Q5_menos_Q1_mensual_medio'] > 0 for s in segs))
    f3 = bool(p is not None and p[0] < 0.05 / K)
    beat = bool(V[tn]['Q5_neto']['cagr_pct'] > V[tn]['spy']['cagr_pct'] and lo2 > 0 and V[tn]['Q5_neto']['sharpe'] >= V[tn]['spy']['sharpe'])
    res['criterios'] = {'F1_exceso_neto': {'pasa': f1, 'ic': [lo, hi], 'media': mean, 'nivel': level}, 'F2_ic_y_spread_en_ambos_tramos': f2,
                        'F3_permutacion': {'p': p[0] if p else None, 'exceso_bruto_medio': p[1] if p else None, 'pasa': f3},
                        'buenos_fundamentales_predicen_exito': bool(f1 and f2 and f3),
                        'Q5_vs_SPY': {'ic': [lo2, hi2], 'media': mean2, 'cagr_mayor_y_sharpe_no_peor': beat}, 'supera_al_sp500': bool(f1 and f2 and f3 and beat)}
    if sens:
        d = {}
        for c in CRIT:
            met, no = crit[c].reindex(fwd.index).eq(1.0), crit[c].reindex(fwd.index).eq(0.0)
            ser = {}
            for dt in ix_all:
                a, b = fwd.loc[dt][met.loc[dt] & mem.loc[dt]], fwd.loc[dt][no.loc[dt] & mem.loc[dt]]
                if a.notna().sum() >= 10 and b.notna().sum() >= 10:
                    ser[dt] = a.mean() - b.mean()
            ser = pd.Series(ser, dtype=float)
            if len(ser) > 12:
                l, h, m_ = vh.boot_ci(ser, 0.95)
                d[c] = {'cumple_menos_no_cumple_mensual_medio': round(m_, 5), 'ic95': [round(l, 5), round(h, 5)], 'meses': int(len(ser))}
        res['descriptivo_por_criterio_no_decide'] = d
        s7, n7 = score(crit, valid, 7)
        s7 = s7.where(mem & close.reindex(sig).notna()).reindex(fwd.index)
        r57, _ = net_series(quintiles(s7)[0], fwd)
        res['descriptivo_min7_evaluables'] = stats(r57[ix_all])
    return res


def _hit(fwd, sel, spy_r, ix):
    v = []
    for d in ix:
        f = fwd.loc[d][sel.loc[d]].dropna()
        if len(f):
            v.append(float((f > spy_r[d]).mean()))
    return round(float(np.mean(v) * 100), 1) if v else None


def main():
    if rg.ACTIVE != '2015':
        raise SystemExit('H17 se ejecuta solo con V24_REGIMEN=2015 (periodo 2015-2026 abierto por el usuario)')
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', default='snapshot-2026-11')
    ap.add_argument('--output', default='data/v24_fundamentales.json')
    a = ap.parse_args()
    t0 = time.time()
    paths, sha = vb.download_sp500data(a.tag)
    p, member, bench, info = vb.load_sp500data(paths['prices.parquet'], paths['membership_intervals.parquet'], start='2014-01-01', end=rg.END_2015)
    close = p['close']
    bases = sorted({base_ticker(c) for c in close.columns})
    import v24_fund2 as f2
    fund, ncik = sec.fetch_many(bases)
    fund = f2.fund_by_label(fund, list(close.columns), f2.load_splits(paths['prices.parquet']))
    print(f'SEC: {sum(1 for v in fund.values() if v.get("rows"))}/{len(bases)} bases con filas · {time.time()-t0:.0f}s', flush=True)
    wins = [('S1_2015_2020', rg.S1), ('S2_2021_2026', rg.S2), ('todo', rg.FULL_2015)]
    out = {'regimen': rg.ACTIVE, 'commit': os.environ.get('GITHUB_SHA'), 'registro': 'docs/V24_H17_FUNDAMENTALES.md', 'datos': {'tag': a.tag, 'sha256': sha},
           'universo': info, 'etiquetas_con_fundamentales': int(sum(1 for v in fund.values() if v.get('rows'))), 'bases_totales': len(bases)}
    out.update(run(close, member, bench.reindex(close.index).ffill(), fund, 1 - 0.05 / K, wins))
    print('RESUMEN_H17 ' + json.dumps(out, default=float), flush=True)
    os.makedirs(os.path.dirname(a.output) or '.', exist_ok=True)
    json.dump(out, open(a.output, 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
