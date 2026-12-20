import unittest

import numpy as np
import pandas as pd

import v24_fundamentales as fu


def panel(n=6):
    idx = pd.DatetimeIndex(['2020-01-31'])
    base = dict(rev_yoy=0.2, om=0.15, ni_margin=0.1, ni_pos=1.0, cfo_margin=0.12, cfo_pos=1.0, eps_neg=0.0, eps_turn=0.0, eps_g25=1.0, eps_low=0.0,
                eps_fall=0.0, dil_chg=0.0, ni_gt_cfo=0.0, om_chg=1.0)
    return {k: pd.DataFrame({'A': [v]}, index=idx) for k, v in base.items()}


class Fund(unittest.TestCase):
    def test_buena_empresa_cumple_los_ocho(self):
        c = fu.criteria(panel())
        self.assertEqual([float(c[k].iloc[0, 0]) for k in fu.CRIT], [1.0] * 8)

    def test_mala_empresa_y_faltantes(self):
        f = panel()
        f['rev_yoy'].iloc[0, 0] = 0.0
        f['ni_pos'].iloc[0, 0] = 0.0
        f['dil_chg'].iloc[0, 0] = np.nan
        c = fu.criteria(f)
        self.assertEqual(float(c['ing_10'].iloc[0, 0]), 0.0)
        self.assertEqual(float(c['ni_pos'].iloc[0, 0]), 0.0)
        self.assertTrue(np.isnan(c['dilucion_2'].iloc[0, 0]))

    def test_puntuacion_exige_minimo_de_criterios_evaluables(self):
        f = panel()
        for k in ('rev_yoy', 'om', 'dil_chg'):
            f[k].iloc[0, 0] = np.nan                                 # quedan 5 evaluables (<6)
        c = fu.criteria(f)
        s, n = fu.score(c, pd.DataFrame(True, index=f['om'].index, columns=['A']))
        self.assertTrue(np.isnan(s.iloc[0, 0]))
        s2, _ = fu.score(fu.criteria(panel()), pd.DataFrame(True, index=f['om'].index, columns=['A']))
        self.assertEqual(float(s2.iloc[0, 0]), 1.0)
        s3, _ = fu.score(fu.criteria(panel()), pd.DataFrame(False, index=f['om'].index, columns=['A']))
        self.assertTrue(np.isnan(s3.iloc[0, 0]))

    def test_rentabilidad_futura_sin_mirar_atras(self):
        idx = pd.bdate_range('2020-01-01', periods=90)
        close = pd.DataFrame({'A': np.linspace(10, 20, 90), 'B': np.linspace(20, 10, 90)}, index=idx)
        sig = fu.month_ends(idx)[:3]
        fwd, keep = fu.forward_returns(close, list(sig))
        d0, e0, x0 = keep[0]
        self.assertEqual(e0, idx[idx.get_loc(sig[0]) + 1])             # compra en la sesión siguiente a la señal
        self.assertAlmostEqual(float(fwd.loc[d0, 'A']), float(close.loc[x0, 'A'] / close.loc[e0, 'A'] - 1))
        self.assertGreater(float(fwd.loc[d0, 'A']), 0)
        self.assertLess(float(fwd.loc[d0, 'B']), 0)

    def test_coste_por_rotacion(self):
        idx = pd.DatetimeIndex(['2020-01-31', '2020-02-28', '2020-03-31'])
        sel = pd.DataFrame({'A': [True, True, False], 'B': [False, False, True]}, index=idx)
        fwd = pd.DataFrame(0.0, index=idx, columns=['A', 'B'])
        net, gross = fu.net_series(sel, fwd, fee=0.01)
        self.assertAlmostEqual(float(net.iloc[0]), -0.01)              # compra inicial: 100 % de rotación
        self.assertAlmostEqual(float(net.iloc[1]), 0.0)                # sin cambios
        self.assertAlmostEqual(float(net.iloc[2]), -0.02)              # venta y compra completas

    def test_ic_perfecto_y_permutacion(self):
        idx = pd.DatetimeIndex(pd.date_range('2020-01-31', periods=24, freq='ME'))
        cols = [f'T{i}' for i in range(60)]
        sc = pd.DataFrame(np.tile(np.arange(60.0), (24, 1)), index=idx, columns=cols)
        fwd = sc / 100
        ic = fu.ic_series(sc, fwd)
        self.assertAlmostEqual(float(ic.mean()), 1.0)
        q5, _ = fu.quintiles(sc)
        p, obs = fu.perm_p(q5, fwd, n=200)
        self.assertLess(p, 0.02)
        self.assertGreater(obs, 0)

    def test_estadisticos(self):
        s = fu.stats(pd.Series([0.01] * 12))
        self.assertAlmostEqual(s['cagr_pct'], round((1.01 ** 12 - 1) * 100, 2))


if __name__ == '__main__':
    unittest.main()


class Integracion(unittest.TestCase):
    def test_run_sintetico_con_senal_real(self):
        """Las acciones con buenos fundamentales suben más: la prueba debe detectarlo y respetar la estructura de salida."""
        rng = np.random.default_rng(5)
        idx = pd.bdate_range('2014-01-01', '2026-10-30')
        n = 60
        cols = [f'T{i}' for i in range(n)]
        good = np.arange(n) % 2 == 0
        drift = np.where(good, 0.0006, 0.0)
        close = pd.DataFrame(100 * np.cumprod(1 + rng.normal(drift, 0.01, (len(idx), n)), axis=0), index=idx, columns=cols)
        member = pd.DataFrame(True, index=idx, columns=cols)
        spy = pd.Series(100 * np.cumprod(1 + rng.normal(0.0003, 0.01, len(idx))), index=idx)
        fund = {}
        for i, c in enumerate(cols):
            rows, ends = [], pd.date_range('2013-03-31', '2026-09-30', freq='QE')
            for k, e in enumerate(ends):
                gr = 1.25 if good[i] else 0.95
                rev = 100 * gr ** (k / 4)
                f = (e + pd.Timedelta(days=40)).strftime('%Y-%m-%d')
                row = {'end': e.strftime('%Y-%m-%d')}
                for key, val in dict(rev=rev, eps=(1.0 if good[i] else -0.5) * gr ** (k / 4), gp=0.5 * rev, oi=(0.2 if good[i] else -0.05) * rev, ni=(0.15 if good[i] else -0.05) * rev,
                                     cfo=(0.2 if good[i] else -0.02) * rev, sh=100.0, assets=1000.0, liab=400.0, equity=600.0, cash=100.0).items():
                    row[key], row[key + '_filed'] = val, f
                rows.append(row)
            fund[c] = {'rows': rows}
        wins = [('S1_2015_2020', ('2015-01-01', '2020-12-31')), ('S2_2021_2026', ('2021-01-01', '2026-10-31')), ('todo', ('2015-01-01', '2026-10-31'))]
        res = fu.run(close, member, spy, fund, 0.997, wins)
        self.assertGreater(res['ventanas']['todo']['exceso_Q5_vs_universo_mensual_medio'], 0)
        self.assertGreater(res['ventanas']['todo']['ic_medio'], 0)
        self.assertTrue(res['criterios']['F3_permutacion']['pasa'])
        self.assertGreater(res['cobertura']['todo']['miembros_con_puntuacion_pct'], 80)
        self.assertIn('descriptivo_por_criterio_no_decide', res)
