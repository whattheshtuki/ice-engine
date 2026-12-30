"""Sensitivity to a free warm-air source, and a like-for-like pumping benchmark."""
import csv
from datetime import date
from engine import DRIVE, coexist
from gravity import COLD, G, P, cycle
from study import OUT, write


def warm_source(air):
    """Exact same 1 kg gravity cycle and air films. No new fans or site model."""
    r = cycle(0., air, .75, *DRIVE[1, 2:])
    return dict(cold_air_C=COLD, boundary_MPa=P, melt_C=coexist(P*1e6)[0]-273.15,
                reset_h=r['cycle_h']-r['freeze_h'], heat_to_water_Wh=r['water_Qin_J']/3600,
                after_10mW_mW=r['mean_cycle_net_mW']-10, **r)


def pump_reference(price=1., wire_to_water=.4):
    """Use the actual replay total. A fixed price and efficiency are illustrative."""
    with (OUT/'job_replay.csv').open(encoding='utf8') as f:
        result, = [r for r in csv.DictReader(f)
                   if r['city']=='Lulea' and r['drive']=='gear' and r['MPa']=='16'
                   and float(r['capacity_J'])==300 and float(r['efficiency'])==.4]
    days = (date(2026,1,1)-date(2024,1,1)).days
    water = float(result['litres'])
    joules = float(result['water_J'])
    assert abs(water*G-joules)<1e-6  # kg/litre, one metre
    wh = joules/(3600*wire_to_water)
    return dict(days=days, full=int(result['full']), litres=water, litres_day=water/days,
                head_m=1., water_J=joules, wire_to_water=wire_to_water, pump_Wh=wh,
                dollars_kWh=price, electricity_cents=price*wh/10)


if __name__=='__main__':
    write('edge_cases.csv',[warm_source(a) for a in (2.,8.,15.,30.,40.)])
    write('pump_reference.csv',[pump_reference()])
