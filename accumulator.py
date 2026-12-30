"""Independent 1 kg cells feeding a common store. See docs/accumulator.md.
Run from the study root with python accumulator.py. No hardware dimensions.
"""
from math import log1p, isfinite
import numpy as np
from numba import njit
from scipy.signal import lfilter

from engine import DV, DRIVE, P0, simulate, stop
from ratchet import J_MM, G
from study import BASE, read_air, path_params, write
from thaw_job import calls

CAP = 70*J_MM                      # same stored work as one film drop
ATM = P0*1e-6
ML = 1.e6*DV*stop(BASE[1],BASE[3])
N = 24
# All energy in J, pressure in gauge MPa, oil in mL. MPa mL = J.
def net_pressure(kind):
    _, friction, tx, _, drag, _, event = DRIVE[kind]
    # For hydraulic paths downstream losses are explicitly itemised instead.
    return (BASE[1]-friction)*(tx if kind==0 else 1.)-drag/.65-event/ML

GEAR = net_pressure(0)*.8
OIL = net_pressure(1)

def exposure(air, tau):
    """Causal first-order proxy for local shelter, initialised to the first reading."""
    if not tau:
        return air
    a = np.exp(-1./tau)
    return lfilter([1-a], [1,-a], air, zi=[a*air[0]])[0]


def cells(air, layout='mixed', segments=128):
    """One signed hourly volume history per cell. Negative travel is isolated."""
    if layout not in ('identical','wind','mixed'):
        raise ValueError('Unknown layout')
    rows = []
    for tau in ((0,1,3,6) if layout=='mixed' else (0,)):
        local = exposure(air,tau)
        for wind in ([1.] if layout=='identical' else np.linspace(.6,1.4,6)):
            r, tr = simulate(local, **path_params(BASE,'Lulea',film_mult=wind,
                             segments=segments), record=True)
            dv = np.diff(np.r_[0.,tr[:,3]])
            assert np.allclose(np.maximum(0.,dv)*BASE[1],tr[:,4],atol=1.e-7)
            assert abs(r['first_law_J'])<.02 and r['Sgen_JK']>=-.005
            rows.append(dv)
    return np.tile(np.asarray(rows), (N//len(rows),1))


def bank(dv):
    if dv.ndim!=2 or not np.isfinite(dv).all():
        raise ValueError('Expected cell by time array')
    up = (dv>1.e-9).sum(axis=0)
    down = (dv< -1.e-9).sum(axis=0)
    vol = np.maximum(0,dv).sum(axis=0)
    return dict(cells=len(dv),hours=dv.shape[1],charging_h=int((up>0).sum()),
                concurrent_return_h=int(((up>0)&(down>0)).sum()),
                peak_cells=int(up.max()),peak_ml_h=vol.max(),
                boundary_J=vol.sum()*BASE[1])


@njit(cache=True)
def catches(dv, pitch):
    """Independent input pawls. Keep part teeth across pauses but not returns."""
    tooth = J_MM*pitch
    earned = np.zeros(dv.shape[1])
    for i in range(len(dv)):
        carry = 0.
        for h, v in enumerate(dv[i]):
            if v<0:
                carry=0.
            elif v>0:
                carry+=GEAR*v
                got=tooth*np.floor(carry/tooth+1.e-12) if pitch else carry
                earned[h]+=got
                carry-=got
    return earned


@njit(cache=True)
def potential(v,gas,low):
    # Isothermal integral of [P_abs(v) - atmosphere] dV.
    return -(low+ATM)*gas*log1p(-v/gas)-ATM*v


def gas_window(low,high,cap):
    if not (0<low<high<=OIL and isfinite(cap) and cap>0):
        raise ValueError('Invalid energy or pressure window')
    ratio = (high-low)/(high+ATM)
    gas = cap/potential(ratio,1.,low)
    return gas, gas*ratio


@njit(cache=True)
def dispatch(flow, gas, low, limit, cap, leak, eta, trip, ask, threshold, log):
    """Oil path uses mL, pawls use J. Dispatch on a full store or on demand."""
    held = last = lost = spill = used = delivered = 0.
    bursts = met = 0
    first = -1
    gap = 0
    for h, inflow in enumerate(flow):
        if leak and held>0:
            end=max(0.,held-leak)
            lost+=potential(held,gas,low)-potential(end,gas,low)
            held=end
        held+=inflow
        if threshold:
            n=int(np.floor(held/limit+1.e-11))
            held=max(0.,held-n*limit)
            charge=n*cap
            usable=n*(cap*eta-trip)
        else:
            # A thaw call at the end of this hour. Reject excess inlet volume
            # at its upstream cost before the call, never count it a second time.
            spill+=max(0.,held-limit)
            held=min(limit,held)
            have=potential(held,gas,low) if gas else held
            n=0
            charge=usable=0.
            if ask[h]>0 and have*eta>trip:
                n=1
                usable=min(ask[h],have*eta-trip)
                met+=int(usable+1.e-6>=ask[h])
                charge=(usable+trip)/eta
                remain=max(0.,have-charge)
                if gas and remain>1.e-10:
                    lo,hi=0.,held
                    for _ in range(50):
                        mid=(lo+hi)/2
                        if potential(mid,gas,low)<remain:lo=mid
                        else:hi=mid
                    held=(lo+hi)/2
                else:held=remain if not gas else 0.
        if n:
            if first<0: first=h
            bursts+=n
            gap=max(gap,h-last)
            last=h
            used+=charge
            delivered+=usable
        if len(log):
            log[h,0]=potential(held,gas,low) if gas else held
            log[h,1]=usable
    final=potential(held,gas,low) if gas else held
    return bursts,first,int(max(gap,len(flow)-last)),lost,spill,used,delivered,final,met



def replay(dv, kind, *, pitch=1., low=12., high=19., capture=.90, leak=0.,
           eta=.72, trip=2., cap=CAP, ask=None, log=None):
    """Useful output is mechanical work at the load shaft, after trip costs."""
    if not (kind in ('ratchet','oil') and 0<capture<=1 and 0<eta<=1
            and 0<=trip<cap*eta and np.isfinite([cap,pitch,leak]).all()
            and min(pitch,leak)>=0):
        raise ValueError('Invalid comparison')
    stats=bank(dv)
    hours=stats['hours']
    if ask is not None and (ask.shape!=(hours,) or not np.isfinite(ask).all() or min(ask)<0):
        raise ValueError('Invalid demand')
    auto=ask is None
    if auto: ask=np.zeros(1)
    if log is None: log=np.empty((0,2))
    if log.shape not in ((0,2),(hours,2)): raise ValueError('Invalid log')
    gross=stats['boundary_J']
    ml=gross/BASE[1]
    if kind=='oil':
        gas,limit=gas_window(low,high,cap)
        flow=capture*np.maximum(0.,dv).sum(axis=0)
        unit=OIL
        drive=gross-ml*unit
        bypass=(1-capture)*ml*unit
        missed=0.
    else:
        if leak: raise ValueError('Oil leakage only')
        gas,low,high,capture=0.,0.,0.,0.
        limit=cap
        flow=catches(dv,pitch)
        unit=1.
        drive=gross-ml*GEAR
        bypass=0.
        missed=ml*GEAR-flow.sum()
    n,first,gap,lost,spill,draw,out,final,met=dispatch(
        flow,gas,low,limit,cap,leak,eta,trip,ask,auto,log)
    # Valve throttling is the difference between admitted upstream pressure
    # work and the exact integral banked in the gas, even for partial fills.
    admitted=unit*(flow.sum()-spill)
    throttle=admitted-draw-lost-final if gas else 0.
    balance=gross-(drive+bypass+missed+throttle+spill*unit+lost+final+
                    draw*(1-eta)+n*trip+out)
    assert min(missed,throttle,final,out)>-1.e-5 and abs(balance)<1.e-4
    assert abs(out+n*trip-draw*eta)<1.e-5
    if gas:
        assert low*(flow.sum()-spill)-1.e-4<=draw+lost+final<=high*(flow.sum()-spill)+1.e-4
        if auto and leak==0:
            assert -1.e-6<=flow.sum()-n*limit<limit+1.e-6
            assert abs(potential(max(0.,flow.sum()-n*limit),gas,low)-final)<1.e-4
    return dict(**stats,kind=kind,pitch_mm=pitch if not gas else '',low_MPa=low,high_MPa=high,
                oil_fraction=capture,leak_ml_h=leak,shaft_eff=eta,trip_J=trip,capacity_J=cap,
                drive_reset_J=drive,missed_J=missed,bypass_J=bypass,throttle_J=throttle,
                spilled_J=spill*unit,leaked_J=lost,held_J=final,drawn_J=draw,
                dispatches=n,first_h=first,gap_h=gap,shaft_J=out,shaft_Wh=out/3600,
                mean_mW=out/(3.6*hours),litres_at_1m_40pct=out*.4/G,
                calls=0 if auto else int((ask>0).sum()),met=met,balance_J=balance)


def main():
    air=read_air()
    cases=[('ratchet',dict(pitch=p)) for p in (1.,.1,0.)]+[('oil',{})]
    results=[]
    duties=[]
    events=[]
    for city in ('Lulea','Stockholm'):
        for layout in ('identical','wind','mixed'):
            dv=cells(air[city],layout)
            for size in (1,24,96) if layout=='identical' else (24,96):
                sample=np.tile(dv,(4,1)) if size==96 else dv[:size]
                for kind,options in cases:
                    log=np.empty((len(sample[0]),2))
                    r=replay(sample,kind,log=log,**options)
                    results.append(dict(site=city,layout=layout,trial='scale',**r))
                    if layout=='mixed' and size==24:
                        if city=='Lulea' and kind=='oil':
                            # An explicitly illustrative short window, centred on
                            # the largest overlap of feed and return travel.
                            score=np.minimum((dv>1.e-9).sum(axis=0),(dv< -1.e-9).sum(axis=0))
                            h0=int(score.argmax())
                            sample_rows=[]
                            for j in range(h0-12,h0+13):
                                row=dict(hour=j,held_J=log[j,0],shaft_J=log[j,1])
                                row.update({f'cell_{c+1}_ml':v for c,v in enumerate(dv[:,j])})
                                sample_rows.append(row)
                            write('accumulator_window.csv',sample_rows)
                        print(city,kind,r['pitch_mm'],r['dispatches'],round(r['shaft_Wh'],2),
                              round(r['mean_mW'],2),r['gap_h'],r['concurrent_return_h'],flush=True)
                        for h in np.flatnonzero(log[:,1]):
                            events.append(dict(site=city,kind=kind,pitch_mm=r['pitch_mm'],
                                               hour=h,remaining_J=log[h,0],shaft_J=log[h,1]))
        for low in (6.,12.,16.):
            for capture in (.65,.8,.9,1.):
                for leak in (0.,.01,.1,.5,1.,2.,5.):
                    results.append(dict(site=city,layout='mixed',trial='loss',
                        **replay(dv,'oil',low=low,capture=capture,leak=leak)))
        for factor in (.25,1,4,24):
            for kind,options in cases+[('oil',dict(leak=.1))]:
                results.append(dict(site=city,layout='mixed',trial='capacity',
                    **replay(dv,kind,cap=factor*CAP,**options)))
        # Two-year demand trial starts empty. No tuning on the replay.
        end=air[city][3*8760:]
        short=cells(end)
        for litres in (10,100,200,500):
            ask=np.zeros(len(end))
            ask[calls(end)]=litres*G/.4
            for kind,options in cases+[('oil',dict(leak=.1)),('oil',dict(leak=1.))]:
                r=replay(short,kind,ask=ask,**options)
                duties.append(dict(site=city,litres_per_thaw=litres,**r))
                if city=='Lulea' and litres in (100,200):
                    print('job',litres,kind,r['pitch_mm'],r['leak_ml_h'],r['met'],
                          round(r['litres_at_1m_40pct'],1),flush=True)
    write('accumulator.csv',results)
    write('accumulator_duty.csv',duties)
    write('accumulator_events.csv',events)


if __name__=='__main__':
    main()
