import unittest
import csv,json
from pathlib import Path
import numpy as np
from gearing import cold, direct, lift, G, choices, matched_ratios
from engine import simulate
from shift import play
from study import read_air, evaluate

class ResistanceTests(unittest.TestCase):
    def test_stroke_and_hydraulics(self):
        r=cold(-10,48,20)
        self.assertAlmostEqual(r['gross_J'],r['swept_mL']*20)
        self.assertAlmostEqual(r['shaft_J'],1198.8626,places=3)
        a=direct()
        self.assertAlmostEqual(a[0]['one_tonne_mm'],159.28,places=2)
        self.assertAlmostEqual(a[0]['one_tonne_mm'],10*a[0]['ten_tonnes_mm'])
        self.assertAlmostEqual(a[0]['ten_tonnes_mm']*10*G,r['gross_J'])
        self.assertEqual(a[-1]['load_J'],0)
        self.assertTrue(all(0<=x['load_J']<=r['gross_J']+.0001 for x in a))
        self.assertLess(a[2]['load_J'],a[0]['load_J'])

    def test_stall_and_time(self):
        r=cold(-3,12,30)
        self.assertEqual(r['gross_J'],0)
        self.assertAlmostEqual(r['achieved_MPa'],28.367,places=2)
        self.assertAlmostEqual(r['ice'],.13760,places=4)
        self.assertGreater(cold(-3,24,30)['shaft_J'],120)
        limit=cold(-3,96,40)
        self.assertEqual(limit['shaft_J'],0.)
        self.assertAlmostEqual(limit['achieved_MPa'],limit['equilibrium_limit_MPa'],places=2)
        self.assertGreater(cold(-5,12,40)['shaft_J'],0.)
        for p in (13,26,30):
            self.assertAlmostEqual(cold(-3,12,p)['shaft_J'],cold(-3,12,p,steps=256)['shaft_J'],delta=.02)

    def test_fixed_weight(self):
        a=matched_ratios([cold(-3,12,k) for k in range(1,41)])
        self.assertEqual(max(a,key=lambda r:r['shaft_J'])['request_MPa'],13)
        self.assertAlmostEqual(a[25]['relative_speed_ratio'],2.0252,places=4)
        self.assertLess(a[25]['shaft_J'],a[12]['shaft_J']/4)
        for r in a:
            self.assertAlmostEqual(r['one_tonne_mm']*G,r['shaft_J'])
            self.assertAlmostEqual(r['one_tonne_mm'],r['relative_speed_ratio']*
                                   a[12]['one_tonne_mm']*r['swept_mL']/a[12]['swept_mL'])

    def test_fixed_replay_matches_original(self):
        air=read_air()['Lulea']
        for p in (12,20,40):
            r=play(air,5,p,p,-99)
            ref=evaluate((0,p,9,.9,0),'Lulea',air,5,segments=32)
            self.assertAlmostEqual(r['net_Wh_y'],ref['annual_Wh'])
            self.assertEqual(r['shifts_y'],0)
        self.assertRaises(ValueError,simulate,air,kind=2,gear_pair=(30,-3))

    def test_selector_only_shifts_at_reset(self):
        # Weather changes after the first hour. Ratio stays latched through pressure and travel.
        coldstart=np.r_[-2.,np.full(10,-10.)]
        r,h=simulate(coldstart,peak=10.,length=9.,film=8.,gear_pair=(40,-3),record=True)
        self.assertEqual(r['gear_changes'],0)
        self.assertEqual(r['final_load_MPa'],10.)
        b,_=simulate(np.r_[coldstart,np.full(60,10.),-10.],peak=10.,length=9.,film=8.,gear_pair=(40,-3))
        self.assertEqual(b['gear_changes'],1)
        self.assertEqual(b['final_load_MPa'],40.)
        self.assertLess(abs(b['first_law_J']),.001)
        self.assertGreater(b['Sgen_JK'],0.)

    def test_published_trials(self):
        with open('results/gear_trials.csv',encoding='utf8') as f:rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),2520)
        self.assertTrue(all(abs(float(r['first_law_J']))<.001 and float(r['entropy_JK'])>=0 for r in rows))
        page=Path('gearbox.html').read_text(encoding='utf8')
        values=json.loads(page.split('const trials=')[1].split(';')[0])
        self.assertEqual(values,[[round(float(r[k]),8) for k in ('shaft_J','swept_mL','ice','achieved_MPa','equilibrium_limit_MPa')]
                                for r in rows if r['drive']=='gear'])
        with open('results/shift_training.csv',encoding='utf8') as f:training=list(csv.DictReader(f))
        self.assertEqual(len(training),1160)
        with open('results/shift_check.csv',encoding='utf8') as f:check=list(csv.DictReader(f))
        for mode in ('fixed','pair'):
            win=max((r for r in training if r['mode']==mode),key=lambda r:float(r['net_Wh_y']))
            self.assertEqual(win['selected'],'1')
            r=next(r for r in check if r['mode']==mode and r['period']=='2024-25')
            for k in ('low_MPa','high_MPa','threshold_C'):self.assertEqual(r[k],win[k])
            repeat=play(read_air()['Lulea'][3*8760:],2,float(r['low_MPa']),float(r['high_MPa']),float(r['threshold_C']))
            self.assertAlmostEqual(repeat['net_Wh_y'],float(r['net_Wh_y']))
