import unittest

import numpy as np
import pandas as pd

import v24_top10 as t


class Top10(unittest.TestCase):
    def test_top_n_y_pesos(self):
        idx = pd.DatetimeIndex(['2020-01-31'])
        cap = pd.DataFrame([[5.0, 4.0, 3.0, 2.0, 1.0, np.nan]], index=idx, columns=list('ABCDEF'))
        sel = t.top_n(cap, 3)
        self.assertEqual(list(sel.iloc[0]), [True, True, True, False, False, False])
        fwd = pd.DataFrame(0.0, index=idx, columns=cap.columns)
        w = t.weights(sel, cap, fwd, True)
        self.assertAlmostEqual(float(w.iloc[0].sum()), 1.0)
        self.assertAlmostEqual(float(w.iloc[0]['A']), 5 / 12)
        we = t.weights(sel, cap, fwd, False)
        self.assertAlmostEqual(float(we.iloc[0]['B']), 1 / 3)

    def test_rotacion_y_coste(self):
        idx = pd.DatetimeIndex(['2020-01-31', '2020-02-28'])
        w = pd.DataFrame({'A': [1.0, 0.0], 'B': [0.0, 1.0]}, index=idx)
        r, turn = t.returns(w, pd.DataFrame(0.0, index=idx, columns=['A', 'B']), fee=0.01)
        self.assertAlmostEqual(float(turn.iloc[0]), 1.0)
        self.assertAlmostEqual(float(turn.iloc[1]), 2.0)
        self.assertAlmostEqual(float(r.iloc[1]), -0.02)

    def test_replica_perfecta_si_son_todos_los_valores(self):
        rng = np.random.default_rng(0)
        idx = pd.date_range('2015-01-31', periods=60, freq='ME')
        s = pd.Series(rng.normal(0.01, 0.04, 60), index=idx)
        m = t.metrics(s, s)
        self.assertAlmostEqual(m['beta_vs_spy'], 1.0)
        self.assertAlmostEqual(m['correlacion_vs_spy'], 1.0)
        self.assertAlmostEqual(m['error_seguimiento_anual_pct'], 0.0)


if __name__ == '__main__':
    unittest.main()
