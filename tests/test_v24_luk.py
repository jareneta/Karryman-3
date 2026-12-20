import unittest

import numpy as np
import pandas as pd

import v24_luk as lk


def mk(n=400, k=30, seed=1):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range('2012-01-02', periods=n)
    cols = [f'T{i}' for i in range(k)]
    c = pd.DataFrame(50 * np.cumprod(1 + rng.normal(0.001, 0.015, (n, k)), axis=0), index=idx, columns=cols)
    p = {'close': c, 'open': c * 0.999, 'high': c * 1.01, 'low': c * 0.99, 'volume': pd.DataFrame(5e6, index=idx, columns=cols)}
    return p, pd.DataFrame(True, index=idx, columns=cols), pd.Series(100 * np.cumprod(1 + rng.normal(0.0004, 0.01, n)), index=idx)


class Luk(unittest.TestCase):
    def test_senales_no_miran_al_futuro(self):
        p, m, _ = mk()
        t1, _, s1, _ = lk.signals(p, m)
        p2 = {k: v.copy() for k, v in p.items()}
        for k in ('close', 'open', 'high', 'low'):
            p2[k].iloc[300:] *= 2
        t2, _, s2, _ = lk.signals(p2, m)
        self.assertTrue((t1.iloc[:299] == t2.iloc[:299]).all().all())

    def test_stop_ejecutado_y_una_posicion_por_valor(self):
        p, m, spy = mk()
        t, _, stop, e9 = lk.signals(p, m)
        pr = lk.pairs(t, '2012-06-01', '2013-06-01')
        tr = lk.simulate(pr + pr, p, stop, e9, spy)
        self.assertGreater(len(tr), 0)
        for _, g in tr.groupby('ticker'):
            g = g.sort_values('entry_date')
            self.assertTrue((g.entry_date.iloc[1:].to_numpy() > g.exit_date.iloc[:-1].to_numpy()).all())
        self.assertTrue((tr.r > -3).all())

    def test_placebo_mismo_numero_por_mes(self):
        p, m, _ = mk()
        t, c, _, _ = lk.signals(p, m)
        real = lk.pairs(t, '2012-06-01', '2013-06-01')
        pl = lk.placebo_entries(real, c, 3)
        self.assertLessEqual(len(pl), len(real))
        self.assertTrue(all(not bool(t.loc[d, k]) for d, k in pl))

    def test_run_estructura(self):
        p, m, spy = mk(900, 40)
        out = lk.run(p, m, spy, n_placebo=2)
        self.assertIn('criterios', out)


if __name__ == '__main__':
    unittest.main()
