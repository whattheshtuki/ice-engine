"""Audit the film's drop count from piston position, independently of ratchet.pushes.
The thermal physics and loss assumptions are shared. This is not field validation.
"""
import csv
import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from engine import DRIVE, DV, simulate, stop
from ratchet import J_MM, store
from study import BASE, path_params, read_air, write


def weather(archive=None):
    with Path('data/temperature.csv').open(encoding='utf8') as f:
        saved = list(csv.DictReader(f))
    utc = [(datetime(2021,1,1)+timedelta(hours=i)).isoformat(timespec='hours')
           for i in range(43824)]
    assert utc == [r['UTC'] for r in saved]
    north = np.array([float(r['Lulea_C'] or 'nan') for r in saved])
    if archive:
        raw = Path(archive)
        source = json.loads(Path('data/provenance.json').read_text(encoding='utf8'))
        assert hashlib.sha256(raw.read_bytes()).hexdigest() == source['SMHI']['162860']['source_SHA256']
        with raw.open(encoding='utf8') as f:
            observations = {r[0]+'T'+r[1][:2]:float(r[2]) for r in csv.reader(f,delimiter=';')
                            if len(r)>=4 and '2021-'<=r[0]<'2026-' and r[3]=='G'}
        np.testing.assert_equal(north,[observations.get(t,np.nan) for t in utc])
    good, = np.where(np.isfinite(north))
    idx = np.arange(len(north))
    prev = good[np.clip(np.searchsorted(good,idx,side='right')-1,0,len(good)-1)]
    nxt = good[np.clip(np.searchsorted(good,idx),0,len(good)-1)]
    linear = np.interp(idx,good,north[good])
    data = read_air()
    np.testing.assert_equal(linear,data['Lulea'])
    return {'linear':linear,'previous':north[prev],'next':north[nxt]},data['Solar']-linear


def replay(air, gain, name, gear=BASE, mode='air', sun=0., n=128, step=1., height=70., gaps='linear'):
    """Rebuild pushes from turning points, check cumulative work and the height budget."""
    params = path_params(gear,'Lulea',segments=n)
    source = air+gain*sun if mode=='fixed' else air
    r,tr = simulate(source,**params,record=True,control=3 if mode=='cover' else 0,sun=gain*sun)
    assert abs(r['first_law_J'])<.02 and r['Sgen_JK']>=-.005
    # Coordinates in mL. Find successive extrema, skipping flat hours.
    x = np.r_[0.,tr[:,3]]
    moved, = np.nonzero(np.diff(x))
    forward = x[moved+1]>x[moved]
    changes = np.r_[True,forward[1:]!=forward[:-1]]
    turns = moved[changes]
    assert forward[0]
    low = turns[::2]
    high = turns[1::2]
    delta = x[high]-x[low[:len(high)]]
    pending = x[-1]-x[low[-1]] if len(low)>len(high) else 0.
    _,pressure,mm,target,fins = gear
    np.testing.assert_allclose((delta.sum()+pending)*pressure,r['work_J'],atol=1e-5)
    cap = stop(pressure,target)*DV*1e6
    _,drag,transmission,_,reset,_,event = DRIVE[0]
    shaft_per_ml = (pressure-drag)*transmission-reset/.65-event/cap
    shaft = delta*shaft_per_ml
    out = store(list(zip(high,shaft)),height=height,step=step,hours=len(air))
    # Check the store a second way using integer tooth counts.
    clicks = np.floor(shaft*.8/(step*J_MM)+1e-12).astype(int)
    balance = overflow = 0
    drops = []
    for when,advance in zip(high,clicks):
        balance += int(advance)
        if balance and balance>=round(height/step):
            if height:
                overflow += balance-round(height/step)
            drops.append(int(when))
            balance = 0
    assert len(drops)==out['releases'] and np.count_nonzero(clicks)==out['advanced']
    assert np.isclose(balance*step*J_MM,out['held_J'])
    assert np.isclose(overflow*step*J_MM,out['overflow_J'])
    control = 5e-6*len(air)+.2*r['switches']/3600 if mode=='cover' else 0.
    return dict(case=name,MPa=pressure,thermal_path_mm=mm,enhanced=fins,exposure=mode,
                solar_fraction=sun,segments=n,gap_fill=gaps,step_mm=step,release_mm=height,
                pushes=len(delta),full_strokes=int(np.sum(delta>=cap-1e-6)),
                unfinished_mL=pending,advanced=out['advanced'],caught_mm=clicks.sum()*step,
                spill_mm=overflow*step,held_mm=balance*step,drops=len(drops),
                released_Wh=out['net_Wh'],cover_switches=int(r['switches']),
                external_controls_Wh=control,balance_Wh=out['net_Wh']-control,
                release_hours=' '.join(str(i) for i in drops))


def scenarios():
    for label,g in [('film',BASE),('fins',(0,20,9,.9,1)),('thin',(0,20,4,.9,0)),
                    ('thin_fins',(0,20,4,.9,1)),('higher_load',(0,36,4,.9,1))]:
        yield label,dict(gear=g)
        if label in ('film','thin_fins'):
            for mode in ('cover','fixed'):
                for sun in (.25,.5,1.):
                    yield f'{label}_{mode}_{int(sun*100)}',dict(gear=g,mode=mode,sun=sun)
    for height in (0.,10.,30.):
        yield f'threshold_{int(height)}',dict(height=height)
    yield 'fine_catch',dict(step=.1)
    for fill in ('previous','next'):
        yield fill,dict(gaps=fill)


if __name__=='__main__':
    raw = Path('cache/162860.csv')
    air,gain = weather(raw if raw.exists() else None)
    a = air['linear']
    day = a.reshape(-1,24)
    print('Source digest and observations verified' if raw.exists() else 'Bundled temperatures')
    print('UTC days with both signs',np.sum((day.min(1)<0)&(day.max(1)>0)))
    rows = []
    for name,kw in scenarios():
        temps = air[kw.get('gaps','linear')]
        row = replay(temps,gain,name,**kw)
        if name in ('film','film_cover_100','thin_fins','thin_fins_cover_100'):
            for n in (64,256):
                fine = replay(temps,gain,name,n=n,**kw)
                assert fine['drops']==row['drops'],(name,n,fine['drops'])
        rows.append(row)
        print(name,row['pushes'],row['advanced'],row['drops'],round(row['balance_Wh'],3))
    write('ratchet_audit.csv',rows)
