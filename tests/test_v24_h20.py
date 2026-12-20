import unittest

import numpy as np
import pandas as pd

import v24_fund2 as f2
import v24_h20 as h


class H20(unittest.TestCase):
    def test_quintil_baja_dilucion_elige_los_menores(self):
        x = pd.DataFrame([np.arange(10.0)], index=pd.DatetimeIndex(['2020-01-31']))
        s = f2.top_frac(x, 0.2, high=False)
        self.assertEqual(list(np.where(s.iloc[0])[0]), [0, 1])

    def test_carteras_registradas(self):
        self.assertEqual(set(h.CARTERAS), {'baja_dilucion', 'ep_alto', 'sp_alto', 'cfo_alto'})
        self.assertEqual(h.K, len(h.CARTERAS))


if __name__ == '__main__':
    unittest.main()
