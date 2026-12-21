"""Independent voltage-domain quadrature of the time-domain JS sweep. Standard library."""
import math,csv
from pathlib import Path
base=Path(__file__).resolve().parent.parent/'analysis'
def run(C,R,eta,load,extra,leak):
    # Integrate dt = C dV/(I + leak) at each fixed load. Recover the
    # internal voltage at t=2 s by monotonic bisection.
    def travel(a,b,ma):
        watts=ma/200/eta
        def f(v):
            current=watts/v if R==0 else (v-math.sqrt(v*v-4*R*watts))/(2*R)
            return C/(current+leak)
        n=128
        h=(a-b)/n
        return h/3*(f(b)+f(a)+sum(f(b+i*h)*(4 if i%2 else 2) for i in range(1,n)))
    v0=4.5
    if extra:
        lo,hi=2.5,4.5
        for _ in range(44):
            mid=(lo+hi)/2
            if travel(v0,mid,load+extra)>2:lo=mid
            else:hi=mid
        v0=(lo+hi)/2
        assert v0>2.5+R*(load+extra)/200/eta/2.5
    end=2.5+R*load/200/eta/2.5
    return (2 if extra else 0)+travel(v0,end,load)
params={'bench':(5,0,.85),'fresh':(30,.036,.85),'aged':(18.9,.072,.80)}
errors=[]
with (base/'backup_sweep.csv').open() as f,(base/'integration_check.csv').open('w',newline='') as out:
    w=csv.writer(out);w.writerow(['pair','mA','extra_mA','JS_seconds','integral_seconds','abs_error_seconds'])
    for r in csv.DictReader(f):
        pair,ma,extra=r['pair'],int(r['5V_average_mA']),int(r['extra_first_2s_mA'])
        calc=run(*params[pair],ma,extra,0 if pair=='bench' else .0005)
        diff=abs(calc-float(r['t_seconds']))
        errors.append(diff)
        w.writerow([pair,ma,extra,r['t_seconds'],round(calc,6),round(diff,6)])
assert max(errors)<.02 and len(errors)==42
print('Independent comparisons',len(errors),'max seconds difference vs rounded JS',max(errors))
