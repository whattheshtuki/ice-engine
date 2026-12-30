"""Test steady sensor service with finite storage in the low-resistance waste-stream case."""
import csv
from pathlib import Path
import numpy as np
from engine import DRIVE, DV, KINDS, stop, simulate
from study import path_params, read_air, write

def reserve(increments):
    """Smallest usable buffer for a periodic hourly ledger with free spillage and a suitable initial charge."""
    if sum(increments)<-1.e-11:
        return None
    # Every circular interval is represented. Longer spans add no deficit.
    s=np.r_[0.,np.cumsum(np.tile(increments,2))]
    return float(max(np.maximum.accumulate(s)-s))

def check(plant):
    """One representative 12-hour period, after convergence. Only for a completed return."""
    kind=KINDS.index(plant["drive"])
    peak=int(plant["MPa"])
    target=float(plant["target"])
    cap=DV*stop(peak,target)
    g=(kind,peak,float(plant['mm']),target,int(plant['fins']))
    _,trace=simulate(read_air()['Waste'],**path_params(g,'Waste'),record=True)
    h=trace[-12:]
    assert np.allclose(h,trace[-24:-12]) and abs(h[-1,3])<1e-9
    delta=np.diff(np.r_[0.,h[:,3]])*1.e-6  # mL to m³
    _,fr,tx,gen,drag,idle,event=DRIVE[kind]
    produced=(h[:,4]-np.maximum(delta,0)*fr*1.e6)*tx*gen
    reset=np.maximum(-delta,0)*(drag*1.e6/.65+event/cap)
    pumps=(h[:,5]+h[:,6])*float(plant["dp_kPa"])*1000/(4.e6*4*.45)
    services=reset+pumps+(idle+50.e-6)*3600
    services[::6]+=1.  # J per stream change
    assert min(produced)>-1.e-7
    # Preserve the full-year run's initial transient separately in industrial_retry.csv.
    electric=produced/3600
    upkeep=services/3600
    return electric,upkeep

def study_sensor():
    with Path('results/industrial_retry.csv').open(encoding='utf8',newline='') as f:
        pick=next(r for r in csv.DictReader(f) if float(r['dp_kPa'])==1. and float(r['film_fraction'])==1.)
    electricity,aux=check(pick)
    rows=[]
    for eta,leak_uW in [(1.,0.),(.90,10.),(.80,10.)]:
        # All input and demand pass through the store. Bill each hour's loads
        # before crediting generation. This penalises same-hour coincidence.
        limit=(eta*eta*sum(electricity)-sum(aux))/12-leak_uW*1.e-6
        for demand_uW in [100,1000,2000,3000]:
            ledger=np.column_stack((-(aux+(leak_uW+demand_uW)*1.e-6)/eta,
                                    electricity*eta)).ravel()
            need=reserve(ledger)
            rows.append(dict(one_way_efficiency=eta,leak_uW=leak_uW,load_uW=demand_uW,
                         pre_storage_net_Wh_y=sum(electricity-aux)*730,limit_uW=limit*1.e6,
                         storage_balance_Wh_y=sum(ledger)*730,sustained=need is not None,
                         usable_buffer_mWh=None if need is None else 1000*need))
    return rows
if __name__=='__main__':
    rows=study_sensor()
    write('sensor.csv',rows)
    for r in rows:
        print(r['one_way_efficiency'],r['load_uW'],r['limit_uW'],r['pre_storage_net_Wh_y'],r['usable_buffer_mWh'])
