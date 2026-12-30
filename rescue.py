"""Auditable counterfactuals. Where would the original negative result change sign?"""
from study import GRID, evaluate, read_air, write, KINDS
from scale import geometry, VOLUMES
from engine import DRIVE

# Four stream changes per day, one every six hours.
# Count one transition charge per change (including the annual boundary).
def flowing(rows,days=365):
    valid=[r for r in rows if r["MPa"]<=40 and r['cost_index_USD']<=350 and r['wear_index']<=250]
    extra=4*days*1./3600 + 50e-6*days*24
    def balance(r,dp):return r['annual_Wh']+r['pump_Wh']*(1-dp/10)-extra
    def limit(r):return 10*balance(r,0)/r['pump_Wh']
    ceiling=max(map(limit,valid))
    for dp in (10.,5.,2.5,2.,1.,.5,0.):
        best=max(valid,key=lambda r:balance(r,dp))
        row={k:best[k] for k in ['drive','MPa','mm','target','fins','wear_index','cost_index_USD','equiv_strokes']}
        row.update(dp_kPa=dp,eligible=len(valid),net_before_flow_Wh_y=balance(best,0),
                   switch_control_Wh_y=extra,pumping_Wh_y=best['pump_Wh']*dp/10,
                   net_Wh_y=balance(best,dp),mean_mW=balance(best,dp)*1000/(days*24),
                   best_possible_break_even_kPa=ceiling,
                   cold_heat_Wh_y=best['heat_rejected_Wh'],
                   useful_fraction_at_COP3=max(0,3*balance(best,dp)/best['heat_rejected_Wh']))
        yield row

def industrial(air):
    rows=[]
    for film in (.25,.5,1.):
        candidates=[evaluate(g,'Waste',air,1,film_mult=film) for g in GRID if g[1]<=40]
        rows.extend([dict(film_fraction=film,**r) for r in flowing(candidates)])
    return rows

def one_large(air):
    # Single vessel only. Re-test drive, pressure and cutoff under unchanged area.
    # Hold pressure class. Report rather than filter wear. No capital cost claim.
    rows=[]
    for form in ('similar','compact'):
        for litres in VOLUMES[-2:]:
            m,n,length=geometry(litres,form)
            for kind in (0,1,2):
                for p in (2,5,8,12,16,20,24,28,32,36,40):
                    for ice in (.3,.5,.7,.9):
                        r=evaluate((kind,p,length,ice,1),'Lulea',air,5,segments=64,idle_mult=n/m)
                        fixed_event=r['equiv_strokes']*DRIVE[kind,6]/3600
                        net=m*r['annual_Wh']+(m-n)*fixed_event
                        rows.append(dict(litres=litres,form=form,drive=KINDS[kind],pressure_MPa=p,
                                         cutoff=ice,work_Wh_y=m*r['gross_Wh'],net_Wh_y=net,
                                         wear_index=r['wear_index'],mean_W=net*5/len(air)))
    return rows

def main():
    air=read_air()
    flows=industrial(air['Waste'])
    write('industrial_retry.csv',flows)
    for r in flows:
        if r['dp_kPa'] in (0,1,10):
            print(*[r[k] for k in ('film_fraction','dp_kPa','drive','net_Wh_y','mean_mW',
                                     'best_possible_break_even_kPa','useful_fraction_at_COP3')])
    scaled=one_large(air['Lulea'])
    write('scale_retune.csv',scaled)
    for f in ('similar','compact'):
        for v in VOLUMES[-2:]:
            print(max((r for r in scaled if r['litres']==v and r['form']==f),key=lambda row:row['net_Wh_y']))
if __name__=='__main__': main()
