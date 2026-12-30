"""Historical replication, independent of the new engine. SI except explicit suffixes."""
import csv
import json
from pathlib import Path
from iapws._iapws import _Melting_Pressure

def gas2019(p1=10e6, p2=25e6, water=.027, eps=.09, cold=-11, hot=21, gamma=1.4):
    # Kharseh Eq. 12. Deliberately preserve paper's temperature assumptions.
    d=p2/p1
    theta=(hot+273.15)/(cold+273.15)
    vgas=eps*water*d/(d-1)
    return p1*vgas*theta*(1-d**(1-gamma))/(gamma-1)

def benchmark():
    with open("data/lifts.csv",encoding="utf8") as handle:
        table=list(csv.DictReader(handle))
    rise=sum(float(row['rise_mm']) for row in table)
    meter=float(table[-1]['cumulative_meter_kWh'])-186.7
    n=len(table)
    d=2.5
    gamma=1.4
    v2=.09*.027/(d-1)
    early=10e6*v2*(d-d**(1/gamma))/(gamma-1)
    kinetic=.5*200*(70/3.6)**2
    model=gas2019()
    return {
        "2003":{"mean_mm":rise/n, "meter_change_kWh":meter, "meter_per_run_kWh":meter/n,
                "kWh_per_mm":meter/rise, "at_design_payload_J":2740*9.80665*rise/n/1000,
                "paper_estimate_J":324},
        "2015":{"reported_Wh":6.5,"model_Wh":early/3600,"gas_initial_L":v2*d*1000,
                "gas_stated_L":3,"mean_25s_W":early/25},
        "2019":{"reported_kJ":34.9,"text_kJ":model/1000,"table_kJ":gas2019(cold=-10)/1000,
                "mean_25s_W":model/25,"kinetic_kJ":kinetic/1000,"deficit_percent":100*(1-model/kinetic),
                "ideal_speed_kmh":3.6*(2*model/200)**.5, "P4_over_P1":294.15/262.15*d**(1-gamma),
                "outside_Ih_219_to_220_kJ_L":gas2019(219e6,220e6,.001)/1e3},
        "2017":{"at_minus20_measured_MPa":187,"at_minus20_IAPWS_MPa":_Melting_Pressure(253.15)},
        "SOLO_TREC":{"reported_J":6100,"Wh":6100/3600}
    }

if __name__=="__main__":
    result=json.dumps(benchmark(),indent=2)
    Path("results/replication.json").write_text(result+"\n",encoding="utf8")
    print(result)
