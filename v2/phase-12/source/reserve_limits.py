"""Sensitivity screen for an isolated release branch. No machine interface."""
import sys,csv
from pathlib import Path
here=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(here.parent/'phase-10'/'source'))
from reserve import reserve
# Continuous 5 V current in mA, including the base model's 301.84 mA.
def run(c,r,v,eff,current,pulses,step=.005):
    return reserve(current-301.84,pulses,v,c,r,eff,step)
def edge(f,a,b):
    assert f(a)!=f(b)
    sa=f(a)
    for _ in range(14):
        m=(a+b)/2
        if f(m)==sa:a=m
        else:b=m
    return (a+b)/2
cases=[]
for kind,c,r,eff in [('H',31.5,.072,.80),('Stress',28.35,.108,.75)]:
 for v in (4.3,4.5):
    for sched,pul in [('Isolated release load',()),('One pull',((0,2),)),('Two pulls',((0,2),(15,17)))]:
        z=run(c,r,v,eff,401.84,pul)
        need=edge(lambda f:run(f,r,v,eff,401.84,pul)[0]>=72,15,53)
        ceiling=edge(lambda i:run(c,r,v,eff,i,pul)[0]>=72,220,570)
        checked=run(c,r,v,eff,401.84,pul,.0025)
        assert abs(z[0]-checked[0])<.008
        cases.append([kind,c,r,v,eff,sched,z[0],round(need,2),round(ceiling,2),round(ceiling-301.84,2)])
with (here/'records'/'reserve-limits.csv').open('w',newline='') as f:
    csv.writer(f).writerows([['Case','Effective F','Stack Ohm','Initial V','Efficiency','Load on logic reserve','s at 401.84 mA','Effective F for 72s','Total average constant 5V mA at 72 s excluding pulse','Additional mA beyond 301.84 at 72 s'],*cases])
assert len(cases)==12
assert [x[6] for x in cases if x[0]=='H' and x[3]==4.5][1:]==[76.885,69.54]
for row in cases:print(*row)
# Screen redesign targets. No part selection or permission to retry follows.
targets=[]
for f,pul in [(38,()),(46,((0,2),(15,17)))]:
    z=run(f,.108,4.3,.75,401.84,pul)
    targets.append([f,len(pul),z[0],round(z[0]-72,3),z[1]])
    assert z[0]>72 and z[4] and abs(z[0]-run(f,.108,4.3,.75,401.84,pul,.001)[0])<.01
print(targets)
with (here/'records'/'reserve-targets.csv').open('w',newline='') as f:
    csv.writer(f).writerows([['Minimum effective F example','Simultaneous pair pulses','Predicted s','Difference to 72 s','Peak reserve A'],*targets])
