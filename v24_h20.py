"""Karryman · H20 valoración barata y baja dilución (docs/V24_H20_VALORACION_Y_DILUCION.md). Investigación. Requiere SEC_CONTACT."""
import argparse
import json
import os
import time

import pandas as pd

import sec_fundamentals as sec
import v24_backtest as vb
import v24_fund2 as f2
import v24_fundamentales as fu
import v24_regimen as rg
import v24_scan_params as sc
from sic_coverage import base_ticker

K = 4
CARTERAS = {'baja_dilucion': ('dil_chg', False), 'ep_alto': ('ep', True), 'sp_alto': ('sp', True), 'cfo_alto': ('cfo_yield', True)}


def run(close, raw, member, spy, fund, n_perm=f2.N_PERM):
    level = 1 - 0.05 / K
    sig = fu.month_ends(close.index[close.index >= '2010-11-01'])
    sig = sig[(sig >= pd.Timestamp('2010-12-31')) & (sig <= pd.Timestamp(rg.END_2015))]
    chars = sc.fund_features(fund, raw, close, sig)
    fwd, keep = fu.forward_returns(close, list(sig))
    mem = member.reindex(index=sig, columns=close.columns).fillna(False).astype(bool).reindex(fwd.index) & close.reindex(sig).notna().reindex(fwd.index)
    spy_r = pd.Series({d: spy.iloc[min(spy.index.get_loc(x), len(spy) - 1)] / spy.iloc[spy.index.get_loc(e)] - 1 for d, e, x in keep})
    segs, full = [('S1_2015_2020', f2.S1), ('S2_2021_2026', f2.S2)], f2.FULL
    out = {}
    for name, (var, high) in CARTERAS.items():
        x = chars[var].reindex(fwd.index).where(mem)
        uni = x.notna()
        sel = f2.top_frac(x, 0.2, high=high)
        r = f2.evaluate(sel, uni, fwd, spy_r, segs, full, level)
        V = r['ventanas']
        rep = f2.evaluate(sel, uni, fwd, spy_r, [], f2.REP, 0.95)
        c1 = bool(all(V.get(s, {}).get('exceso_vs_universo_mensual_medio', -1) > 0 for s, _ in segs) and r.get('ic_exceso_vs_universo', {'ic': [-1]})['ic'][0] > 0)
        c2 = bool(rep.get('ic_exceso_vs_universo') and rep['ic_exceso_vs_universo']['ic'][0] > 0)
        c3 = bool(r.get('permutacion') and r['permutacion'][0] < 0.05 / K)
        r['replica_2011_2014'] = rep
        r['criterios'] = {'C1': c1, 'C2': c2, 'C3': c3, 'evidencia': bool(c1 and c2 and c3), 'supera_al_sp500': bool(c1 and c2 and c3 and f2._beats(V, r))}
        out[name] = r
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', default='snapshot-2026-11')
    ap.add_argument('--output', default='data/v24_h20.json')
    a = ap.parse_args()
    t0 = time.time()
    paths, sha = vb.download_sp500data(a.tag)
    p, member, bench, info = vb.load_sp500data(paths['prices.parquet'], paths['membership_intervals.parquet'], start='2009-06-01', end=rg.END_2015)
    close = p['close']
    raw = f2.raw_closes(paths['prices.parquet'], '2010-06-01', rg.END_2015)
    fund, _ = sec.fetch_many(sorted({base_ticker(c) for c in close.columns}))
    fund = f2.fund_by_label(fund, list(close.columns), f2.load_splits(paths['prices.parquet']))
    print(f'SEC listo · {time.time()-t0:.0f}s', flush=True)
    out = {'commit': os.environ.get('GITHUB_SHA'), 'registro': 'docs/V24_H20_VALORACION_Y_DILUCION.md', 'datos': {'tag': a.tag, 'sha256': sha}, 'universo': info}
    out.update(run(close, raw, member, bench.reindex(close.index).ffill(), fund))
    print('RESUMEN_H20 ' + json.dumps(out, default=float), flush=True)
    os.makedirs(os.path.dirname(a.output) or '.', exist_ok=True)
    json.dump(out, open(a.output, 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
