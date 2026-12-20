"""Karryman · H22 sistemas de swing en el universo de crecimiento (docs/V24_H22_SISTEMAS_EN_CRECIMIENTO.md). Requiere SEC_CONTACT."""
import argparse
import json
import os
import time
from dataclasses import replace

import numpy as np
import pandas as pd

import sec_fundamentals as sec
import system_backtest as sb
import v24_backtest as vb
import v24_dip as dip
import v24_h5 as h5
import v24_h7 as h7
import v24_kell as kell
import v24_luk as luk
import v24_oneil as oneil
import v24_regimen as rg
from sic_coverage import base_ticker
from v24_dip_burbujas import month_boot_diff

K = 5
LEVEL = 1 - 0.05 / K
GROWTH = 0.15
SYSTEMS = {'H7_minervini': h7.CFG, 'H8_kell': kell.CFG, 'H9b_caidas': dip.CFG, 'H10_oneil': oneil.CFG}
S1, S2, REP = rg.S1, rg.S2, ('2011-01-01', '2014-12-31')
FULL = ('2015-01-01', rg.END_2015)


def growth_mask(fund, member, thr=GROWTH):
    """Máscara diaria point-in-time: miembro y crecimiento interanual de ingresos del último trimestre presentado >= thr."""
    idx, cols = member.index, member.columns
    g = pd.DataFrame(False, index=idx, columns=cols)
    for c in cols:
        rows = (fund.get(c) or fund.get(base_ticker(c)) or {}).get('rows')
        if not rows:
            continue
        d, v = sec.fund_features(rows, idx)
        g[c] = ((d['rev_yoy'] >= thr) & v).to_numpy()
    return g & member


def boot_mean_ci(r, level=LEVEL, n=5000, seed=4):
    r = np.asarray(r, float)
    if len(r) == 0:
        return None
    b = np.random.default_rng(seed).choice(r, size=(n, len(r)), replace=True).mean(axis=1)
    return [round(float(np.percentile(b, 100 * (1 - level) / 2)), 4), round(float(np.percentile(b, 100 * (1 + level) / 2)), 4)]


def eval_system(cfg, prep_g, prep_f, regime):
    """Operaciones y placebo en crecimiento y en el universo completo; criterios G1-G5."""
    run = lambda prep, c, s=7: sb.simulate_independent(prep, c, regime, seed=s)
    tg, tf = run(prep_g, cfg), run(prep_f, cfg)
    pg = pd.concat([run(prep_g, replace(cfg, placebo=True, name=f'p{s}'), s) for s in range(1, h7.N_PLACEBO + 1)])
    w = lambda df, win: df[(df.entry_date >= pd.Timestamp(win[0])) & (df.entry_date <= pd.Timestamp(win[1]))] if len(df) else df
    out = {'crecimiento': {k: h5.rstats(w(tg, win).r) for k, win in (('S1', S1), ('S2', S2), ('todo', FULL), ('replica_2011_2014', REP))},
           'universo_completo': {k: h5.rstats(w(tf, win).r) for k, win in (('S1', S1), ('S2', S2), ('todo', FULL), ('replica_2011_2014', REP))}}
    a, b = w(tg, FULL), w(pg, FULL)
    f = w(tf, FULL)
    mo = lambda df: df.entry_date.dt.to_period('M')
    n = len(a)
    g1 = bool(n >= 300 and (boot_mean_ci(a.r) or [-1])[0] > 0)
    g2 = bool(all(out['crecimiento'][k].get('expectancy_R', -1) > 0 for k in ('S1', 'S2')))
    vp = month_boot_diff(a.r.to_numpy(), mo(a), b.r.to_numpy(), mo(b)) if n and len(b) else None
    g3 = bool(vp and vp['dif_R'] > 0 and vp['ic95'][0] > 0)
    vg = month_boot_diff(a.r.to_numpy(), mo(a), f.r.to_numpy(), mo(f)) if n and len(f) else None
    g4 = bool(vg and vg['dif_R'] > 0 and vg['ic95'][0] > 0)
    ra, rb, rp = w(tg, REP), w(pg, REP), None
    g5 = bool(len(ra) and ra.r.mean() > 0 and len(rb) and ra.r.mean() > rb.r.mean())
    out['vs_placebo_ic95'] = vp
    out['vs_universo_completo_ic95'] = vg
    out['ic_R_nivel_bonferroni'] = boot_mean_ci(a.r)
    out['criterios'] = {'G1': g1, 'G2': g2, 'G3': g3, 'G4': g4, 'G5': g5, 'candidato': bool(g1 and g2 and g3 and g5), 'el_crecimiento_ayuda': bool(g1 and g2 and g3 and g5 and g4)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', default='snapshot-2026-11')
    ap.add_argument('--output', default='data/v24_growth.json')
    a = ap.parse_args()
    t0 = time.time()
    paths, sha = vb.download_sp500data(a.tag)
    p, member, bench, info = vb.load_sp500data(paths['prices.parquet'], paths['membership_intervals.parquet'], start='2009-06-01', end=rg.END_2015)
    fund, _ = sec.fetch_many(sorted({base_ticker(c) for c in p['close'].columns}))
    gm = growth_mask(fund, member)
    cov = {'dias_miembro_en_crecimiento_pct': round(float(gm.to_numpy().sum() / max(member.to_numpy().sum(), 1) * 100), 1), 'miembros_crecimiento_medio_por_dia': round(float(gm.sum(axis=1).mean()), 1)}
    print(f'SEC y máscara listos · {time.time()-t0:.0f}s · {cov}', flush=True)
    prep_f, regime = h7.prepare_all(p, member, bench)
    prep_g, _ = h7.prepare_all(p, gm, bench)
    out = {'commit': os.environ.get('GITHUB_SHA'), 'registro': 'docs/V24_H22_SISTEMAS_EN_CRECIMIENTO.md', 'datos': {'tag': a.tag, 'sha256': sha}, 'universo': info, 'cobertura_crecimiento': cov, 'sistemas': {}}
    for name, cfg in SYSTEMS.items():
        out['sistemas'][name] = eval_system(cfg, prep_g, prep_f, regime)
        print(f'{name} listo · {time.time()-t0:.0f}s', flush=True)
    lg, lf = luk.run(p, gm, bench), luk.run(p, member, bench)
    ga, fa = lg['ventanas']['todo_2015_2026'], lf['ventanas']['todo_2015_2026']
    out['sistemas']['H21_luk'] = {'crecimiento': lg, 'universo_completo_R_medio': fa['operaciones'].get('R_medio'), 'universo_completo_n': fa['operaciones'].get('n')}
    print('RESUMEN_H22 ' + json.dumps(out, default=float), flush=True)
    os.makedirs(os.path.dirname(a.output) or '.', exist_ok=True)
    json.dump(out, open(a.output, 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
