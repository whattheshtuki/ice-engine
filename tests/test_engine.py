import json
import unittest
from pathlib import Path
import numpy as np
from iapws._iapws import _Melting_Pressure
from engine import (T0,V0,VI,DV,H0,HI,coexist,table,stop,state,simulate,
                    load,area,advance)
from study import GRID,read_air,evaluate,screen,BASE
from compare import buffer
from benchmark import benchmark

class EngineTests(unittest.TestCase):
    def test_replicates_papers(self):
        r=benchmark()
        self.assertAlmostEqual(r['2003']['meter_change_kWh'],130.3)
        self.assertAlmostEqual(r['2015']['model_Wh'],6.5,places=1)
        self.assertAlmostEqual(r['2019']['text_kJ'],34.9,places=1)
        self.assertGreater(r['2019']['kinetic_kJ'],r['2019']['text_kJ'])
        self.assertAlmostEqual(r['2019']['outside_Ih_219_to_220_kJ_L'],22.1,places=1)

    def test_reference_properties(self):
        self.assertAlmostEqual(T0,273.1525,places=3)
        self.assertAlmostEqual(VI/V0,1.0907,places=3)
        self.assertAlmostEqual((H0-HI)/1000,333.4,places=1)
        # IAPWS R14-08 verification point at 260 K.
        self.assertAlmostEqual(_Melting_Pressure(260.),138.268113,places=5)
        self.assertTrue(0 < _Melting_Pressure(253.15)/187-1 < .04)
        with self.assertRaises(ValueError): coexist(220e6)

    def test_clapeyron(self):
        for p in [0.,5e6,20e6,50e6]:
            t,vl,vi,hl,hi,*_=coexist(p)
            slope=1e6*(_Melting_Pressure(t+.0001)-_Melting_Pressure(t-.0001))/.0002
            self.assertLess(abs(slope*t*(vl-vi)/(hl-hi)-1),.001)

    def test_fixed_volume_dead_stroke(self):
        t,f,d,s=state(table(20),1.,0.)
        self.assertTrue(.05<f<.2 and t<T0)
        r,_=simulate([-.5]*480,peak=20.,gate=0.)
        self.assertGreater(r['max_p_MPa'],0.)
        self.assertEqual(r['work_J'],0.)
        self.assertAlmostEqual(r['max_p_MPa']+.101325,_Melting_Pressure(272.65),places=2)
        self.assertLess(stop(20),.9)

    def test_area_and_thermodynamics(self):
        for k in range(4):
            r,tr=simulate(np.repeat([-12.,10.],48),kind=k,record=True)
            u=np.linspace(0,1,10001)
            expected=np.trapezoid([load(k,a)*20e6 for a in u],u*DV*stop(20))
            self.assertAlmostEqual(r['work_J'],expected,places=4)
            self.assertLess(abs(r['first_law_J']),1e-4)
            self.assertGreater(r['Sgen_JK'],0.)
            self.assertEqual(r['cycles'],1)
            self.assertAlmostEqual(r['end_x'],0)
            # Strip sensible heating after reset for a closed thermodynamic cycle.
            hot=r['Qin_J']+r['end_deficit_J']
            self.assertLess(r['work_J'],hot*(1-261.15/283.15))
            self.assertAlmostEqual(hot-r['Qout_J'],expected,places=4)
            self.assertAlmostEqual(tr[:,4].sum(),expected,places=4)
            self.assertTrue(np.all((tr[:,1]>=0)&(tr[:,1]<=.901)))
            self.assertAlmostEqual(tr[:,2].max(),20)
            self.assertLessEqual(r['volume_m3'],DV)

    def test_heat_law(self):
        self.assertEqual(advance(20.,30.,1.,2.,2.),(1.,10.))
        self.assertAlmostEqual(advance(10.,1.,1.,10.,0.)[0],1-np.exp(-1))
        r,_=simulate([-10.]*48)
        fast,_=simulate([-10.]*48,film=20.)
        self.assertAlmostEqual(r['work_J'],fast['work_J'])
        self.assertLess(fast['cold_hours'],r['cold_hours'])

    def test_no_second_stroke_without_reset(self):
        a,_=simulate([-10.]*48)
        b,_=simulate([-10.]*480)
        self.assertAlmostEqual(a['work_J'],b['work_J'])
        self.assertAlmostEqual(b['cycles'],0)
        for air in ([5.]*72,[0.]*72):
            self.assertEqual(simulate(air)[0]['work_J'],0)
        self.assertLess(evaluate(BASE,'Lulea',np.full(8760,-10.),1)['annual_Wh'],0)

    def test_partial_reversals(self):
        a=np.repeat([-15.,2.,-3.,7.,-10.,8.], [4,1,3,4,2,20])
        for k in range(4):
            r,_=simulate(a,kind=k)
            self.assertLess(abs(r['first_law_J']),.001)
            self.assertGreaterEqual(r['Sgen_JK'],0.)
            self.assertAlmostEqual(r['returned_m3'],r['volume_m3'])
            self.assertLessEqual(r['work_J'],r['volume_m3']*20e6+.0001)

    def test_screen_convergence(self):
        a=read_air()['Lulea']
        self.assertEqual(len(a),43824)
        self.assertEqual(len(set(GRID)),2304)
        d=(2,36,4,.9,1)
        r=evaluate(d,'Lulea',a,5)
        fine=evaluate(d,'Lulea',a,5,segments=64)
        self.assertLess(abs(r['annual_Wh']/fine['annual_Wh']-1),.002)
        self.assertLess(r['annual_Wh'],r['gross_Wh'])
        self.assertAlmostEqual(r['annual_Wh'],r['converted_Wh']-r['reset_Wh']-r['idle_Wh'])

    def test_flywheel(self):
        self.assertEqual(buffer([100,50],0.,0.,1),[100,150,150])
        self.assertAlmostEqual(buffer([36],.01)[0],0.)
        self.assertEqual(buffer([100],.03)[0],0.)
        self.assertLess(buffer([100],0.,.02,12)[-1],80.)

    def test_shroud(self):
        a=read_air()
        r=simulate(a['Lulea'],control=0)[0]
        opened=simulate(a['Lulea'],control=2,leak=1.)[0]
        self.assertAlmostEqual(opened['work_J'],r['work_J'])
        solar=simulate(a['Lulea'],control=3,sun=a['Solar']-a['Lulea'])[0]
        self.assertGreater(solar['switches'],0)
        self.assertLess(abs(solar['first_law_J']),.001)
        self.assertGreater(solar['Sgen_JK'],0.)

    def test_grid_if_generated(self):
        path=Path('results/audit.json')
        if not path.exists(): self.skipTest("Run study.py for grid audit")
        audit=json.loads(path.read_text())
        self.assertEqual(sum(r['count'] for r in audit.values()),11520)
        for r in audit.values():
            self.assertLess(r['max_residual_J'],.001)
            self.assertGreaterEqual(r['min_entropy_JK'],0.)

if __name__=='__main__': unittest.main()
