"""Karryman · H21 aproximación mecánica a Martin Luk (docs/V24_H21_MARTIN_LUK.md). Investigación."""
import argparse
import json
import os
import time

import numpy as np
import pandas as pd

import v24_backtest as vb
import v24_regimen as rg
from v24_dip_burbujas import month_boot_diff

FEE = 0.001
MAX_HOLD = 60
S1, S2, REP = rg.S1, rg.S2, ('2011-01-01', '2014-12-31')
N_PLACEBO = 10


def ema(x, n):
    return x.ewm(span=n, adjust=False, min_periods=n).mean()


def signals(p, member):
    c, h, l, v = p['close'], p['high'], p['low'], p['volume']
    e9, e21, e50 = ema(c, 9), ema(c, 21), ema(c, 50)
    ret = c / c.shift(126) - 1
    rs = ret.where(member).rank(axis=1, pct=True)
    liq = ((c * v).rolling(60, min_periods=40).mean() >= 20e6) & (c >= 10)
    leader = member & liq & (c > e21) & (e21 > e50) & (e50 > e50.shift(10)) & (rs >= 0.75)
    touch = (l.rolling(3).min() <= 1.01 * e21)
    trig = leader & touch & (c > h.shift(1)) & (c > e9)
    stop = l.rolling(5).min()
    risk = (c - stop) / c
    okrisk = (risk >= 0.01) & (risk <= 0.10)
    return trig & okrisk, leader & okrisk & ~trig, stop, e9


def simulate(entries, p, stop, e9, spy, fee=FEE):
    """entries: lista (fecha_señal, ticker). Entrada al cierre siguiente; una posición por valor."""
    idx = p['close'].index
    pos = {d: i for i, d in enumerate(idx)}
    rows, busy = [], {}
    for d, t in sorted(entries):
        i = pos[d]
        if i + 2 >= len(idx) or busy.get(t, -1) >= i:
            continue
        c, o, l, e = p['close'][t].to_numpy(), p['open'][t].to_numpy(), p['low'][t].to_numpy(), e9[t].to_numpy()
        s, ent = float(stop[t].iloc[i]), float(c[i + 1])
        if not (ent > s > 0) or not 0.01 <= (ent - s) / ent <= 0.10:
            continue
        xi, px = None, None
        for j in range(i + 2, min(i + 2 + MAX_HOLD, len(idx))):
            if l[j] <= s:
                xi, px = j, min(float(o[j]), s)
                break
            if c[j] < e[j]:
                xi, px = j, float(c[j])
                break
        if xi is None:
            xi = min(i + 1 + MAX_HOLD, len(idx) - 1)
            px = float(c[xi])
        if not np.isfinite(px):
            continue
        busy[t] = xi
        risk = (ent - s) / ent
        ret = px / ent - 1 - 2 * fee
        sp = float(spy.iloc[xi] / spy.iloc[i + 1] - 1)
        rows.append({'ticker': t, 'entry_date': idx[i + 1], 'exit_date': idx[xi], 'r': ret / risk, 'ret': ret, 'exceso_spy': ret - sp, 'dias': xi - i - 1})
    return pd.DataFrame(rows, columns=['ticker', 'entry_date', 'exit_date', 'r', 'ret', 'exceso_spy', 'dias'])


def pairs(mask, lo, hi):
    m = mask.loc[lo:hi]
    r, cidx = np.where(m.to_numpy())
    return [(m.index[a], m.columns[b]) for a, b in zip(r, cidx)]


def placebo_entries(real_pairs, cand, seed):
    """Mismo número de entradas por mes que las reales, elegidas al azar entre candidatos sin disparador."""
    rng = np.random.default_rng(seed)
    bymonth = {}
    for d, _ in real_pairs:
        bymonth.setdefault(d.to_period('M'), 0)
        bymonth[d.to_period('M')] += 1
    out = []
    allc = pairs(cand, cand.index[0], cand.index[-1])
    pool = {}
    for d, t in allc:
        pool.setdefault(d.to_period('M'), []).append((d, t))
    for m, k in bymonth.items():
        cands = pool.get(m, [])
        if cands:
            out += [cands[i] for i in rng.choice(len(cands), size=min(k, len(cands)), replace=False)]
    return out


def boot_mean(x, months, n=5000, seed=5):
    x, months = np.asarray(x, float), pd.PeriodIndex(months)
    u = sorted(set(months))
    if len(x) == 0:
        return None
    ix = {m: i for i, m in enumerate(u)}
    s, c = np.zeros(len(u)), np.zeros(len(u))
    for v, m in zip(x, months):
        s[ix[m]] += v
        c[ix[m]] += 1
    g = np.random.default_rng(seed).integers(0, len(u), size=(n, len(u)))
    d = s[g].sum(1) / np.maximum(c[g].sum(1), 1)
    return {'media': round(float(x.mean()), 4), 'ic95': [round(float(np.percentile(d, 2.5)), 4), round(float(np.percentile(d, 97.5)), 4)]}


def window(df, w):
    return df[(df.entry_date >= pd.Timestamp(w[0])) & (df.entry_date <= pd.Timestamp(w[1]))]


def stats(df):
    if df.empty:
        return {'n': 0}
    return {'n': int(len(df)), 'R_medio': round(float(df.r.mean()), 4), 'ganadoras_pct': round(float((df.r > 0).mean() * 100), 1), 'ret_medio_pct': round(float(df.ret.mean() * 100), 3),
            'dias_medios': round(float(df.dias.mean()), 1), 'exceso_spy_medio_pct': round(float(df.exceso_spy.mean() * 100), 3)}


def run(p, member, bench, n_placebo=N_PLACEBO):
    trig, cand, stop, e9 = signals(p, member)
    lo, hi = '2010-12-31', rg.END_2015
    real_pairs = pairs(trig, lo, hi)
    spy = bench.reindex(p['close'].index).ffill()
    tr = simulate(real_pairs, p, stop, e9, spy)
    pl = pd.concat([simulate(placebo_entries(real_pairs, cand.loc[lo:hi], s), p, stop, e9, spy).assign(seed=s) for s in range(1, n_placebo + 1)]) if n_placebo else pd.DataFrame()
    full = ('2015-01-01', rg.END_2015)
    out = {'N_senales': len(real_pairs), 'ventanas': {}}
    for name, w in (('S1_2015_2020', S1), ('S2_2021_2026', S2), ('todo_2015_2026', full), ('replica_2011_2014', REP)):
        a, b = window(tr, w), (window(pl, w) if len(pl) else pl)
        r = {'operaciones': stats(a), 'placebo_mediana_R': round(float(b.groupby('seed').r.mean().median()), 4) if len(b) else None}
        if len(a):
            r['R_ic'] = boot_mean(a.r, a.entry_date.dt.to_period('M'))
            r['exceso_spy_ic'] = boot_mean(a.exceso_spy * 100, a.entry_date.dt.to_period('M'))
            if len(b):
                r['vs_placebo'] = month_boot_diff(a.r.to_numpy(), a.entry_date.dt.to_period('M'), b.r.to_numpy(), b.entry_date.dt.to_period('M'))
        out['ventanas'][name] = r
    V = out['ventanas']
    g = lambda k, *ks: _get(V.get(k, {}), *ks)
    a1 = bool((g('todo_2015_2026', 'operaciones', 'n') or 0) >= 300 and (g('todo_2015_2026', 'R_ic', 'ic95') or [-1])[0] > 0)
    a2 = bool(all((g(k, 'operaciones', 'R_medio') or -1) > 0 for k in ('S1_2015_2020', 'S2_2021_2026')))
    a3 = bool((g('todo_2015_2026', 'vs_placebo', 'ic95') or [-1])[0] > 0)
    a4 = bool((g('todo_2015_2026', 'exceso_spy_ic', 'ic95') or [-1])[0] > 0)
    a5 = bool((g('replica_2011_2014', 'operaciones', 'R_medio') or -1) > 0 and (g('replica_2011_2014', 'vs_placebo', 'dif_R') or -1) > 0)
    out['criterios'] = {'A1': a1, 'A2': a2, 'A3': a3, 'A4': a4, 'A5': a5, 'candidata': bool(a1 and a2 and a3 and a4 and a5)}
    return out


def _get(d, *ks):
    for k in ks:
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', default='snapshot-2026-11')
    ap.add_argument('--output', default='data/v24_luk.json')
    a = ap.parse_args()
    t0 = time.time()
    paths, sha = vb.download_sp500data(a.tag)
    p, member, bench, info = vb.load_sp500data(paths['prices.parquet'], paths['membership_intervals.parquet'], start='2009-06-01', end=rg.END_2015)
    out = {'commit': os.environ.get('GITHUB_SHA'), 'registro': 'docs/V24_H21_MARTIN_LUK.md', 'datos': {'tag': a.tag, 'sha256': sha}, 'universo': info}
    out.update(run(p, member, bench))
    print(f'listo · {time.time()-t0:.0f}s')
    print('RESUMEN_H21 ' + json.dumps(out, default=float), flush=True)
    os.makedirs(os.path.dirname(a.output) or '.', exist_ok=True)
    json.dump(out, open(a.output, 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
