"""Logic hold-up on the separate 5 V rail. No controller outputs."""
import itertools,math,csv
from pathlib import Path
path=Path(__file__).resolve().parents[1]/'analysis'
def reserve(extra=100,pulses=((0,2),),initial=4.5,cap=31.5,rs=.072,eff=.8,step=.005,watts=12.48**2/59.47):
    t=0.;v=initial;peak=0.;reason='terminal floor';worst=5
    while t<240:
        active=any(a<=t+1e-7 and t+1e-7<b for a,b in pulses)
        i5=.30184+extra/1000+(2*watts/3.75 if active else 0.)
        p=i5*5/eff;d=v*v-4*rs*p
        if d<0:reason='power shortfall';break
        i=2*p/(v+math.sqrt(d))
        peak=max(i,peak)
        if active:worst=min(worst,v-rs*i)
        if v-i*rs<=2.5:break
        v-=(i+.0005)*step/cap
        t+=step
    assert t<240
    return [round(t,3),round(peak,4),round(worst,4) if worst<5 else '',reason,all(t>=b-1e-6 for a,b in pulses),t>=72-1e-6]
def main():
    modes={'none':(), 'early 2':((0,2),),'early 4':((0,4),),'late 2':((58,60),),'two 2 s':((0,2),(15,17)), 'retry at 60':((0,2),(60,62))}
    rows=[]
    for ma,v,bank,mode in itertools.product([80,100,120,130],[4.3,4.5],['H','stress'],modes):
        cap,r,eta=(31.5,.072,.80) if bank=='H' else (28.35,.108,.75)
        z=reserve(ma,modes[mode],v,cap,r,eta)
        rows.append([bank,ma,v,cap,r,eta,mode,*z])
        if bank=='H' and ma==100:print(v,mode,z)
    with (path/'reserve.csv').open('w',newline='') as f:csv.writer(f).writerows([['Bank','Additional mA','Starting V','Effective F','Ohm','Efficiency','Schedule','Seconds','Peak cap A','Lowest pulse V','Cutoff','All pulses completed','Reached 72 s'],*rows])
    assert abs(reserve()[0]-76.88)<.02 and abs(reserve(80)[0]-81.1)<.02
    assert abs(reserve(step=.001)[0]-reserve()[0])<.01
if __name__=='__main__':main()
