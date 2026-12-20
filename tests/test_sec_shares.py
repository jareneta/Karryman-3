import unittest

import sec_fundamentals as sec


def facts(entries):
    return {'facts': {'us-gaap': {'WeightedAverageNumberOfDilutedSharesOutstanding': {'units': {'shares': entries}}}}}


class Shares(unittest.TestCase):
    def test_cuarto_trimestre_no_se_deriva_restando(self):
        ent = [{'start': '2020-10-01', 'end': '2020-12-31', 'filed': '2021-02-01', 'val': 100.0},   # trimestre natural
               {'start': '2020-01-01', 'end': '2020-03-31', 'filed': '2020-05-01', 'val': 100.0},
               {'start': '2020-01-01', 'end': '2020-09-30', 'filed': '2020-11-01', 'val': 100.0},   # 9 meses acumulados (no es un trimestre)
               {'start': '2020-01-01', 'end': '2020-12-31', 'filed': '2021-02-01', 'val': 100.0}]   # anual
        m = sec._shares(facts(ent), sec.FLOW_TAGS['sh'][0], 'shares')
        self.assertEqual(m['2020-12-31'], ('2021-02-01', 100.0))
        self.assertEqual(m['2020-03-31'], ('2020-05-01', 100.0))
        self.assertNotIn('2020-09-30', m)

    def test_sin_trimestre_se_usa_el_anual_no_una_resta(self):
        ent = [{'start': '2020-01-01', 'end': '2020-12-31', 'filed': '2021-02-01', 'val': 1000.0},
               {'start': '2020-01-01', 'end': '2020-09-30', 'filed': '2020-11-01', 'val': 990.0}]
        m = sec._shares(facts(ent), sec.FLOW_TAGS['sh'][0], 'shares')
        self.assertEqual(m['2020-12-31'][1], 1000.0)               # no 1000 - 990 = 10

    def test_primer_valor_presentado(self):
        ent = [{'start': '2020-01-01', 'end': '2020-03-31', 'filed': '2020-06-01', 'val': 105.0},
               {'start': '2020-01-01', 'end': '2020-03-31', 'filed': '2020-05-01', 'val': 100.0}]
        m = sec._shares(facts(ent), sec.FLOW_TAGS['sh'][0], 'shares')
        self.assertEqual(m['2020-03-31'], ('2020-05-01', 100.0))

    def test_parse_companyfacts_usa_la_funcion(self):
        ent = [{'start': '2020-01-01', 'end': '2020-12-31', 'filed': '2021-02-01', 'val': 1000.0}]
        rows = sec.parse_companyfacts(facts(ent))
        self.assertEqual(rows[0]['sh'], 1000.0)


if __name__ == '__main__':
    unittest.main()
