import unittest

import numpy as np
import pandas as pd

import v24_growth as g


class Growth(unittest.TestCase):
    def test_mascara_sin_datos_es_falsa(self):
        idx = pd.bdate_range('2015-01-02', periods=30)
        m = pd.DataFrame(True, index=idx, columns=['A', 'B'])
        gm = g.growth_mask({}, m)
        self.assertFalse(gm.to_numpy().any())

    def test_ic_bootstrap(self):
        ci = g.boot_mean_ci(np.ones(50))
        self.assertEqual(ci, [1.0, 1.0])
        self.assertIsNone(g.boot_mean_ci([]))

    def test_sistemas_registrados(self):
        self.assertEqual(set(g.SYSTEMS), {'H7_minervini', 'H8_kell', 'H9b_caidas', 'H10_oneil'})
        self.assertEqual(g.K, 5)


if __name__ == '__main__':
    unittest.main()
