"""Companion figure for the bank replay, built only from saved results."""
import csv
from pathlib import Path
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.colors import ListedColormap


def rows(file):
    with Path('results/'+file+'.csv').open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def figure():
    cream,soft,amber,teal,coral='#fff3d6','#c8bbaa','#ffbf72','#7cdbcd','#ff957e'
    bg='#221b19'
    plt.rcParams.update({'figure.facecolor':bg,'axes.facecolor':bg,'axes.edgecolor':soft,
                         'text.color':cream,'axes.labelcolor':soft,'xtick.color':soft,
                         'ytick.color':soft,'font.size':12,'axes.spines.top':False,
                         'axes.spines.right':False,'font.family':'DejaVu Sans'})
    fig=plt.figure(figsize=(16,9))
    fig.text(.063,.932,'Can 24 ice cells share one store?',size=30,weight='bold')
    fig.text(.064,.877,'LULEÅ    /    24 × 1 kg    /    SIMULATED MECHANICAL WORK    /    WHAT THE SHTUKI?',color=amber,size=13)
    a=fig.add_axes([.067,.52,.39,.25])
    window=rows('accumulator_window')
    data=np.array([[float(r[f'cell_{j+1}_ml']) for r in window] for j in range(24)])
    a.imshow(np.sign(data),cmap=ListedColormap([coral,'#463b33',teal]),aspect='auto',interpolation='nearest')
    for x in np.arange(.5,24):a.axvline(x,color=bg,lw=.7)
    for y in np.arange(.5,23):a.axhline(y,color=bg,lw=.7)
    a.set(xticks=[0,6,12,18,24],xticklabels=['21:00','03:00','09:00','15:00','21:00'],
          yticks=[0,5,11,17,23],yticklabels=[1,6,12,18,24],ylabel='Cell')
    a.set_title('A rare overlap   /   15–16 April 2023 UTC',loc='left',pad=16,weight='bold')
    for x,label,c in [(.067,'■  Pushing',teal),(.17,'■  Resetting',coral),(.28,'■  Stationary',soft)]:
        fig.text(x,.45,label,color=c)
    fig.text(.067,.397,'Outward and return strokes shared only 12 hours in five years.',fontsize=12)
    w=[r for r in rows('accumulator') if r['site']=='Lulea' and r['layout']=='mixed' and r['cells']=='24']
    b=fig.add_axes([.567,.52,.39,.25])
    b.set_title('Work delivered over five years   /   2021–25',loc='left',pad=16,weight='bold')
    x=[0,.01,.1,.5,1.,2.,5.]
    y=[float(r['shaft_Wh']) for r in w if r['trial']=='loss' and r['low_MPa']=='12.0' and r['oil_fraction']=='0.9']
    b.set(xlim=(-.065,2.065),ylim=(140,245),xlabel='Shared oil loss while charged (mL/hour)',ylabel='Shaft work (Wh)')
    for row,c,label in [(w[1],soft,'0.1 mm ratchet'),(w[0],amber,'1 mm ratchet')]:
        value=float(row['shaft_Wh'])
        b.axhline(value,ls='--',color=c,lw=1.6)
        b.text(2.03,value+3,label,color=c,ha='right')
    b.plot(x[:-1],y[:-1],lw=2.7,marker='o',color=teal)
    b.text(.14,224,'Hydraulic accumulator',color=teal,weight='bold')
    b.set_xticks([0,.5,1,1.5,2])
    fig.text(.067,.313,'Complete 100 L fills out of 37 thaw calls   /   2024–25',fontsize=17,weight='bold')
    duty=[r for r in rows('accumulator_duty') if r['site']=='Lulea' and r['litres_per_thaw']=='100']
    for i,(j,label,c) in enumerate([(0,'1 mm ratchet',amber),(1,'0.1 mm ratchet',soft),
                                    (3,'Hydraulic, no leak',teal),(4,'Hydraulic, 0.1 mL/h',coral)]):
        r=duty[j]
        x=.067+i*.231
        fig.text(x,.248,label,fontsize=14)
        fig.text(x,.168,r['met']+' / 37',color=c,fontsize=30,weight='bold')
        fig.text(x,.122,f"{float(r['litres_at_1m_40pct']):,.0f} L including partial fills",color=soft,fontsize=12)
    fig.text(.067,.045,'SMHI hourly air temperatures (CC BY 4.0)   •   Assumed exposure and losses   •   1 m lift, 40% pump   •   No physical test',color=soft)
    path=Path('media/accumulator-results.png')
    path.parent.mkdir(exist_ok=True,parents=True)
    fig.savefig(path,dpi=120)
    plt.close(fig)


if __name__=='__main__':
    figure()
