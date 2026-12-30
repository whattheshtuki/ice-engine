"""One-way storage across piston reversals, then one generator discharge.

Run python ratchet.py from the project root. Mechanical assumptions are in
docs/ratchet.md. The height scale is a work equivalent, not a hardware design.
"""
import csv
import json
from math import floor, isclose, isfinite
from pathlib import Path

import numpy as np

from engine import simulate, DRIVE, stop, DV
from gearing import G
from study import BASE, read_air, path_params, write
from thaw_job import ledger

MASS = 10000.
J_MM = MASS*G/1000
CASES = {'film': BASE, 'middle': (0,16,4,.9,1), 'high': (0,36,4,.9,1)}


def pushes(gear, air, n=128):
    """Group a forward stroke and any pauses, ending at first backward travel."""
    assert gear[0] == 0
    r, trace = simulate(air, **path_params(gear,'Lulea',segments=n),record=True)
    income = ledger(gear, air, segments=n)
    dv = np.diff(np.r_[0.,trace[:,3]])
    # Constant pressure during motion. The pump ledger pays for the reset
    # up front, even on a partial movement at the end of the record.
    _,fr,tx,_,drag,_,event = DRIVE[0]
    full_ml = stop(gear[1],gear[3])*DV*1e6
    budget = ((r['work_J']-fr*r['volume_m3']*1e6)*tx
              - (drag/.65+event/full_ml)*r['volume_m3']*1e6)
    assert abs(income.sum()-budget)<1.e-5 and income.min()>=-1e-8
    assert np.allclose(trace[:,4],gear[1]*np.maximum(0.,dv),atol=1.e-7)
    rows=[]
    credit=0.
    for h in np.flatnonzero(dv):
        if dv[h]>0:
            credit+=income[h]
        elif credit>0:
            rows.append((int(h),float(credit)))
            credit=0.
    assert abs(sum(v for _,v in rows)+credit-income.sum())<1.e-5
    # No output from an unfinished push. It has not yet reversed.
    return rows,float(credit)


def store(rows, height=70., step=1., charge=.8, descent=.72, gen=.74,
          trip=2., hours=0, idle_uW=0., history=None):
    """Release at the first reversal with the weight at the top.

    A zero step is a continuous clutch. A zero height means release after
    each eligible push without a capacity limit. The store starts empty.
    """
    if not (all(isfinite(q) and q>=0 for q in (height,step,trip,hours,idle_uW))
            and all(0<q<=1 for q in (charge,descent,gen))):
        raise ValueError('Invalid ratchet or loss')
    if height and step and not isclose(height/step,round(height/step),abs_tol=1e-9):
        raise ValueError('Height must span a whole number of teeth')
    top=height*J_MM if height else float('inf')
    tooth=step*J_MM
    shaft=held=rounded=spill=dropped=0.
    releases=[]
    count=0
    last=-1
    for h,work in rows:
        if not isfinite(work) or work<0 or h<=last: raise ValueError('Invalid stroke')
        last=h
        shaft+=work
        usable=work*charge
        captured=tooth*floor(usable/tooth+1.e-12) if step else usable
        rounded+=usable-captured
        count+=int(captured>0)
        held+=captured
        spill+=max(0.,held-top)
        held=min(held,top)
        before=held
        out=0.
        if held>0 and (not height or held>=top-1.e-8):
            out=held*descent*gen
            dropped+=held
            releases.append(h)
            held=0.
        if history is not None:
            history.append(dict(hour=h,shaft_J=work,advance_mm=captured/J_MM,
                                top_before_drop_mm=before/J_MM,remaining_mm=held/J_MM,
                                generated_J=out,release=int(out>0),
                                electric_after_trip_J=out-trip if out else 0.))
    gen_j=dropped*descent*gen
    standby=idle_uW*1e-6*hours*3600
    controls=standby+trip*len(releases)
    net=gen_j-controls
    losses=shaft*(1-charge)+rounded+spill+dropped*(1-descent*gen)
    error=shaft-net-controls-losses-held
    assert abs(error)<1.e-5 and rounded>=-1.e-7 and net<=shaft+1.e-6
    gaps=np.diff([0,*releases,hours]) if hours else []
    if hours and last>=hours: raise ValueError('Stroke outside replay')
    return dict(height_mm=height,step_mm=step,charge_eff=charge,descent_eff=descent,
                gen_eff=gen,trip_J=trip,idle_uW=idle_uW,pushes=len(rows),advanced=count,
                releases=len(releases),first_hour=releases[0] if releases else None,
                longest_quiet_h=int(max(gaps)) if hours else None,shaft_J=shaft,
                missed_teeth_J=rounded,overflow_J=spill,held_J=held,dropped_J=dropped,
                electric_Wh=gen_j/3600,aux_Wh=controls/3600,net_Wh=net/3600,
                mean_mW=net/(3.6*hours) if hours else None,balance_J=error)


def main():
    with Path('data/temperature.csv').open(encoding='utf8') as f:
        times=[r['UTC'] for r in csv.DictReader(f)]
    air=read_air()
    checks=[]
    events=[]
    # Synthetic pushes start fully reset at coexistence each time.
    single,_=pushes(BASE,np.r_[np.full(24,-10.),np.full(24,8.)])
    assert len(single)==1
    cases=[('Cold example','film',[(i,single[0][1]) for i in range(12)],0.,0)]
    for city in ('Lulea','Stockholm'):
        for name,g in CASES.items():
            strokes,pending=pushes(g,air[city])
            cases.append((city,name,strokes,pending,len(air[city])))
    for site,name,strokes,pending,hours in cases:
        for height in (0.,10.,30.,70.,140.):
            for step in (0.,.1,1.,5.,10.):
                for label,loss in [('passive',{}),('controller',dict(idle_uW=120.)),
                                   ('low_eff',dict(charge=.6,descent=.6,gen=.5)),
                                   ('perfect',dict(charge=1.,descent=1.,gen=1.,trip=0.))]:
                    if not hours and label=='controller': continue
                    detail=[] if label=='passive' and height==70. and step in (.1,1.,10.) else None
                    r=store(strokes,height,step,hours=hours,history=detail,**loss)
                    checks.append(dict(site=site,load=name,loss=label,unfinished_shaft_J=pending,
                                       hours=hours,**r))
                    for row in detail or ():
                        events.append(dict(site=site,load=name,step_mm=step,
                                           UTC=times[row['hour']] if hours else '',**row))
                    if label=='passive' and height==70 and step==1:
                        print(site,name,'pushes',r['pushes'],'advanced',r['advanced'],
                              'drops',r['releases'],'Wh',round(r['net_Wh'],4),'first',
                              next((e['hour'] for e in detail if e['release']),None))
    write('ratchet.csv',checks)
    write('ratchet_events.csv',events)
    viewer={}
    for e in events:
        key=f"{e['site']}/{e['load']}/{e['step_mm']:g}"
        viewer.setdefault(key,[]).append([e['UTC'].replace('T',' ') + ':00 UTC' if e['UTC'] else '',
                                         round(e['top_before_drop_mm'],3),round(e['remaining_mm'],3),
                                         round(e['electric_after_trip_J'],6)])
    template=Path('tools/ratchet.html').read_text(encoding='utf8')
    assert template.count('/*DATA*/{}')==1
    Path('ratchet.html').write_text(template.replace('/*DATA*/{}',json.dumps(viewer,separators=(',',':'))),
                                    encoding='utf8',newline='\n')


if __name__=='__main__':
    main()
