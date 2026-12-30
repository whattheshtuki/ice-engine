"""Scale the same weather-driven spring system. Keep specific work and thermal time separate."""
from functools import lru_cache
import numpy as np
from engine import DV, V0, DRIVE, stop, area, simulate
from study import read_air, path_params, evaluate, write

KIND, PEAK, LENGTH, CUTOFF, FIN = 2, 36, 4., .9, 1
VOLUMES = (1, 10, 100, 1000, 10000)
FORMS = ("bank", "similar", "compact")
REFERENCE_L = V0 * 1000
STROKE_J_KG = PEAK * 1e6 * DV * stop(PEAK, CUTOFF) * area(KIND,1.)

def geometry(litres, form):
    """Length in mm. Model liquid volume divided by effective heat exchange area."""
    if not np.isfinite(litres) or litres<=0 or form not in FORMS:
        raise ValueError("Expected positive volume and a known geometry")
    mass=litres/REFERENCE_L
    if form=="bank":
        # Separate, nominally one-litre cells with the same thermal travel as the study.
        if int(litres)!=litres: raise ValueError("Whole one-litre cells only")
        return mass, int(litres), LENGTH
    if form=="similar":
        return mass, 1, LENGTH*mass**(1/3)
    # A cube with six active faces is a surface-area comparison only.
    return mass, 1, (litres/1000)**(1/3)*1000/6

@lru_cache(None)
def cold_hold(length,segments,film):
    g=(KIND, PEAK, length, CUTOFF, FIN)
    p=path_params(g,"Lulea",film_mult=film,segments=segments)
    # Separate constant cold trial. Stop the clock at the 90% cut-off.
    result,_=simulate(np.full(8760,-10.),**p)
    if not np.isclose(result["work_J"],STROKE_J_KG,atol=.001):
        raise RuntimeError("Cold hold did not finish")
    return result["cold_hours"]

def case(air,litres,form,*,years=5,setting="reference",segments=64,film=1.):
    mass,n,length=geometry(litres,form)
    g=(KIND,PEAK,length,CUTOFF,FIN)
    # evaluate uses intensive quantities, with zero controller draw for this step.
    r=evaluate(g,'Lulea',air,years,segments=segments,film_mult=film,idle_mult=0.)
    event=DRIVE[KIND,6]*r['equiv_strokes']/3600
    # Per-stroke overhead is fixed per actuator. Return friction scales with swept volume.
    drag_Wh=(r["reset_Wh"]-event)*mass
    before_controls=r["converted_Wh"]*mass-drag_Wh
    hours=len(air)/years
    idle=DRIVE[KIND,5]*hours
    net=before_controls-(idle+event)*n
    return dict(setting=setting,litres=litres,form=form,water_kg=mass,actuators=n,
                length_mm=length,area_m2=r['air_area_m2']*mass,
                one_stroke_gross_Wh=STROKE_J_KG*mass/3600,
                cold_to_cutoff_h=cold_hold(length,segments,film),
                equiv_strokes_per_year=r['equiv_strokes'],
                gross_Wh_y=r['gross_Wh']*mass,converted_Wh_y=r['converted_Wh']*mass,
                return_drag_Wh_y=drag_Wh,events_Wh_y=event*n,standby_Wh_y=idle*n,
                net_Wh_y=net,mean_W=net/hours,
                shared_controller_Wh_y=before_controls-event*n-idle,
                per_litre_overheads_Wh_y=before_controls-(idle+event)*litres,
                residual_J_kg=r['residual_J'],entropy_J_K_kg=r['entropy_JK'],
                withheld_Wh_y=r['withheld_Wh']*mass,
                max_ice=r['max_ice'],max_gauge_MPa=r['max_MPa'])

def main():
    air=read_air()
    runs=[('reference','Lulea',64,1.),('refined','Lulea',128,1.),
          ('original_step','Lulea',16,1.),('half_film','Lulea',64,.5),
          ('higher_film','Lulea',64,1.5),('southern_weather','Stockholm',64,1.)]
    rows=[]
    for setting,site,steps,film in runs:
        for volume in VOLUMES:
            for form in FORMS:
                r=case(air[site],volume,form,setting=setting,segments=steps,film=film)
                rows.append(r)
                if volume in (1,1000,10000) and setting in ('reference','refined','half_film'):
                    print(setting,volume,form,*[round(r[k],4) for k in (
                        'net_Wh_y','mean_W','area_m2','equiv_strokes_per_year',
                        'cold_to_cutoff_h','one_stroke_gross_Wh','per_litre_overheads_Wh_y')])
    write('scale.csv',rows)
if __name__=="__main__":main()
