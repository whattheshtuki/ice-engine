import csv
import json
from pathlib import Path
import unittest
import numpy as np

from ratchet import BASE, CASES, G, J_MM, pushes, read_air, store


class RatchetTests(unittest.TestCase):
    def test_pauses_and_reset(self):
        # 48 h cold includes a long plateau at full travel. Only one credit.
        rows, pending = pushes(BASE,np.r_[np.full(48,-10.),np.full(24,8.)])
        self.assertEqual(len(rows),1)
        self.assertAlmostEqual(pending,0.)
        self.assertAlmostEqual(rows[0][1],1183.244187,places=5)
        for n in (1,7,8,12):
            result=store([(i,rows[0][1]) for i in range(n)])
            self.assertEqual(result['releases'],int(n>=8))
            self.assertAlmostEqual(result['held_J']/J_MM,(n%8)*9)
        self.assertAlmostEqual(result['net_Wh'],(10000*G*.070*.72*.74-2)/3600)

    def test_short_pushes(self):
        # Two separate partial teeth slip away. One long push advances.
        rows=[(i,.6*J_MM) for i in (1,3)]
        self.assertEqual(store(rows,charge=1.)['held_J'],0.)
        self.assertAlmostEqual(store([(3,1.2*J_MM)],charge=1.)['held_J'],J_MM)
        self.assertAlmostEqual(store(rows,charge=1.,step=0.)['held_J'],1.2*J_MM)
        for kw in (dict(step=-1),dict(step=3),dict(charge=1.1),dict(hours=2)):
            with self.assertRaises(ValueError):store(rows,**kw)

    def test_weather(self):
        air=read_air()['Lulea']
        for name,drops in [('film',5),('middle',9),('high',15)]:
            for n in (64,128,256):
                rows,pending=pushes(CASES[name],air,n)
                r=store(rows,hours=len(air))
                self.assertEqual(r['releases'],drops)
                self.assertLess(abs(r['balance_J']),.00001)
                self.assertGreaterEqual(pending,0)
                if name=='film':
                    self.assertEqual(store(rows,step=10.)['releases'],0)
                    self.assertEqual(store(rows,step=.1)['releases'],6)
                    self.assertLess(store(rows,hours=len(air),idle_uW=120.)['net_Wh'],0)

    def test_unfinished(self):
        rows,pending=pushes(BASE,np.full(24,-10.))
        self.assertEqual(rows,[])
        self.assertGreater(pending,0)
        self.assertEqual(store(rows)['net_Wh'],0)

    def test_conservation_and_viewer(self):
        page=Path('ratchet.html').read_text(encoding='utf8')
        samples=json.loads(page.split('const samples=')[1].split(';')[0])
        self.assertEqual(len(samples),21)
        with open('results/ratchet.csv',encoding='utf8') as f:
            grid=list(csv.DictReader(f))
        self.assertEqual(len(grid),675)
        for r in grid:
            self.assertLess(abs(float(r['balance_J'])),1.e-5)
            self.assertLessEqual(float(r['net_Wh'])*3600,float(r['shaft_J'])+1.e-6)
            if r['loss']=='passive' and r['height_mm']=='70.0' and float(r['step_mm']) in (.1,1.,10.):
                key=f"{r['site']}/{r['load']}/{float(r['step_mm']):g}"
                stream=samples[key]
                self.assertEqual(len(stream),int(r['pushes']))
                self.assertAlmostEqual(sum(x[3] for x in stream)/3600,float(r['net_Wh']))
                self.assertEqual(sum(x[3]>0 for x in stream),int(r['releases']))
