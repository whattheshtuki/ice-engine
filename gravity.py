"""One freeze, one lift, one generating descent. No credit for a second output on ascent."""
from functools import lru_cache
import numpy as np
from engine import V0, DV, DRIVE, stop, state, table, advance, simulate
from gearing import G
from study import BASE, path_params, write

P=20.0  # MPa gauge, same constant boundary load as the film
MASS=10000.0
COLD=-10.
CAP=stop(P,.9)
STROKE=CAP*DV
UP=P*1e6*STROKE

@lru_cache(None)
def freeze(n):
    params=path_params(BASE,'Lulea',segments=n)
    result,_=simulate(np.full(48,COLD),**params)
    assert abs(result['work_J']-UP)<1e-5 and abs(result['first_law_J'])<.001
    return result['cold_hours'],result['Qout_J']

def thaw(p_back,air=8.,n=128):
    """First hold volume until p_back, descend at p_back, then melt any residual at fixed volume."""
    if not 0<=p_back<=P or air<=.02 or n<2:raise ValueError('Return pressure or thaw conditions')
    props=table(P)
    y=p_back/P
    t,f,d,_=state(props,1.,CAP)
    source=air+273.15
    params=path_params(BASE,'Lulea')
    length=params['length']*.001
    absorbed=returned=0.
    times=[]
    for y0,y1,x0,x1 in [(1.,y,CAP,CAP),(y,y,CAP,0.),(y,0.,0.,0.)]:
        seconds=0.
        if y0!=y1 or x0!=x1:
            for k in range(1,n+1):
                yn=y0+(y1-y0)*k/n
                xn=x0+(x1-x0)*k/n
                tn,fn,dn,_=state(props,yn,xn)
                # Net heat needed equals the energy deficit removed less work
                # delivered back to the water. MPa × m³ × 10^6 = joules.
                push=p_back*1e6*DV*(x0-x1)/n
                heat=d-dn-push
                ua=V0/length*params['contact']/(1/params['film']+.001+length*(1-(f+fn)/2)/.56)
                frac,dt=advance(heat,1e12,ua,source-t,source-tn)
                assert heat>0 and frac==1.
                seconds+=dt
                absorbed+=heat
                returned+=push
                t,f,d=tn,fn,dn
        times.append(seconds/3600)
    assert abs(f)<1.e-8
    return absorbed,returned,times

def cycle(p_back=0.,air=8.,rise=1.,transfer=1.,generator=1.,drag=0.,idle=0.,event=0.,n=128):
    """One returned stroke, no extra dwell. Loss of lift is represented by less height for the same mass."""
    if not all(0<=a<=1 for a in (rise,transfer,generator)) or min(drag,idle,event)<0:
        raise ValueError('Invalid efficiency or loss')
    if p_back+drag>P*rise:raise ValueError('Insufficient stored work for this back pressure')
    cold_h,cold_Q=freeze(n)
    hot_Q,back,(wait,fall,finish)=thaw(p_back,air,n)
    h=cold_h+wait+fall+finish
    stored=UP*rise
    friction=drag*1e6*STROKE
    to_drive=max(0.,stored-back-friction)
    delivered=to_drive*transfer*generator
    aux=event+idle*h*3600
    net=delivered-aux
    # Losses on the lift, return and conversion all come from the same store.
    loss=(UP-stored)+friction+to_drive*(1-transfer*generator)
    balance=hot_Q-cold_Q-(UP-back)
    entropy=cold_Q/(COLD+273.15)-hot_Q/(air+273.15)
    assert abs(balance)<.001 and entropy>=0 and abs(net+aux+loss+back-UP)<1.e-6
    return dict(thaw_air_C=air,return_MPa=p_back,freeze_h=cold_h,held_h=wait,fall_h=fall,
                final_melt_h=finish,cycle_h=h,lift_eff=rise,transfer_eff=transfer,gen_eff=generator,
                mass_kg=MASS,height_mm=stored*1000/(MASS*G),ice_out_J=UP,stored_J=stored,
                returned_to_water_J=back,return_drag_J=friction,available_J=to_drive,
                generated_Wh=delivered/3600,aux_Wh=aux/3600,net_Wh=net/3600,
                mean_fall_mW=delivered/(3.6*fall),mean_cycle_net_mW=net/(3.6*h),
                water_Qin_J=hot_Q,water_Qout_J=cold_Q,first_law_J=balance,entropy_JK=entropy)

def scenarios():
    _,_,tx,gen,drag,idle,event=DRIVE[1]
    for air in (2.,8.,15.):
        for p in (0.,1.,5.,10.,15.,20.):
            yield dict(case='ideal',**cycle(p,air))
        for p in (0.,1.,5.,10.):
            for eta in (.1,gen):
                yield dict(case='illustrative',**cycle(p,air,.75,tx,eta,drag,idle,event))

if __name__=='__main__':
    cases=list(scenarios())
    write('gravity.csv',cases)
    for r in cases:
        if r['thaw_air_C']==8.:
            print(r['case'],*[round(r[k],5) for k in ['return_MPa','gen_eff','held_h','fall_h',
                  'final_melt_h','height_mm','net_Wh','mean_fall_mW','mean_cycle_net_mW']])
