import unittest
import csv
from itertools import groupby
from math import isclose
from pathlib import Path
from scale import case, geometry, read_air, REFERENCE_L, FORMS, VOLUMES
from study import evaluate, simulate, path_params
from rescue import flowing
from sensor import reserve, study_sensor

def read_results(stem):
    with Path('results',stem+'.csv').open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

class ScalingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.air=read_air()['Lulea']
        cls.cases={(f,v):case(cls.air,v,f) for f in FORMS for v in VOLUMES}

    def test_geometry(self):
        self.assertAlmostEqual(geometry(REFERENCE_L,'similar')[2],4.)
        self.assertAlmostEqual(self.cases['compact',1000]['area_m2'],6.)
        self.assertAlmostEqual(self.cases['bank',10000]['area_m2'],2500.)
        self.assertAlmostEqual(self.cases['similar',1000]['area_m2']/self.cases['similar',1]['area_m2'],100.)
        self.assertRaises(ValueError,geometry,0,'bank')

    def test_exact_reference(self):
        orig=evaluate((2,36,4,.90,1),'Lulea',self.air,5)
        result=case(self.air,REFERENCE_L,'similar',segments=16)
        self.assertAlmostEqual(result['net_Wh_y'],orig['annual_Wh'],places=9)

    def test_specific_work_and_time(self):
        ref=self.cases['bank',1]
        for (f,v),r in self.cases.items():
            self.assertAlmostEqual(r['one_stroke_gross_Wh']/v,ref['one_stroke_gross_Wh'])
            if f=='bank':
                self.assertAlmostEqual(r['net_Wh_y']/v,ref['net_Wh_y'])
                self.assertAlmostEqual(r['cold_to_cutoff_h'],ref['cold_to_cutoff_h'])
            if v>=10 and f=='similar':
                self.assertGreater(r['cold_to_cutoff_h'],ref['cold_to_cutoff_h'])
                self.assertLess(r['equiv_strokes_per_year'],ref['equiv_strokes_per_year'])

    def test_conservation_and_convergence(self):
        for (f,v),r in self.cases.items():
            self.assertLess(abs(r['residual_J_kg']),.001)
            self.assertGreater(r['entropy_J_K_kg'],0.)
            self.assertLessEqual(r['max_ice'],.9000001)
            self.assertLessEqual(r['max_gauge_MPa'],36.000001)
            self.assertAlmostEqual(r['net_Wh_y'],r['converted_Wh_y']-r['return_drag_Wh_y']
                                   -r['events_Wh_y']-r['standby_Wh_y'])
            self.assertAlmostEqual(r['mean_W']*8764.8,r['net_Wh_y'])
            if v>=1000:
                finer=case(self.air,v,f,segments=128)
                for field in ['cold_to_cutoff_h','net_Wh_y']:
                    self.assertTrue(isclose(finer[field],r[field],rel_tol=.005))

    def test_shared_seasonal_gap(self):
        # All identical cells are driven by the same hourly weather record.
        _,trace=simulate(self.air,**path_params((2,36,4,.9,1),'Lulea',segments=64),record=True)
        for n in (1,10000):
            dry=n*trace[:,4]<1e-7
            self.assertEqual(max(len(list(g)) for k,g in groupby(dry) if k),3934)

    def test_industrial_reselection(self):
        # Independently compare the 100% film retry to the original grid.
        original=[{k:float(x) if k not in ('scenario','drive') else x for k,x in r.items()}
                  for r in read_results('grid') if r['scenario']=='Waste']
        runs=read_results('industrial_retry')
        self.assertEqual(len(runs),21)
        for r in runs:
            q=float(r['net_Wh_y'])
            self.assertAlmostEqual(q,float(r['net_before_flow_Wh_y'])-float(r['pumping_Wh_y']))
            self.assertAlmostEqual(q,float(r['mean_mW'])*8.76)
            self.assertEqual(q>0,float(r['dp_kPa'])<float(r['best_possible_break_even_kPa']))
        base={float(r['dp_kPa']):r for r in runs if float(r['film_fraction'])==1.}
        for check in flowing(original):
            r=base[check['dp_kPa']]
            self.assertEqual(r['drive'],check['drive'])
            self.assertAlmostEqual(float(r['net_Wh_y']),check['net_Wh_y'])
        self.assertLess(float(base[10]['net_Wh_y']),0.)
        self.assertAlmostEqual(float(base[1]['net_Wh_y']),25.88658,places=4)
        self.assertAlmostEqual(float(base[1]['switch_control_Wh_y']),1460/3600+.00005*8760)
        self.assertAlmostEqual(float(base[1]['best_possible_break_even_kPa']),2.26154,places=4)

    def test_large_design_search_and_film_data(self):
        runs=read_results('scale_retune')
        self.assertEqual(len(runs),528)
        self.assertEqual(len({tuple(r.values())[:5] for r in runs}),528)
        for r in read_results('scale'):
            if r['setting']!='reference':continue
            v=int(r['litres'])
            ref=self.cases[r['form'],v]
            for key in ('net_Wh_y','area_m2','cold_to_cutoff_h','mean_W'):
                self.assertAlmostEqual(ref[key],float(r[key]))
            if v<1000 or r['form']=='bank':continue
            candidates=[c for c in runs if c['litres']==r['litres'] and c['form']==r['form']]
            self.assertEqual(len(candidates),132)
            baseline=next(c for c in candidates if c['drive']=='spring' and
                          float(c['pressure_MPa'])==36 and float(c['cutoff'])==.9)
            self.assertAlmostEqual(float(baseline['net_Wh_y']),ref['net_Wh_y'])
            self.assertGreaterEqual(max(float(c['net_Wh_y']) for c in candidates),ref['net_Wh_y'])

    def test_cyclic_reserve(self):
        self.assertIsNone(reserve([-2,1]))
        self.assertEqual(reserve([-3,8,-4]),7)   # deficit crosses cycle boundary
        self.assertEqual(reserve([-1,1,-2,2]),2)
        self.assertEqual(reserve([0,2]),0)

    def test_sensor_service(self):
        runs=study_sensor()
        self.assertEqual(len(runs),12)
        for r in runs:
            self.assertEqual(r['sustained'],r['load_uW']<=r['limit_uW'])
            self.assertEqual(r['sustained'],r['storage_balance_Wh_y']>=0)
            self.assertEqual(r['sustained'],r['usable_buffer_mWh'] is not None)
        at_1mW=[r for r in runs if r['load_uW']==1000]
        self.assertEqual([r['sustained'] for r in at_1mW],[True,True,False])
        self.assertAlmostEqual(at_1mW[1]['usable_buffer_mWh'],42.516,places=3)
        self.assertAlmostEqual(at_1mW[0]['pre_storage_net_Wh_y'],25.88415,places=4)
