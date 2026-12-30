"""Does a gearbox earn its keep with real weather? No weather forecast or shift under load."""
import numpy as np
from itertools import combinations
from engine import DRIVE, DV, simulate
from study import read_air, path_params, write

def play(temps,years,low,high,threshold,steps=32):
    # Select only at a reset, then keep the ratio through every partial reversal.
    g=(0,low,9,.9,0)
    r,_=simulate(temps,gear_pair=(high,threshold),**path_params(g,'Lulea',segments=steps))
    if abs(r['first_law_J'])>.001 or r['Sgen_JK']<-.00001:raise ValueError(r)
    _,fr,tx,gen,reset,idle,event=DRIVE[0]
    v=r['returned_m3']
    gross=r['work_J']-r['final_load_MPa']*1e6*r['end_x']*DV
    shaft=max(0,gross-fr*1.e6*v)*tx
    ordinary=event*r['gear_equiv']+reset*1.e6*v/.65+idle*3600*len(temps)
    extra=0. if low==high else 5.e-6*3600*len(temps)+r['gear_changes']*1.
    scale=1/(3600*years)
    return dict(low_MPa=low,high_MPa=high,threshold_C=threshold,shifts_y=r['gear_changes']/years,
                shaft_Wh_y=shaft*scale,before_selector_Wh_y=(shaft*gen-ordinary)*scale,
                selector_Wh_y=extra*scale,net_Wh_y=(shaft*gen-ordinary-extra)*scale,
                first_law_J=r['first_law_J'],entropy_JK=r['Sgen_JK'])

def main():
    temps=read_air()['Lulea']
    train,hold=temps[:3*8760],temps[3*8760:]
    rows=[]
    pressures=range(2,41,2)
    for mode,options in [
        ('fixed',[(p,p,-99) for p in pressures]),
        ('pair',[(l,h,b) for l,h in combinations(pressures,2) for b in (-1.5,-2,-3,-4,-6,-8)])]:
        trial=[dict(mode=mode,**play(train,3,*case)) for case in options]
        best=max(range(len(trial)),key=lambda i:trial[i]['net_Wh_y'])
        for i,r in enumerate(trial):r['selected']=int(i==best)
        rows+=trial
        chosen=options[best]
        out=[dict(mode=mode,period=period,**play(a,y,*chosen)) for period,a,y in
             [('2021-23',train,3),('2024-25',hold,2),('2021-25',temps,5)]]
        if mode=='fixed':winners=[]
        winners+=out
    write('shift_training.csv',rows)
    write('shift_check.csv',winners)
    for row in winners:print(row['mode'],row['period'],row['low_MPa'],row['high_MPa'],
                              row['threshold_C'],row['shaft_Wh_y'],row['net_Wh_y'],row['shifts_y'])
if __name__=='__main__':main()
