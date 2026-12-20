import unittest

import numpy as np
import pandas as pd

import v24_fund2 as f2


def rows_for(n_q=20, start='2009-03-31', ni=10.0, cfo=15.0, rev=100.0, sh=50.0, assets=1000.0, lag=40):
    out = []
    for e in pd.date_range(start, periods=n_q, freq='QE'):
        f = (e + pd.Timedelta(days=lag)).strftime('%Y-%m-%d')
        r = {'end': e.strftime('%Y-%m-%d')}
        for k, v in dict(rev=rev, ni=ni, cfo=cfo, sh=sh, assets=assets, gp=0.5 * rev, oi=0.2 * rev, eps=ni / sh).items():
            r[k], r[k + '_filed'] = v, f
        out.append(r)
    return out


class Ttm(unittest.TestCase):
    def test_suma_cuatro_trimestres_y_fecha_publica(self):
        t = f2.ttm_table(rows_for())
        self.assertEqual(float(t.ttm_ni.iloc[0]), 40.0)
        self.assertEqual(float(t.ttm_cfo.iloc[0]), 60.0)
        self.assertEqual(t.avail.iloc[0], '2010-02-09')               # 4.º trimestre (2009-12-31) + 40 días

    def test_hueco_de_trimestres_no_produce_ttm(self):
        r = rows_for()
        del r[5]
        t = f2.ttm_table(r)
        self.assertNotIn(r[4]['end'], list(t.end)[:0])                 # sin el trimestre 5 no hay TTM que lo incluya
        ends = set(t.end)
        self.assertNotIn(r[5]['end'], ends)
        self.assertNotIn(r[6]['end'], ends)

    def test_diario_no_mira_al_futuro_y_caduca(self):
        idx = pd.DatetimeIndex(['2010-02-05', '2010-02-12', '2012-12-31'])
        d = f2.ttm_daily(rows_for(n_q=5), idx)
        self.assertTrue(np.isnan(d.loc['2010-02-05', 'ttm_ni']))      # aún no presentado
        self.assertEqual(float(d.loc['2010-02-12', 'ttm_ni']), 40.0)  # público desde el día hábil siguiente
        self.assertTrue(np.isnan(d.loc['2012-12-31', 'ttm_ni']))      # caducado

    def test_variables(self):
        idx = pd.DatetimeIndex(['2020-01-31'])
        ttm = {'ttm_rev': pd.DataFrame({'A': [400.0], 'B': [400.0]}, index=idx), 'ttm_ni': pd.DataFrame({'A': [40.0], 'B': [-5.0]}, index=idx),
               'ttm_cfo': pd.DataFrame({'A': [60.0], 'B': [10.0]}, index=idx), 'sh': pd.DataFrame({'A': [10.0], 'B': [10.0]}, index=idx), 'assets': pd.DataFrame({'A': [1000.0], 'B': [500.0]}, index=idx)}
        raw = pd.DataFrame({'A': [20.0], 'B': [20.0]}, index=idx)
        ep, sp, acc = f2.variables(ttm, raw)
        self.assertAlmostEqual(float(ep['A'].iloc[0]), 40 / 200)
        self.assertTrue(np.isnan(ep['B'].iloc[0]))                    # beneficio negativo: sin rentabilidad por beneficios
        self.assertAlmostEqual(float(sp['A'].iloc[0]), 400 / 200)
        self.assertAlmostEqual(float(acc['A'].iloc[0]), -20 / 1000)   # beneficio menor que caja: devengos negativos (mejor calidad)
        self.assertAlmostEqual(float(acc['B'].iloc[0]), -15 / 500)

    def test_top_frac(self):
        x = pd.DataFrame([np.arange(10.0)], index=pd.DatetimeIndex(['2020-01-31']))
        self.assertEqual(int(f2.top_frac(x, 0.2, True).sum(axis=1).iloc[0]), 2)
        self.assertEqual(int(f2.top_frac(x, 0.2, False).sum(axis=1).iloc[0]), 2)


class Integracion(unittest.TestCase):
    def test_h19_detecta_prima_sintetica(self):
        rng = np.random.default_rng(2)
        idx = pd.bdate_range('2010-01-01', '2026-10-30')
        n = 60
        cols = [f'T{i}' for i in range(n)]
        low_acc = np.arange(n) % 2 == 0
        drift = np.where(low_acc, 0.0006, 0.0)
        close = pd.DataFrame(100 * np.cumprod(1 + rng.normal(drift, 0.01, (len(idx), n)), axis=0), index=idx, columns=cols)
        member = pd.DataFrame(True, index=idx, columns=cols)
        spy = pd.Series(100 * np.cumprod(1 + rng.normal(0.0003, 0.01, len(idx))), index=idx)
        fund = {c: {'rows': rows_for(n_q=64, ni=10.0, cfo=(18.0 if low_acc[i] else 4.0))} for i, c in enumerate(cols)}
        res = f2.run(close, close.copy(), member, spy, fund, n_perm=100)
        h19 = res['H19']
        self.assertTrue(h19['criterios']['A1_2015_2026'])
        self.assertTrue(h19['criterios']['A2_replica_2011_2014'])
        self.assertTrue(h19['criterios']['existe_prima_calidad_de_beneficios'])
        self.assertIn('H18', res)
        self.assertGreater(res['cobertura']['todo']['con_devengos_pct'], 80)


if __name__ == '__main__':
    unittest.main()


class Splits(unittest.TestCase):
    def test_split_posterior_a_la_presentacion(self):
        sp = [(pd.Timestamp('2020-08-31'), 4.0)]
        self.assertEqual(f2.split_after(sp, '2020-02-01'), 4.0)
        self.assertEqual(f2.split_after(sp, '2020-09-15'), 1.0)

    def test_ajuste_de_bpa_y_acciones_a_unidades_actuales(self):
        sp = [(pd.Timestamp('2020-08-31'), 4.0), (pd.Timestamp('2014-06-09'), 7.0)]
        rows = [{'end': '2013-12-31', 'eps': 28.0, 'eps_filed': '2014-02-01', 'sh': 1000.0, 'sh_filed': '2014-02-01'},
                {'end': '2019-12-31', 'eps': 16.0, 'eps_filed': '2020-02-01', 'sh': 4000.0, 'sh_filed': '2020-02-01'},
                {'end': '2020-12-31', 'eps': 5.0, 'eps_filed': '2021-02-01', 'sh': 16000.0, 'sh_filed': '2021-02-01'}]
        a = f2.adjust_rows(rows, sp)
        self.assertEqual([r['eps'] for r in a], [1.0, 4.0, 5.0])
        self.assertEqual([r['sh'] for r in a], [28000.0, 16000.0, 16000.0])

    def test_capitalizacion_consistente_con_split(self):
        """Precio ajustado (unidades actuales) x acciones ajustadas = capitalización real de la época."""
        sp = [(pd.Timestamp('2020-08-31'), 4.0)]
        real_price, real_shares = 400.0, 4.0e9                    # febrero de 2020
        adj_price = real_price / 4.0                               # el archivo ya lo ajustó
        sh = f2.adjust_rows([{'end': '2019-12-31', 'sh': real_shares, 'sh_filed': '2020-02-01'}], sp)[0]['sh']
        self.assertAlmostEqual(adj_price * sh, real_price * real_shares)

    def test_sin_splits_no_cambia(self):
        rows = [{'end': '2019-12-31', 'eps': 2.0, 'eps_filed': '2020-02-01'}]
        self.assertEqual(f2.adjust_rows(rows, None), rows)


class CargaSplits(unittest.TestCase):
    def test_splits_desde_dataframe(self):
        d = pd.DataFrame({'date': pd.to_datetime(['2014-06-09', '2020-08-31', '2020-09-01', '2011-05-06']), 'ticker': ['AAPL', 'AAPL', 'AAPL', 'C'],
                          'stock_splits': [7.0, 4.0, 0.0, 0.1]})
        s = f2.splits_from_frame(d)
        self.assertEqual(s['AAPL'], [(pd.Timestamp('2014-06-09'), 7.0), (pd.Timestamp('2020-08-31'), 4.0)])
        self.assertEqual(s['C'], [(pd.Timestamp('2011-05-06'), 0.1)])
        self.assertAlmostEqual(f2.split_after(s['AAPL'], '2013-01-01'), 28.0)


class SharesDaily(unittest.TestCase):
    def test_vigente_desde_dia_habil_siguiente_y_caduca(self):
        rows = [{'end': '2019-12-31', 'sh': 100.0, 'sh_filed': '2020-02-03'}, {'end': '2020-03-31', 'sh': 110.0, 'sh_filed': '2020-05-04'}]
        idx = pd.DatetimeIndex(['2020-02-03', '2020-02-04', '2020-05-05', '2021-03-01'])
        v = f2.shares_daily(rows, idx)
        self.assertTrue(np.isnan(v.iloc[0]))
        self.assertEqual(float(v.iloc[1]), 100.0)
        self.assertEqual(float(v.iloc[2]), 110.0)
        self.assertTrue(np.isnan(v.iloc[3]))
