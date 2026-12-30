import csv
from pathlib import Path
import unittest
import numpy as np
from accumulator import (ATM, CAP, N, GEAR, OIL, J_MM, bank, catches, cells, exposure,
                         gas_window, potential, read_air, replay)
from thaw_job import calls
from ratchet import G


class BankTests(unittest.TestCase):
    def test_integral_absolute_gas_gauge_output(self):
        gas,v=gas_window(12.,19.,CAP)
        x=np.linspace(0.,v,10001)
        p=(12.+ATM)*gas/(gas-x)-ATM
        self.assertAlmostEqual(p[0],12.)
        self.assertAlmostEqual(p[-1],19.)
        self.assertAlmostEqual(potential(v,gas,12.),CAP)
        self.assertAlmostEqual(np.trapezoid(p,x),CAP,places=4)
        for lo,hi in ((0.,12.),(12.,12.),(15.,OIL+.01)):
            with self.assertRaises(ValueError):gas_window(lo,hi,CAP)

    def test_thermal_exposure_is_causal(self):
        a=np.r_[np.full(10,-2.),np.ones(20)]
        self.assertTrue(np.allclose(exposure(a,6.)[:10],-2.))
        self.assertLess(exposure(a,6.)[-1],1.)
        self.assertTrue(np.array_equal(exposure(a,0.),a))
        b=cells(np.r_[np.full(25,-10.),np.full(25,8.)],'identical')
        self.assertEqual(b.shape,(N,50))
        self.assertTrue(np.allclose(b,b[0]))
        self.assertEqual(bank(b)['concurrent_return_h'],0)
        self.assertAlmostEqual(np.maximum(0,b[0]).sum(),78.10,places=2)

    def test_one_way_check_and_missing_teeth(self):
        unit=J_MM/GEAR
        movements=np.array([[.6,0.,.6,-.2],[.6,-.2,.6,0.]])*unit
        self.assertTrue(np.allclose(catches(movements,1.),[0.,0.,J_MM,0.]))
        self.assertAlmostEqual(catches(movements,0.).sum(),2.4*J_MM)
        r=replay(movements,'oil')
        self.assertAlmostEqual(r['boundary_J'],2.4*unit*20.)
        self.assertEqual(r['dispatches'],0)
        self.assertGreater(r['held_J'],0.)
        self.assertAlmostEqual(r['balance_J'],0.,places=6)
        self.assertEqual(replay(-np.ones((5,3)),'oil')['held_J'],0.)

    def test_conserve_many_cycles_and_partial_fills(self):
        _,limit=gas_window(12.,19.,CAP)
        steps=np.array([[2.5*limit,0.,0.,0.]])
        plain=replay(steps,'oil',capture=1.)
        self.assertEqual(plain['dispatches'],2)
        self.assertAlmostEqual(plain['shaft_J'],2*(CAP*.72-2.))
        for name,opts in [('oil',dict(leak=.2)),('ratchet',{})]:
            log=np.zeros((4,2))
            r=replay(steps,name,ask=np.array([0.,100.,200.,9000.]),log=log,**opts)
            self.assertEqual(r['met'],2)
            self.assertGreater(r['spilled_J'],0.)
            self.assertAlmostEqual(r['held_J'],0.)
            self.assertAlmostEqual(r['balance_J'],0.,places=5)
            self.assertAlmostEqual(log[:,1].sum(),r['shaft_J'])
            self.assertAlmostEqual(log[1,1],100.)
            self.assertAlmostEqual(log[2,1],200.)
            self.assertLess(log[-1,1],9000.)
        for args in (dict(leak=-1),dict(capture=1.2),dict(eta=0.),dict(ask=np.zeros(5))):
            with self.assertRaises(ValueError): replay(steps,'oil',**args)

    def test_two_year_calls_and_five_year_output(self):
        air=read_air()['Lulea']
        for n in (64,256):
            paths=cells(air,segments=n)
            self.assertEqual(bank(paths)['concurrent_return_h'],12)
            for name,kw,count in [('ratchet',{},127),('ratchet',dict(pitch=.1),142),
                                  ('oil',{},160),('oil',dict(leak=1.),124)]:
                result=replay(paths,name,**kw)
                self.assertEqual(result['dispatches'],count)
                self.assertLess(abs(result['balance_J']),1e-5)
            tail=air[3*8760:]
            paths=cells(tail,segments=n)
            ask=np.zeros(len(tail))
            ask[calls(tail)]=100*G/.4
            for kind,kw,fills in [('ratchet',{},33),('ratchet',dict(pitch=.1),34),
                                  ('oil',{},34),('oil',dict(leak=.1),31)]:
                r=replay(paths,kind,ask=ask,**kw)
                self.assertEqual(r['met'],fills)
                self.assertEqual(r['calls'],37)
                self.assertLessEqual(r['litres_at_1m_40pct'],3700.)

    def test_saved_sweep(self):
        for name,n in [('accumulator',264),('accumulator_duty',48)]:
            with Path('results/'+name+'.csv').open(encoding='utf8') as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),n)
            self.assertTrue(all(abs(float(r['balance_J']))<1.e-4 and
                                0<=float(r['shaft_J'])<=float(r['boundary_J']) for r in rows))
