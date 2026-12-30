import unittest
from edge_cases import pump_reference, warm_source


class EdgeCases(unittest.TestCase):
    def test_reset_only(self):
        a, b = warm_source(2.), warm_source(30.)
        self.assertEqual(a['freeze_h'], b['freeze_h'])
        self.assertEqual(a['ice_out_J'], b['ice_out_J'])
        self.assertLess(b['melt_C'], -1.5)
        self.assertAlmostEqual(a['reset_h'], 60.28, places=1)
        self.assertAlmostEqual(b['reset_h'], 4.064, places=2)
        self.assertLess(b['after_10mW_mW'], 0)
        self.assertAlmostEqual(b['mean_cycle_net_mW'], 1000*b['net_Wh']/b['cycle_h'])
        self.assertAlmostEqual(b['water_Qin_J']-b['water_Qout_J'], b['ice_out_J'], places=3)

    def test_same_lift(self):
        r = pump_reference()
        self.assertEqual(r['days'], 731)
        self.assertEqual(r['litres'], 10*r['full'])
        self.assertAlmostEqual(r['litres_day'], .506, places=3)
        self.assertAlmostEqual(r['pump_Wh'], 2.52, places=2)
        self.assertAlmostEqual(r['electricity_cents'], .252, places=3)
        self.assertEqual(pump_reference(price=0.)['electricity_cents'], 0)
