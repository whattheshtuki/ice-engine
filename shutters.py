"""Hourly, local information only. Incremental electricity compared with fixed exposure."""
from study import read_air,evaluate,write

LEADER=(2,36,4,.9,1)

def paired_checks(air,sun):
    """Compare the two spring leaders with the same solar capital allowance.

    A small gain can be comparable to integration error. Repeat the comparison
    on a finer solver grid and disclose the budget left for any extra hardware.
    """
    rows=[]
    for g in [LEADER,(2,32,4,.9,1)]:
        for factor in (.25,.5,1.):
            for n in (16,64,128):
                fixed=evaluate(g,'Solar',air+sun*factor,5,segments=n)
                auto=evaluate(g,'Solar',air,5,control=3,sun=sun*factor,segments=n)
                moves=auto['shutter_moves']
                net=auto['annual_Wh']-5e-6*len(air)/5-.2*moves/3600
                rows.append(dict(peak_MPa=g[1],solar_fraction=factor,segments=n,
                                 fixed_Wh=fixed['annual_Wh'],automatic_Wh=net,
                                 difference_Wh=net-fixed['annual_Wh'],moves_y=moves,
                                 fixed_wear=fixed['wear_index'],automatic_wear=auto['wear_index'],
                                 budget_left_before_actuator=350-fixed['cost_index_USD']))
    write('shroud_refinement.csv',rows)

def experiment():
    a=read_air()
    sun=a['Solar']-a['Lulea']
    rows=[]
    for city in ('Lulea','Stockholm','Diurnal'):
        years=1 if city=='Diurnal' else 5
        temp=a[city]
        ref=evaluate(LEADER,city,temp,years)
        cases=[('open',0,.1),('shade_liquid',1,.1),('complete_phase',2,.1),
               ('leaky_complete',2,.4),('insulated_complete',2,.02)]
        if city=='Lulea': cases.extend([('fixed_solar',0,.1),('solar_when_icy',3,.1)])
        for label,policy,leak in cases:
            sky=a['Solar'] if label=='fixed_solar' else temp
            r=evaluate(LEADER,city,sky,years,control=policy,leak=leak,sun=sun if policy==3 else None)
            extra=r['annual_Wh']-ref['annual_Wh']
            moves=r['shutter_moves']
            for mode,idle_uW,move_J in [('ideal',0,0),('low',5,.2),('costly',50,1.)]:
                if mode!='ideal' and not policy: continue
                debit=(idle_uW*1.e-6*len(temp)/years+move_J*moves/3600)
                rows.append(dict(site=city,policy=label,actuator=mode,annual_after_Wh=r['annual_Wh']-debit,
                                 change_Wh=extra-debit,moves_y=moves,covered_h_y=r['covered_h'],
                                 debit_Wh=debit,max_J_move_if_no_idle=max(0,extra)*3600/moves if moves else 0,
                                 max_idle_uW_if_free_moves=max(0,extra)*1e6*years/len(temp),
                                 strokes=r['equiv_strokes'],wear=r['wear_index'],
                                 error_J=r['residual_J'],entropy_JK=r['entropy_JK']))
    write('shutters.csv',rows)
    checks=[]
    for factor in (0.,.25,.50,.75,1.):
        fixed=evaluate(LEADER,'Lulea',a['Lulea']+sun*factor,5)
        active=evaluate(LEADER,'Lulea',a['Lulea'],5,control=3,sun=sun*factor)
        moves=active['shutter_moves']
        diff=active['annual_Wh']-fixed['annual_Wh']
        checks.append(dict(solar_fraction=factor,fixed_Wh=fixed['annual_Wh'],
                           selective_Wh=active['annual_Wh'],moves=moves,
                           incremental_Wh=diff,break_even_J_move_no_idle=diff*3600/moves,
                           low_gain_Wh=diff-5e-6*len(sun)/5-.2*moves/3600,
                           costly_gain_Wh=diff-50e-6*len(sun)/5-moves/3600))
    write('solar_check.csv',checks)
    paired_checks(a['Lulea'],sun)
    for row in rows:
        if row['site']=='Lulea' or row['actuator']=='low':
            print(row['site'],row['policy'],row['actuator'],*[round(row[k],4) for k in
                  ('annual_after_Wh','change_Wh','moves_y','max_J_move_if_no_idle','wear')])
    return rows

if __name__=='__main__': experiment()
