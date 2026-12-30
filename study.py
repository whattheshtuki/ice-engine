"""Deterministic design screen. Run benchmark.py before this module."""
import csv
import itertools
import json
from pathlib import Path
import numpy as np
from scipy.linalg import solve_triangular
from scipy.spatial.distance import cdist
from engine import simulate, KINDS, DRIVE, area, stop, DV, V0, state, table, load

OUT=Path("results")
PEAKS=(2,5,8,12,16,20,24,28,32,36,40,50)
LENGTHS=(4,6,9,13,19,28)
TARGETS=(.30,.50,.70,.90)
GRID=list(itertools.product(range(4),PEAKS,LENGTHS,TARGETS,(0,1)))
BASE=(0,20,9,.90,0)
WEATHER=('Lulea','Stockholm','Solar')
SCENARIOS=WEATHER+('Diurnal','Waste')
HOURS=[8760,8760,8760,8784,8760]

def read_air():
    raw=np.genfromtxt('data/temperature.csv',delimiter=',',skip_header=1,usecols=(1,2))
    assert len(raw)==sum(HOURS)
    def fill(col):
        idx=np.where(np.isfinite(col))[0]
        return np.interp(np.arange(len(col)),idx,col[idx])
    north,south=map(fill,raw.T)
    # Toy clear-sky gain. Equal projected collector and nominal exchange area.
    i=np.arange(len(north))
    days=np.concatenate([np.arange(n)//24+1 for n in HOURS])
    decl=np.deg2rad(23.44)*np.sin(2*np.pi*(days-81)/365.25)
    lat=np.deg2rad(65.543)
    altitude=np.sin(lat)*np.sin(decl)+np.cos(lat)*np.cos(decl)*np.cos(2*np.pi*(i%24+1.47-12)/24)
    gain=450*.5*np.maximum(0.,altitude)  # W/m² useful
    h=np.arange(8760)
    return dict(Lulea=north,Stockholm=south,Solar=north+gain/14,
                Diurnal=6*np.sin(2*np.pi*(h-8)/24),Waste=np.where(h%12<6,-12.,15.))

def write(name,rows):
    with (OUT/name).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def path_params(g,sc,film_mult=1.,contact=.84,gate=1.,segments=16,**control):
    k,p,l,z,fins=g
    # Modular bank: 4 smaller geometrically similar cells of equal total mass.
    L=l/4**(1/3) if k==3 else l
    film=(100. if sc=='Waste' else 8.)*(1+.75*fins)*film_mult
    return dict(peak=float(p),kind=k,length=L,film=film,contact=contact,
                gate=gate,target=z,segments=segments,**control)

def evaluate(g,sc,air,years,*,idle_mult=1.,eta_mult=1.,drag_mult=1.,pump_mult=1.,**kw):
    k,p,l,z,fins=g
    params=path_params(g,sc,**kw)
    r,_=simulate(air,**params)
    if abs(r['first_law_J'])>.02 or r['Sgen_JK']<-.005:
        raise RuntimeError((g,sc,r))
    cap=stop(p,z)
    _,fr,tx,gen,reset,idle,event=DRIVE[k]
    # Withhold the unreturned portion of the load curve at the end of the record.
    withheld=p*1e6*cap*DV*area(k,r['end_x']/cap)
    gross=max(0.,r['work_J']-withheld)
    v=r['returned_m3']
    strokes=v/(cap*DV)
    delivered=max(0.,gross-fr*drag_mult*1e6*v)*tx*gen*eta_mult
    reset_j=reset*1e6*v*drag_mult/.65+event*strokes
    controls=idle*idle_mult*3600*len(air)
    # Waste case only: pressure drop times circulated volume, both streams.
    pump=(r['Qout_J']+r['Qin_J'])*10000/(4e6*4*.45)*pump_mult if sc=='Waste' else 0.
    net=delivered-reset_j-controls-pump
    scale=1/(3600*years)
    ar=V0/(.001*params['length'])
    # Hypothetical USD, not quotes. Penalties are explicit decision assumptions.
    cost=([90,175,115,210][k]+(180+145*fins)*ar+55*(p/20)**1.6+
          (110*ar if sc=='Solar' else 70 if sc=='Waste' else 0))
    damage=r['pressure_rises']/years*(p/20)**2
    return dict(scenario=sc,drive=KINDS[k],MPa=p,mm=l,target=z,fins=fins,
                annual_Wh=net*scale,mean_mW=net/3.6/len(air),gross_Wh=gross*scale,
                converted_Wh=delivered*scale,reset_Wh=reset_j*scale,
                idle_Wh=controls*scale,pump_Wh=pump*scale,equiv_strokes=strokes/years,
                full_resets=r['cycles']/years,isolated_h=r['iso_hours']/years,
                peak_mech_W=r['peak_W'],cost_index_USD=cost,wear_index=damage,
                air_area_m2=ar,heat_rejected_Wh=r['Qout_J']*scale,
                heat_absorbed_Wh=r['Qin_J']*scale,withheld_Wh=withheld*scale,
                residual_J=r['first_law_J'],entropy_JK=r['Sgen_JK'],
                max_MPa=r['max_p_MPa'],max_ice=r['max_ice'],
                break_even_idle_mW=(net+controls)/3.6/len(air),
                shutter_moves=r['switches']/years,covered_h=r['covered_h']/years)

def design(row):
    return (KINDS.index(row['drive']),row['MPa'],row['mm'],row['target'],row['fins'])

def frontier(rows):
    # Minimise cost and pressure cycling burden, maximise annual net electricity.
    best=[]
    for r in sorted(rows,key=lambda x:(-x['annual_Wh'],x['cost_index_USD'],x['wear_index'])):
        if r['annual_Wh']<=0: break
        if not any(b['cost_index_USD']<=r['cost_index_USD'] and b['wear_index']<=r['wear_index'] for b in best):
            best.append(r)
    return best

def screen(rows):
    # Disclosed illustrative limits, not a fatigue or code certification.
    ok=[r for r in rows if r['cost_index_USD']<=350 and r['wear_index']<=250 and r['MPa']<=40]
    return max(ok,key=lambda r:r['annual_Wh'])

def active_search(rows):
    """Replay only queried training rows. GP upper confidence bound vs budget-matched random."""
    X=np.array([list(np.eye(4)[k])+[p/50,l/28,z,f] for k,p,l,z,f in GRID])
    X/=np.array([1.4]*4+[.34,.38,.42,1.3])
    def kernel(A,B): return np.exp(-.5*cdist(A,B,'sqeuclidean'))
    # Learn annual output, restrict final search to feasible designs. Budget includes
    # rejected points. Cost is known, wear becomes known after each simulation.
    feasible=np.array([r['cost_index_USD']<=350 and r['MPa']<=40 and r['wear_index']<=250 for r in rows])
    y=np.array([r['annual_Wh'] for r in rows])
    known=np.array([r['cost_index_USD']<=350 and r['MPa']<=40 for r in rows])
    out=[]
    for seed in range(8):
        rng=np.random.default_rng(3120+seed)
        order=rng.permutation(np.flatnonzero(known))
        ids=list(order[:16])
        for step in range(24):
            u=X[ids]
            chol=np.linalg.cholesky(kernel(u,u)+np.eye(len(ids))*.003)
            a=solve_triangular(chol,kernel(u,X),lower=True)
            b=solve_triangular(chol,y[ids]-y[ids].mean(),lower=True)
            upper=b@a+1.5*y[ids].std()*np.sqrt(np.maximum(0,1-(a*a).sum(0)))
            upper[ids]=-np.inf
            upper[~known]=-np.inf
            ids.append(int(upper.argmax()))
        def pick(sel): return max((int(i) for i in sel if feasible[i]),key=y.__getitem__)
        ai=pick(ids)
        rand=pick(order[:len(ids)])
        out.append(dict(seed=3120+seed,budget=len(ids),gp_Wh=y[ai],random_Wh=y[rand],
                        grid_Wh=y[feasible].max(),gp_id=ai,random_id=rand))
    return out

def paths():
    rows=[]
    for k in range(4):
        p=20
        cap=stop(p)
        tab=table(p)
        for side in range(4):
            for r in np.linspace(0,1,101):
                x,y=[(0,r*load(k,0)),(cap*r,load(k,r)),(cap,1-r),(cap*(1-r),0)][side]
                t,f,d,s=state(tab,y,x)
                rows.append(dict(drive=KINDS[k],leg=side,T_C=t-273.15,ice=f,MPa=y*p,
                                 mL=DV*x*1e6,deficit_J=d,entropy_JK=s))
    write('loops.csv',rows)

def main():
    if not (OUT/'replication.json').exists(): raise RuntimeError("Run benchmark.py first")
    air=read_air()
    allrows=[]
    winners=[]
    pareto=[]
    annual=[]
    variants=[]
    audit={}
    by_drive=[]
    for sc,temps in air.items():
        years=5 if sc in WEATHER else 1
        rows=[evaluate(g,sc,temps,years) for g in GRID]
        allrows+=rows
        pareto+=frontier(rows)
        uncon=max(rows,key=lambda r:r['annual_Wh'])
        limited=screen(rows)
        base=rows[GRID.index(BASE)]
        for label,row in [('fixed',base),('unconstrained',uncon),('screened',limited)]:
            winners.append(dict(selection=label,**row))
        for k in KINDS:
            by_drive.append(screen([r for r in rows if r['drive']==k]))
        print(sc,'screened',design(limited),round(limited['annual_Wh'],3),'unrestricted',round(uncon['annual_Wh'],3),flush=True)
        g=design(limited)
        changes=dict(reference={},poorer_contact=dict(contact=.55),low_film=dict(film_mult=.5),
                     high_film=dict(film_mult=1.5),delayed_nucleation=dict(gate=4.),
                     no_gate=dict(gate=0.),weak_conversion=dict(eta_mult=.5),
                     double_drag=dict(drag_mult=2.),idle_x10=dict(idle_mult=10.),
                     refinement=dict(segments=64))
        if sc=='Waste':
            changes.update(sunk_flow=dict(pump_mult=0.),extra_pumping=dict(pump_mult=2.))
        for key,kw in changes.items():
            variants.append(dict(test=key,**evaluate(g,sc,temps,years,**kw)))
        if sc in WEATHER:
            for j,n in enumerate(HOURS):
                start=sum(HOURS[:j])
                annual.append(dict(year=2021+j,**evaluate(g,sc,temps[start:start+n],1)))
        audit[sc]=dict(positive=int(sum(r['annual_Wh']>0 for r in rows)),count=len(rows),
                       max_residual_J=max(abs(r['residual_J']) for r in rows),
                       min_entropy_JK=min(r['entropy_JK'] for r in rows))
    write('winners.csv',winners)
    write('by_drive.csv',by_drive)
    write('pareto.csv',pareto)
    write('yearly.csv',annual)
    write('sensitivity.csv',variants)
    write('grid.csv',allrows)
    paths()
    # Never select on held-out 2024–25. Other scenario tables are descriptive.
    n=sum(HOURS[:3])
    train=[evaluate(g,'Lulea',air['Lulea'][:n],3) for g in GRID]
    write('training.csv',train)
    gp=active_search(train)
    write('search.csv',gp)
    held=[]
    for key,g in [('grid_train',design(screen(train))),('gp_seed3120',GRID[gp[0]['gp_id']]),
                  ('random_seed3120',GRID[gp[0]['random_id']]),('fixed',BASE)]:
        held.append(dict(method=key,train_Wh=train[GRID.index(g)]['annual_Wh'],
                         **evaluate(g,'Lulea',air['Lulea'][n:],2)))
    write('heldout.csv',held)
    (OUT/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print('GP vs random median',np.median([r['gp_Wh'] for r in gp]),np.median([r['random_Wh'] for r in gp]))

if __name__=='__main__': main()
