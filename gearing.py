"""Resistance seen by the water, fixed-load speed ratios and an ideal hydraulic ram.

Each cold trial starts with 1 kg of liquid at coexistence. These are single
pushes. The annual experiments and their reset debits are in study.py.
"""
from itertools import combinations
from math import isclose
import json
from pathlib import Path
import numpy as np
from iapws._iapws import _Melting_Pressure
from engine import DRIVE, P0, simulate, coexist
from study import path_params, write

G=9.80665
ROOMS=(-2,-3,-4,-5,-6,-8,-10)
DURATIONS=(6,12,24)
DRAG,ETA=DRIVE[0,1:3]

def cold(air,hours,pressure,kind=0,steps=128):
    # The gear train and hydraulic ram share the SAME constant input load.
    # Pressure here is total resistance, including the input drag allowance.
    g=(kind,pressure,9,.9,0)
    record=np.full(hours,float(air))
    r,t=simulate(record,**path_params(g,'Lulea',segments=steps),record=True)
    if abs(r['first_law_J'])>.001 or r['Sgen_JK']<-.00001:raise ValueError(r)
    v=r['volume_m3']*1e6
    w=r['work_J']
    _,drag,tx,*_=DRIVE[kind]
    shaft=tx*max(0,w-v*drag)
    if kind==0 and not isclose(w,v*pressure,abs_tol=1e-6):raise ValueError('p dV mismatch')
    return dict(air_C=air,hours=hours,drive=['gear','gas','spring'][kind],
                load_MPa=pressure,melting_at_peak_C=coexist(pressure*1.e6)[0]-273.15,
                equilibrium_limit_MPa=_Melting_Pressure(273.15+air)-P0/1.e6,
                achieved_MPa=r['max_p_MPa'],ice=r['max_ice'],swept_mL=v,
                gross_J=w,shaft_J=shaft,active_cold_h=r['cold_hours'],
                first_law_J=r['first_law_J'],entropy_JK=r['Sgen_JK'],
                hourly_peak_shaft_mW=tx*max(0,max(t[:,4]-drag*np.diff(t[:,3],prepend=0)))/3.6)

def lift(energy_J,tonnes):
    return energy_J/(tonnes*1000*G)*1000 # mm

def matched_ratios(rows):
    # Fixed 1-tonne ideal output. Vary speed gain, referenced to the 13 MPa case.
    # By virtual work: mg * dh/dV = eta * (p - drag).
    out=[]
    for r in rows:
        if r['hours']!=12 or r['air_C']!=-3 or r['drive']!='gear':continue
        p=r['load_MPa']
        out.append(dict(request_MPa=p,relative_speed_ratio=(p-DRAG)/(13.-DRAG),
                        swept_mL=r['swept_mL'],one_tonne_mm=lift(r['shaft_J'],1),
                        shaft_J=r['shaft_J'],max_pressure_MPa=r['achieved_MPa']))
    return out

def direct():
    # Oil comes directly from a separator. No gas stage, no gear efficiency.
    # Loss limits are scenario assumptions. Gross flow is held fixed here.
    ref=cold(-10,48,20)
    out=[]
    for efficiency in (1.,.75):
        for flow_loss in (0.,.1,1.,3.,5.,6.):
            delivered=max(0,ref['swept_mL']-flow_loss*ref['active_cold_h'])
            work=20*delivered*efficiency
            out.append(dict(scenario='direct_ram',hours=ref['active_cold_h'],
                            total_mL=ref['swept_mL'],loss_mL_per_h=flow_loss,
                            transfer=efficiency,load_J=work,
                            one_tonne_mm=lift(work,1),ten_tonnes_mm=lift(work,10)))
    return out

def choices(rows):
    # Equal mix of seven independent, fully reset nights. No forecast costs.
    # Evaluate the best single ratio, best pair and best per-night setting.
    w=np.array([[r['shaft_J'] for r in rows if r['air_C']==a and r['hours']==12 and
                r['drive']=='gear'] for a in ROOMS])
    assert w.shape==(len(ROOMS),40)
    fixed=w.mean(axis=0).argmax()
    i,j=max(combinations(range(40),2),key=lambda ab:w[:,ab].max(axis=1).sum())
    picked=np.where(w[:,i]>w[:,j],i,j)
    return [dict(air_C=a,fixed_MPa=fixed+1,fixed_J=w[n,fixed],pair_MPa=picked[n]+1,
                 pair_J=w[n,picked[n]],best_MPa=1+w[n].argmax(),best_J=w[n].max())
            for n,a in enumerate(ROOMS)]

def run():
    rows=[cold(a,h,p,k) for a in ROOMS for h in DURATIONS for k in range(3) for p in range(1,41)]
    write('gear_trials.csv',rows)
    packed=[[round(float(r[k]),8) for k in ('shaft_J','swept_mL','ice','achieved_MPa','equilibrium_limit_MPa')]
            for r in rows if r['drive']=='gear']
    template=Path('tools/lever.html').read_text(encoding='utf8')
    Path('gearbox.html').write_text(template.replace('/*TRIALS*/',json.dumps(packed,separators=(',',':'))),encoding='utf8')
    write('gear_ratio.csv',matched_ratios(rows))
    write('direct_ram.csv',direct())
    opts=choices(rows)
    write('gear_choices.csv',opts)
    for k in ('fixed_J','pair_J','best_J'):print(k,np.mean([r[k] for r in opts]))
    for k in ('gear','gas','spring'):
        print(max((r for r in rows if r['hours']==12 and r['air_C']==-3 and r['drive']==k),key=lambda r:r['shaft_J']))
    print(direct()[0])

if __name__=='__main__':run()
