"""Separate optimization for a slow shaft and for a burst of pumping at a weather cue."""
import csv
import numpy as np
from engine import KINDS, DRIVE, DV, stop, simulate
from study import GRID, HOURS, read_air, path_params, write, evaluate
from gearing import G


def calls(air, cold=-2., warm=2.):
    """One request on the third warm hour after six consecutive cold hours."""
    armed=False
    a=b=0
    out=[]
    for i,t in enumerate(air):
        a=a+1 if t<=cold else 0
        b=b+1 if t>=warm else 0
        if a>=6: armed=True
        if armed and b>=3:
            out.append(i)
            armed=False
    return np.array(out,dtype=int)


def eligible(r):
    return (float(r['MPa'])<=40 and float(r['cost_index_USD'])<=350 and
            float(r['wear_index'])<=250)


def shaft(row):
    # Use the same transmission assumptions and reset reserve as the annual study.
    return float(row['converted_Wh'])/DRIVE[KINDS.index(row['drive']),3]-float(row['reset_Wh'])


def ledger(g,air,segments=16,**options):
    k,p,_,target,_=g
    r,tr=simulate(air,**path_params(g,'Lulea',segments=segments,**options),record=True)
    assert abs(r['first_law_J'])<.02 and r['Sgen_JK']>=-.005
    _,fr,tx,_,drag,_,reset=DRIVE[k]
    dv=np.maximum(0.,np.diff(np.r_[0.,tr[:,3]]))
    assert np.isclose(dv.sum(),r['volume_m3']*1e6,rtol=1e-7)
    # In mL, MPa*mL is J. Set aside reset effort as the weight goes up.
    cap=DV*stop(p,target)*1e6
    energy=(tr[:,4]-dv*fr)*tx-dv*(drag/.65+reset/cap)
    return energy


def serve(income,when,capacity=250.,charge=.8,pump=.5,litres=10.,head=1.,leak=0.,trip=0.):
    """Losses in J, leak as fraction per hour. Dump surplus at the store limit."""
    if not (0<charge<=1 and 0<pump<=1 and min(litres,head,capacity)>0 and
            0<=leak<1 and trip>=0 and np.isfinite(income).all()): raise ValueError()
    need=litres*G*head/pump
    # Nonnegative increments can be summed between events if the store never leaks.
    # A negative increment represents a passive reset reserve the mechanism cannot pay.
    if np.min(income)<-1e-7: raise ValueError('local energy shortfall')
    income=charge*np.maximum(0.,income)
    store=overflow=lost=used=0.
    amounts=[]
    start=0
    for i in [*when,len(income)]:
        end=min(len(income),i+1)
        chunk=income[start:end]
        if not leak:
            store+=float(chunk.sum())
            overflow+=max(0.,store-capacity)
            store=min(store,capacity)
        else:
            for e in chunk:
                lost+=store*leak
                store=store*(1-leak)+e
                overflow+=max(0.,store-capacity)
                store=min(store,capacity)
        if i<len(income):
            expense=min(trip,store)
            lost+=expense
            store-=expense
            spend=min(store,need)
            used+=spend
            store-=spend
            amounts.append(litres*spend/need)
        start=end
    assert abs(income.sum()-lost-overflow-used-store)<1e-5
    return dict(calls=len(when),full=sum(v>=litres-1e-7 for v in amounts),
                empty=sum(v<1e-7 for v in amounts),litres=sum(amounts),capacity_J=capacity,
                input_J=float(income.sum()),overflow_J=overflow,loss_J=lost,pump_in_J=used,
                retained_J=store,water_J=used*pump),amounts


def spec(g):
    k,p,l,z,f=g
    return dict(drive=KINDS[k],MPa=p,mm=l,target=z,fins=f)


def main():
    air=read_air()['Lulea']
    n=sum(HOURS[:3])
    train,test=air[:n],air[n:]
    requests=calls(train)
    with open('results/training.csv',encoding='utf8') as f: rows=list(csv.DictReader(f))
    assert len(rows)==len(GRID)
    ranked=[]
    for g,r in zip(GRID,rows):
        assert all(str(r[key])==str(v) for key,v in spec(g).items())
        if not eligible(r): continue
        income=ledger(g,train)
        if income.min() < -1e-7: continue
        water,_=serve(income,requests)
        ranked.append((g,dict(**spec(g),electric_Wh_y=float(r['annual_Wh']),shaft_Wh_y=shaft(r),
                              cost=float(r['cost_index_USD']),wear=float(r['wear_index']),**water)))
    write('job_training.csv',[r for g,r in ranked])
    # Post-hoc robustness question. Only use training data to choose the setting.
    robust=[]
    for g,r in ranked:
        if r['full']!=len(requests): continue
        q,_=serve(ledger(g,train),requests,pump=.4)
        robust.append((g,dict(**spec(g),cost=r['cost'],**q)))
    write('job_retry.csv',[r for g,r in robust])
    middle=max(robust,key=lambda pair:(pair[1]['full'],pair[1]['litres'],-pair[1]['cost']))[0]
    print('retry',middle,'eligible',len(robust))
    retries=[]
    def select(target):
        return max(ranked,key=lambda pair:(pair[1][target],-pair[1]['cost'],-pair[1]['wear']))
    winners={select(k)[0] for k in ('electric_Wh_y','shaft_Wh_y','litres')}
    for g in sorted(winners | {middle}):
        for city in ('Lulea','Stockholm'):
            weather=read_air()[city][n:]
            inc=ledger(g,weather,128)
            for size in (250.,300.,500.,1000.,1562.):
                for eta in (.4,.5):
                    data,_=serve(inc,calls(weather),capacity=size,pump=eta)
                    retries.append(dict(city=city,**spec(g),efficiency=eta,**data))
    write('job_replay.csv',retries)
    print('training',len(ranked),len(requests),flush=True)
    tests=[]
    events=[]
    with open('data/temperature.csv',encoding='utf8') as f: times=[r['UTC'] for r in csv.DictReader(f)][n:]
    thermal=[]
    for objective in ['electric_Wh_y','shaft_Wh_y','litres']:
        g,r=select(objective)
        print(objective,g,r[objective],flush=True)
        check=evaluate(g,'Lulea',test,2)
        for exposure in ('air','fixed','selective'):
            sun=read_air()['Solar'][n:]-test
            source=test+sun if exposure=='fixed' else test
            options={'control':3,'sun':sun} if exposure=='selective' else {}
            inputs=ledger(g,source,segments=128,**options)
            aux=evaluate(g,'Lulea',source,2,segments=128,**options)
            moves=aux['shutter_moves']*2
            control_J=5e-6*3600*len(test)+.2*moves if exposure=='selective' else 0.
            for sizing in [250.,1000.]:
                q,_=serve(inputs,calls(test),capacity=sizing)
                thermal.append(dict(objective=objective,exposure=exposure,**spec(g),moves=moves,
                                    auxiliary_J_external=control_J,shaft_Wh_y=shaft(aux),
                                    complete_returns=aux['full_resets']*2,**q))
        for name,args in [('base',{}),('small',dict(capacity=100.)),('large',dict(capacity=1000.)),
                          ('lossy',dict(charge=.6,pump=.25,trip=5.,leak=.001)),
                          ('no_pump_loss',dict(pump=1.)),('higher',dict(head=3.)),
                          ('pump40',dict(pump=.4)),('pump35',dict(pump=.35)),('slow_leak',dict(leak=.001)),
                          ('charge60',dict(charge=.6)),('release',dict(trip=5.)),('no_carry',dict(capacity=196.133)),
                          ('warmer',{}),('fine',{})]:
            req=calls(test,warm=4. if name=='warmer' else 2.)
            income=ledger(g,test,128 if name=='fine' else 16)
            if income.min()<-1.e-7:raise ValueError('insufficient reset reserve')
            result,values=serve(income,req,**args)
            tests.append(dict(objective=objective,trial=name,**spec(g),shaft_Wh_y=shaft(check),
                              electric_Wh_y=check['annual_Wh'],**result))
            if name=='base':
                print('test',result['full'],result['calls'],round(result['litres'],2),round(shaft(check),3))
                for i,v in zip(req,values):events.append(dict(objective=objective,UTC=times[i],litres=v))
    write('job_thermal.csv',thermal)
    write('job_test.csv',tests)
    write('job_events.csv',events)


if __name__=='__main__':
    main()
