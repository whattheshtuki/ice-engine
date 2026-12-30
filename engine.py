"""One kg of pure water. All exchanges SI. See docs/model.md for boundaries."""
from functools import lru_cache
from math import exp, expm1, log, log1p
import numpy as np
from scipy.optimize import brentq
from iapws._iapws import _Melting_Pressure, _Supercooled, _Ice
from numba import njit

P0=101325.
CP=4218.
KINDS=('gear','hydraulic','spring','modular')
# preload/peak, pressure-equivalent dry loss (MPa), transmission / storage,
# generator & electronics, passive reset drag (MPa), idle W, per-stroke J
DRIVE=np.array([[1.,.32,.78,.44,.12,.00012,1.2],
                [.4,.22,.72,.74,.10,.00022,2.0],
                [.2,.24,.80,.67,.14,.00009,1.0],
                [1.,.40,.71,.60,.13,.00019,2.4]])

@lru_cache(None)
def coexist(gauge):
    """gauge in Pa. Return T, phase volumes, enthalpies, entropies in SI."""
    p=(P0+gauge)*1e-6
    if not P0*1e-6 <= p <= 200:
        raise ValueError("Outside project ice Ih range")
    t=brentq(lambda t:_Melting_Pressure(t)-p,251.165,273.16,xtol=1e-12)
    # Bias by sub-nanokelvin to avoid floating-point metastability warnings.
    ice=_Ice(t-1e-10,p)
    water=_Supercooled(t,p)
    si=ice['s']*1000
    sl=water['s']*1000
    hi=ice['h']*1000
    # Equality of Gibbs energies on the boundary. Do not use _Supercooled h/u.
    return t,1/water['rho'],ice['v'],hi+t*(sl-si),hi,sl,si

T0,V0,VI,H0,HI,S0,SI=coexist(0.)
DV=VI-V0

@lru_cache(None)
def table(peak_mpa, resolution=64):
    """For each p tabulate linear-in-volume phase fraction, energy deficit, entropy."""
    out=[]
    for p in np.linspace(0.,peak_mpa*1e6,resolution+1):
        t,vl,vi,hl,hi,sl,si=coexist(float(p))
        a=(V0-vl)/(vi-vl)
        b=DV/(vi-vl)
        # x=(v-v0)/DV. D=H0-(u+p0*v) = H0-h+p_g*v.
        out.append([t,a,b,H0-hl+a*(hl-hi)+p*V0,b*(hl-hi)+p*DV,sl-S0+a*(si-sl),b*(si-sl)])
    return np.array(out)

def stop(peak, target=.9):
    a,b=table(peak)[-1,1:3]
    if target<=a or target>1:
        raise ValueError("Target ice fraction unreachable at specified pressure")
    return (target-a)/b

@njit(cache=True)
def state(tab,y,x):
    # y=pressure as a fraction of peak.
    u=min(max(y,0.),1.)*(len(tab)-1)
    j=min(int(u),len(tab)-2)
    r=u-j
    t=(1-r)*tab[j,0]+r*tab[j+1,0]
    f=(1-r)*(tab[j,1]+x*tab[j,2])+r*(tab[j+1,1]+x*tab[j+1,2])
    d=(1-r)*(tab[j,3]+x*tab[j,4])+r*(tab[j+1,3]+x*tab[j+1,4])
    s=(1-r)*(tab[j,5]+x*tab[j,6])+r*(tab[j+1,5]+x*tab[j+1,6])
    return t,f,d,s

@njit(cache=True)
def load(kind,r):
    a=DRIVE[kind,0]
    if kind==1: return a/(1-(1-a)*r)
    return a+(1-a)*r

@njit(cache=True)
def area(kind,r):
    """Analytic integral of the load law with respect to normalized stroke."""
    a=DRIVE[kind,0]
    if kind==1: return -a*log1p(-(1-a)*r)/(1-a)
    return a*r+.5*(1-a)*r*r

@njit(cache=True)
def advance(q,dt,ua,delta0,delta1):
    """Heat fraction and seconds used, exact for a linear T(Q) segment at fixed UA."""
    if q<=0 or delta0<=0: return 0.,dt
    slope=(delta1-delta0)/q
    if abs(slope)<1e-13:
        duration=q/(ua*delta0)
        return min(dt/duration,1.),min(dt,duration)
    if delta1>0:
        duration=log(delta1/delta0)/(ua*slope)
        if duration<=dt: return 1.,duration
    return min(1.,delta0*expm1(slope*ua*dt)/(slope*q)),dt

# Output columns are totals over the record except for maxima and ending state.
COLS=('work_J','volume_m3','returned_m3','Qout_J','Qin_J','peak_W','cycles',
      'first_law_J','Sgen_JK','end_deficit_J','end_x','iso_hours','cold_hours',
      'max_ice','cold_source_J','warm_source_J','end_dS_JK','max_p_MPa','pressure_rises',
      'switches','covered_h')

@njit(cache=True)
def run(air, tab, peak, kind, cap, length_mm, film, contact, gate, segments, record, trace,
        control,leak,boost,sun,alternate=None):
    """Hourly boundary conditions. Subdivide events in thermodynamic state space.
    trace is optional [hour, T_C, ice, MPa, mL, gross J, Qout J, Qin J].
    """
    L=length_mm*.001
    A=V0/L
    maxwork=peak*1e6*DV*cap
    x=0.
    y=0.
    sensible=0.
    t,f,d,s=state(tab,y,x)
    work=outgoing=incoming=envS=forward=back=peakW=0.
    cycles=isolated=coldhours=highice=highp=coldQ=warmQ=rises=0.
    switches=covered=0.
    last=0
    thaw=False
    changes=0
    equiv=0.
    high=False
    base=(tab,peak,cap)
    for i in range(len(air)):
        source=air[i]+273.15
        # Two ratios for the constant-load experiment only. A fully reset,
        # depressurised cell can shift without changing its thermodynamic state.
        if alternate is not None and x==0. and y==0. and T0-source>=gate:
            want=air[i]<=alternate[3]
            if want!=high:
                changes+=1
                high=want
                if want:tab,peak,cap=alternate[:3]
                else:tab,peak,cap=base
                maxwork=peak*1e6*DV*cap
        # Hourly causal controller. Shrouds do not manufacture a temperature lift.
        if x>=cap-1.e-10: thaw=True
        if x<=1.e-10 and y==0.: thaw=False
        pos=0
        if control:
            if control==3 and x>0. and sun[i]>0. and source+sun[i]>T0+1.:
                source+=sun[i]
                pos=2
            elif x==0. and y==0. and source>=T0:
                pos=1
            elif control==2 and ((thaw and source<T0) or (not thaw and source>t)):
                pos=1
            if pos!=last: switches+=1
            last=pos
            if pos==1: covered+=1
        coupling=contact*(leak if pos==1 else boost)
        before=work
        out0=outgoing
        in0=incoming
        left=3600.
        # Account for liquid sensible heating/cooling when entirely reset.
        if sensible>0 or (x==0 and y==0 and source>=T0):
            ua=A*coupling/(1/film+.001+L/(3*.56))
            start=sensible
            dest=source-T0
            if dest<0 and start>0:
                elapsed=min(left,CP/ua*log((start-dest)/(-dest)))
            else:
                elapsed=left
            sensible=dest+(start-dest)*exp(-elapsed*ua/CP)
            left-=elapsed
            if left>0 or sensible<1e-10: sensible=0.
            q=(start-sensible)*CP
            outgoing+=max(q,0.)
            incoming+=max(-q,0.)
            envS+=q/source
        if x==0 and y==0 and T0-source<gate:
            left=0.
        for _ in range(4*segments+16):
            if left<1.e-6 or abs(source-t)<1.e-8: break
            freezing=source<t
            if freezing and x>=cap-1.e-12 and y>=1-1.e-12:
                isolated+=left/3600.
                break
            if not freezing and y==0 and x==0:
                ua=A*coupling/(1/film+.001+L/(3*.56))
                sensible=(source-T0)*(-expm1(-left*ua/CP))
                incoming+=CP*sensible
                envS-=CP*sensible/source
                break
            # Hysteretic clutch. No displacement inside the two load boundaries.
            moving=False
            xn=x
            yn=y
            if freezing:
                limit=load(kind,x/cap)
                if limit-y>1e-11:
                    yn=min(limit,y+1./segments)
                else:
                    moving=True
                    xn=min(cap,x+cap/segments)
                    yn=load(kind,xn/cap)
            elif y>0:
                yn=max(0.,y-1./segments)
                if yn<1e-11: yn=0.
            else:
                xn=max(0.,x-cap/segments)
                if xn<1e-11: xn=0.
            tn,fn,dn,sn=state(tab,yn,xn)
            dw=maxwork*(area(kind,xn/cap)-area(kind,x/cap)) if moving else 0.
            q=dn-d-dw
            if (freezing and q<-1e-6) or (not freezing and q>1e-6):
                raise ValueError("Nonmonotone heat path")
            # Quasi-steady conduction through growing layer, plus film and contact.
            mid=.5*(f+fn)
            layer=L*mid/2.2 if freezing else L*(1-mid)/.56
            ua=A*coupling/(1./film+.001+layer)
            fraction,used=advance(abs(q),left,ua,abs(t-source),
                                  tn-source if freezing else source-tn)
            if abs(q)<1e-7:
                fraction=1.
                used=0.
            oldx=x
            oldd=d
            oldy=y
            x=xn if fraction==1 else x+(xn-x)*fraction
            y=yn if fraction==1 else y+(yn-y)*fraction
            if moving: y=load(kind,x/cap)
            rises+=max(0.,y-oldy)
            t,f,d,s=state(tab,y,x)
            highice=max(highice,f)
            highp=max(highp,y*peak)
            w=maxwork*(area(kind,x/cap)-area(kind,oldx/cap)) if moving else 0.
            actual=d-oldd-w
            outgoing+=max(0.,actual)
            incoming+=max(0.,-actual)
            envS+=actual/source
            work+=w
            forward+=max(0.,x-oldx)*DV
            back+=max(0.,oldx-x)*DV
            if alternate is not None:equiv+=max(0.,oldx-x)/cap
            if x==0 and oldx>0: cycles+=1
            if freezing: coldhours+=used/3600
            if used>1e-6: peakW=max(peakW,w/used)
            left-=used
        else:
            raise ValueError("Event loop failed to settle")
        if air[i]<0: coldQ+=outgoing-out0
        if air[i]>0: warmQ+=incoming-in0
        if record:
            trace[i,0]=t-273.15+sensible
            trace[i,1]=f
            trace[i,2]=y*peak
            trace[i,3]=x*DV*1e6
            trace[i,4]=work-before
            trace[i,5]=outgoing-out0
            trace[i,6]=incoming-in0
    deficit=d-CP*sensible
    ds=s+CP*log1p(sensible/T0)
    return np.array([work,forward,back,outgoing,incoming,peakW,cycles,
                     incoming-outgoing+deficit-work,envS+ds,deficit,x,isolated,
                     coldhours,highice,coldQ,warmQ,ds,highp,rises,switches,covered,
                     changes,equiv,peak])

def simulate(air,peak=20.,kind=0,target=.9,length=10.,film=10.,contact=.84,
             gate=1.,segments=16,record=False,control=0,leak=.1,boost=1.,sun=None,gear_pair=None):
    if not (0<peak<=100 and length>0 and film>0 and 0<contact<=1 and 0<=kind<4
            and segments>=2 and gate>=0): raise ValueError("Invalid model parameters")
    air=np.ascontiguousarray(air,dtype=float)
    if air.ndim!=1 or not np.isfinite(air).all() or np.any(air<=-273.15):
        raise ValueError("Invalid temperature record")
    trace=np.empty((len(air) if record else 0,7))
    if sun is None: sun=np.zeros(1 if control!=3 else len(air))
    if not (control in (0,1,2,3) and 0<leak<=1 and boost>0 and
            (control!=3 or len(sun)==len(air))): raise ValueError("Invalid controller")
    alt=None
    keys=COLS
    if gear_pair is not None:
        higher,threshold=map(float,gear_pair)
        if kind!=0 or not peak<=higher<=100 or not np.isfinite(threshold):
            raise ValueError("Expected a higher constant gear load and a temperature threshold")
        alt=(table(higher),higher,stop(higher,target),threshold)
        keys=COLS+('gear_changes','gear_equiv','final_load_MPa')
    totals=run(air,table(peak),float(peak),kind,stop(peak,target),length,film,
               contact,gate,segments,record,trace,control,leak,boost,sun,alt)
    return dict(zip(keys,totals.tolist())),trace
