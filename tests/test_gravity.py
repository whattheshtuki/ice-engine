import csv
import unittest
import numpy as np
from gravity import G, UP, cycle, scenarios
from thaw_job import calls, ledger, serve, shaft
from study import read_air, HOURS, evaluate


class ReturnTests(unittest.TestCase):
    def test_gravity_one_store(self):
        for p in (0,10,20):
            r=cycle(p)
            self.assertAlmostEqual(r['mass_kg']*G*r['height_mm']/1000,UP)
            self.assertAlmostEqual(r['net_Wh']*3600,UP*(1-p/20))
            self.assertAlmostEqual(r['water_Qin_J']-r['water_Qout_J'],UP-r['returned_to_water_J'],places=4)
            self.assertLessEqual(r['available_J'],r['water_Qin_J']*(1-263.15/281.15))
        self.assertAlmostEqual(cycle()['fall_h'],14.44,places=2)
        self.assertAlmostEqual(cycle()['held_h'],.754,places=3)

    def test_return_sensitivity(self):
        self.assertLess(cycle(air=8)['cycle_h'],cycle(air=2)['cycle_h'])
        for p in (0,10,20):
            self.assertAlmostEqual(cycle(p)['cycle_h'],cycle(p,n=256)['cycle_h'],delta=.005)
        for kw in [dict(p_back=21),dict(p_back=10,rise=.25),dict(generator=1.1),dict(air=-1)]:
            with self.assertRaises(ValueError):cycle(**kw)
        rows=list(scenarios())
        self.assertEqual(len(rows),42)
        for r in rows:
            self.assertGreaterEqual(r['entropy_JK'],0.)
            self.assertLess(abs(r['first_law_J']),.001)
            self.assertLessEqual(r['generated_Wh']*3600,r['available_J']+1.e-6)
            self.assertAlmostEqual(r['generated_Wh']-r['aux_Wh'],r['net_Wh'])

    def test_trigger_needs_a_fresh_freeze(self):
        air=[-2]*6+[2]*12+[-3]*5+[3]*4+[-2]*6+[2]*3
        self.assertEqual(calls(air).tolist(),[8,35])

    def test_capacity_and_timing(self):
        r,v=serve(np.array([0.,500.,0.]),[0,1,2])
        self.assertEqual(v[0],0.)
        self.assertAlmostEqual(v[1],10.)
        self.assertLess(v[2],3.)
        self.assertAlmostEqual(r['overflow_J'],150.)
        self.assertAlmostEqual(r['water_J'],sum(v)*G)
        self.assertEqual(r['full'],1)
        with self.assertRaises(ValueError):serve(np.array([-3.]),[0])

    def test_replay_and_reserve(self):
        air=read_air()['Lulea'][sum(HOURS[:3]):]
        gear=(0,8,4,.5,1)
        inc=ledger(gear,air)
        req=calls(air)
        self.assertEqual(len(req),37)
        self.assertEqual(serve(inc,req)[0]['full'],37)
        self.assertEqual(serve(inc,req,pump=.4)[0]['full'],17)
        self.assertEqual(serve(inc,req,leak=.001)[0]['full'],25)
        self.assertAlmostEqual(shaft(evaluate(gear,'Lulea',air,2)),2.052,places=3)

    def test_followup(self):
        air=read_air()['Lulea'][sum(HOURS[:3]):]
        q=calls(air)
        for g in ((0,16,4,.9,1),(2,36,4,.9,1)):
            inc=ledger(g,air,128)
            self.assertEqual(serve(inc,q,pump=.4)[0]['full'],36)
            self.assertEqual(serve(inc,q,pump=.4,capacity=300.)[0]['full'],37)
        with open('results/job_retry.csv',encoding='utf8') as f:
            retries=list(csv.DictReader(f))
        self.assertEqual(len(retries),34)
        top=max(retries,key=lambda r:(int(r['full']),float(r['litres']),-float(r['cost'])))
        self.assertEqual((top['drive'],top['MPa'],top['full']),('gear','16','55'))

    def test_exported_balances(self):
        for name in ['job_training','job_test','job_thermal','job_retry','job_replay']:
            with open('results/'+name+'.csv',encoding='utf8') as f:
                for r in csv.DictReader(f):
                    self.assertAlmostEqual(float(r['input_J']),sum(float(r[k]) for k in
                        ['overflow_J','loss_J','retained_J','pump_in_J']),places=4)
                    self.assertLessEqual(float(r['water_J']),float(r['pump_in_J']))
                    self.assertLessEqual(float(r['litres']),10*int(r['calls'])+1.e-6)
