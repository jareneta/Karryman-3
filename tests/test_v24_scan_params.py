import unittest

import numpy as np
import pandas as pd

import v24_scan_params as sp


def mk(n_days=3000, n=80, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range('2010-06-01', periods=n_days)
    cols = [f'T{i}' for i in range(n)]
    close = pd.DataFrame(100 * np.cumprod(1 + rng.normal(0.0003, 0.012, (n_days, n)), axis=0), index=idx, columns=cols)
    vol = pd.DataFrame(rng.integers(1_000_000, 5_000_000, (n_days, n)).astype(float), index=idx, columns=cols)
    return close, vol


class Barrido(unittest.TestCase):
    def test_parametros_de_precio_no_miran_al_futuro(self):
        close, vol = mk(700, 10)
        sig = pd.DatetimeIndex([close.index[400], close.index[500]])
        a = sp.price_features(close, vol, sig)
        c2, v2 = close.copy(), vol.copy()
        c2.iloc[450:] *= 3
        v2.iloc[450:] *= 5
        b = sp.price_features(c2, v2, sig)
        for k in sp.PRICE:
            pd.testing.assert_series_equal(a[k].iloc[0], b[k].iloc[0], check_names=False)   # señal anterior al cambio: idéntica

    def test_hay_trece_parametros_de_precio_y_32_en_total(self):
        self.assertEqual((len(sp.PRICE), len(sp.FUND), len(sp.VAL), len(sp.ALL)), (13, 13, 6, 32))
        close, vol = mk(700, 10)
        self.assertEqual(set(sp.price_features(close, vol, close.index[300:310:5])), set(sp.PRICE))

    def test_estadistico(self):
        s = pd.Series(np.r_[np.full(30, 0.01), np.full(30, 0.03)])
        r = sp.test_series(s)
        self.assertGreater(r['t'], 5)
        self.assertLess(r['p'], 0.001)
        self.assertIsNone(sp.test_series(pd.Series([0.1, 0.2]))['p'])

    def test_encuentra_parametro_real_y_no_el_ruido(self):
        """Un parámetro que determina la rentabilidad se detecta y replica; uno aleatorio no."""
        import v24_fundamentales as fu
        rng = np.random.default_rng(3)
        idx = pd.bdate_range('2010-01-01', '2026-10-30')
        n = 120
        cols = [f'T{i}' for i in range(n)]
        z = rng.normal(0, 1, n)                                         # parámetro "bueno" fijo por empresa
        close = pd.DataFrame(100 * np.cumprod(1 + rng.normal(0.0002 + 0.0004 * z, 0.01, (len(idx), n)), axis=0), index=idx, columns=cols)
        sig = fu.month_ends(idx[idx >= '2010-11-01'])
        sig = sig[(sig >= pd.Timestamp('2010-12-31')) & (sig <= pd.Timestamp('2026-10-31'))]
        fwd, _ = fu.forward_returns(close, list(sig))
        mem = pd.DataFrame(True, index=fwd.index, columns=cols)
        bueno = pd.DataFrame(np.tile(z, (len(sig), 1)), index=sig, columns=cols)
        ruido = pd.DataFrame(rng.normal(0, 1, (len(sig), n)), index=sig, columns=cols)
        chars = {'bueno': bueno, 'ruido': ruido}
        for k in sp.ALL[:10]:
            chars[k] = pd.DataFrame(rng.normal(0, 1, (len(sig), n)), index=sig, columns=cols)
        res = sp.evaluate(chars, fwd, mem)
        out = sp.decide(res)
        self.assertIn('bueno', out['candidatos_BH_descubrimiento'])
        self.assertTrue(out['decision']['bueno']['relacion_positiva_robusta'])
        self.assertNotIn('ruido', out['relacion_positiva_robusta'])
        self.assertEqual(out['relacion_positiva_robusta'], ['bueno'])


if __name__ == '__main__':
    unittest.main()
