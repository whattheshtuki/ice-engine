import csv
from pathlib import Path
import unittest
import numpy as np
from ratchet_audit import weather, replay, scenarios


class RatchetAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.air, cls.sun = weather()
        with Path('results/ratchet_audit.csv').open(encoding='utf8') as f:
            cls.table = {r['case']:r for r in csv.DictReader(f)}

    def test_count_from_position(self):
        r = replay(self.air['linear'],self.sun,'film')
        with Path('results/ratchet_events.csv').open(encoding='utf8') as f:
            events = [e for e in csv.DictReader(f) if e['site']=='Lulea' and
                      e['load']=='film' and float(e['step_mm'])==1.]
        self.assertEqual(len(events),r['pushes'])
        self.assertEqual(r['full_strokes'],19)
        self.assertEqual(r['advanced'],sum(float(e['advance_mm'])>0 for e in events))
        self.assertEqual(r['release_hours'],' '.join(e['hour'] for e in events if e['release']=='1'))
        self.assertEqual(r['caught_mm'],r['drops']*70+r['spill_mm']+r['held_mm'])
        self.assertEqual((r['caught_mm'],r['drops'],r['spill_mm'],r['held_mm']),(393.,5,15.,28.))
        self.assertAlmostEqual(r['balance_Wh'],sum(float(e['electric_after_trip_J']) for e in events)/3600)
        days = self.air['linear'].reshape(-1,24)
        self.assertEqual(np.sum((days.min(1)<0)&(days.max(1)>0)),423)

    def test_scenarios(self):
        self.assertEqual(set(self.table),set(dict(scenarios())))
        for name,params in scenarios():
            a = self.air[params.get('gaps','linear')]
            fresh = replay(a,self.sun,name,**params)
            for k in ('release_hours','drops','advanced'):
                self.assertEqual(str(fresh[k]),self.table[name][k])
            self.assertAlmostEqual(fresh['balance_Wh'],float(self.table[name]['balance_Wh']))
            self.assertGreaterEqual(fresh['released_Wh'],fresh['balance_Wh'])
        self.assertEqual([int(self.table[k]['drops']) for k in ('film','previous','next',
                         'film_cover_100','thin_fins','thin_fins_fixed_100','thin_fins_cover_100')],
                         [5,5,5,7,11,17,18])
