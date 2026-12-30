"""Load-side checks, flywheel thought experiment and alternate decision constraints."""
import csv
import json
from itertools import groupby
import numpy as np
from scipy.integrate import quad
from engine import stop, DV, V0, T0, table, state, simulate, DRIVE
from study import read_air, path_params, BASE, write, OUT

def buffer(inputs,loss_w=0.,loss_h=0.,delay=0):
    """1 h bins with constant power per bin. Floor at rest, no draw from outside."""
    e=0.
    series=[]
    for j in list(inputs)+[0.]*delay:
        net=j-loss_w*3600
        if loss_h:
            e=max(0.,e*np.exp(-loss_h)+net*(-np.expm1(-loss_h))/loss_h)
        else: e=max(0.,e+net)
        series.append(float(e))
    return series

def wheel():
    # Cold hold long enough to reach stop. Strokes all use the same load law.
    r,tr=simulate(np.full(48,-10.),**path_params(BASE,'Lulea',segments=128),record=True)
    end=np.where(tr[:,4]>1e-7)[0][-1]+1
    _,fr,tx,*_=DRIVE[0]
    shaft=tr[:end,4]*(1-fr/20)*tx
    charge_h=r['cold_hours']
    work=float(shaft.sum())
    rows=[]
    for loss in (0,.005,.01,.02,.03,.04,.05,.1):
        for decay in (0.,.02,.10):
            for delay in (0,12,72):
                E=buffer(shaft,loss,decay,delay)[-1]
                rows.append(dict(drag_mW=loss*1000,decay_per_hour=decay,delay_h=delay,
                                 rotor_J=E,rotor_Wh=E/3600,mean_shaft_W_25s=E/25,
                                 triangular_peak_W_25s=2*E/25))
    write("flywheel.csv",rows)
    series=[]
    for i,val in enumerate(shaft):
        series.append(dict(hour=i+1,pushed_J=val,ice=tr[i,1],stroke_mL=tr[i,3],
                           ideal_J=buffer(shaft)[i],drag10_J=buffer(shaft,.01)[i],
                           drag30_J=buffer(shaft,.03)[i]))
    write("charge.csv",series)
    # Low-pressure thaw and fixed-volume depressurisation. Zero gauge return work.
    cap=stop(20)
    _,_,deficit,ds=state(table(20),1.,cap)
    rejected=deficit-r['work_J']
    _,thaw_trace=simulate(np.r_[np.full(48,-10.),np.full(72,8.)],
                           **path_params(BASE,'Lulea',segments=128),record=True)
    thaw_hours=int(np.where(thaw_trace[48:,1]<1e-9)[0][0]+1)
    return dict(freeze_h=charge_h,thaw_h_rounded_up=thaw_hours,gross_J=r['work_J'],
                charge_shaft_J=work,extracted_mL=cap*DV*1e6,
                heat_rejected_J=rejected,thaw_heat_J=deficit,
                mean_input_mW=work/charge_h/3.6,ideal_25s_mean_W=work/25,
                ideal_25s_triangular_peak_W=2*work/25,ideal_24h_mean_W=work/86400,
                instantaneous_rate_peak_W=r['peak_W'],
                buffered_80pct_25s_W=work*.8/25,
                carnot_J=deficit*(1-263.15/281.15),entropy_created_JK=rejected/263.15-deficit/281.15,
                freezer_COP3_Wh=rejected/3/3600,
                min_fridge_J=rejected*(281.15/263.15-1),
                omega_rad_s_I500=(2*work/500)**.5)

def reading():
    a=read_air()
    with (OUT/'winners.csv').open() as f:
        r=next(row for row in csv.DictReader(f) if row['scenario']=='Lulea' and row['selection']=='screened')
    g=(2,int(r['MPa']),int(r['mm']),float(r['target']),int(r['fins']))
    totals,tr=simulate(a['Lulea'],**path_params(g,'Lulea'),record=True)
    longest=max(len(list(block)) for dry,block in groupby(tr[:,4]<1.e-7) if dry)
    pv_incident=float(np.sum((a['Solar']-a['Lulea'])*14/.5)/5)
    annual=float(r['annual_Wh'])
    results=dict(longest_no_work_days=longest/24,
                 buffer_for_100uW_plus_idle_Wh=longest*(.0001+DRIVE[2,5]),
                 pv_incident_Wh_m2=pv_incident,
                 pv_1W_net_Wh=pv_incident/1000*.70,
                 pv_equal_area_Wh=pv_incident*float(r['air_area_m2'])*.18*.70,
                 Saft_cell_Wh=9.36,
                 ten_years_USD_per_kWh=float(r['cost_index_USD'])/(annual*.01),
                 ten_year_break_even_at_025_USD_per_kWh=annual*.01*.25)
    # Alternative PCM with chosen *illustrative* constants, not a Seatrec forecast.
    # L=200 kJ/kg, dv=120 mL/kg, melt expansion. Integrate ideal constant dT/dp.
    results['illustrative_wax']=dict(melt_at_20MPa_C=10.+20e6*.00012*283.15/200000,
                                    work_at_20MPa_J_kg=quad(lambda f:20e6*.00012,0,1)[0],
                                    reversible_bound_J_kg=200000*(1-278.15/293.15))
    with (OUT/'grid.csv').open() as f:
        rows=[row for row in csv.DictReader(f) if row['scenario'] in ('Waste','Lulea')]
    limits=[]
    for sc in ('Lulea','Waste'):
        for budget,wear,maxp in [(200,250,40),(350,100,40),(350,250,40),(350,250,20),(700,5000,50)]:
            choices=[row for row in rows if row['scenario']==sc and float(row['cost_index_USD'])<=budget
                     and float(row['wear_index'])<=wear and int(row['MPa'])<=maxp]
            if not choices: continue
            best=max(choices,key=lambda row:float(row['annual_Wh']))
            limits.append(dict(budget=budget,wear_limit=wear,pressure_limit=maxp,**best))
    write('constraints.csv',limits)
    return results

if __name__=='__main__':
    x=json.dumps(dict(flywheel=wheel(),alternatives=reading()),indent=2)
    (OUT/'comparisons.json').write_text(x+'\n')
    print(x)
