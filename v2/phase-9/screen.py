"""Static thresholds and electrical sizing. No actuation, timing control or physical data."""
import csv,itertools,math
from pathlib import Path
p=Path(__file__).resolve().parent
def write(name,head,rows):
    with (p/name).open('w',newline='') as f:
        csv.writer(f).writerows([head,*rows])
def f(x):return round(x,6)
def margin(x,free=20,drag=.03,rate=.072,H=15.2):return 1.5*(max(0,free-H+x)*rate+drag)
def wire(r,t,a):return r*a*(1+.00393*(t-20))
def scenario():
    pulls=[]
    for i in range(65):
        x=i*.05
        pulls.append([f(x),f(3.2-x),f(3.3-x),f(2.65-x),f(15.2-x),f(margin(x)),f(margin(x)/.00980665),'','','','',''])
    write('supplier-curve.csv',['Pin drop mm','Ideal remaining gap mm','With 0.10 extra travel mm','Nominal height vs deck mm','Spring length mm','Required force N at 0.03 drag','Required gf','Actual gap mm','Certified minimum hot N','Uncertainty N','Coil voltage V','Evidence ID'],pulls)
    # Control-supply input, above nominal coil load, grounded in Rev H.
    ma0=301.84
    rows=[]
    for t,v,d,a in itertools.product([0,20,40,60,80],[11.52,12,12.48],[0,.20,.40],[.95,1,1.05]):
        r=wire(62.6,t,a);i=(v-d)/r
        rows.append([t,v,d,a,f(r),f(1e3*i),f(1372*i),f(i*i*r),f(.40184+2*i*v/3.75)])
    write('coil-sensitivity.csv',['Winding C','Regulated V','Path drop V','Resistance factor','Resistance ohm','38 AWG mA','Ampere turns','Coil W','Pair incl controls A at 5 V'],rows)
    options=[]
    for name,w,source,comment in [
        ('SDT1020L 38 AWG 12 V',144/62.6,'NSF','No qualified pickup. Cold load fits current screen at 20 C'),
        ('SDT1020L 38 AWG 17 V',289/62.6,'NSF','50 percent winding point. New regulator needed'),
        ('SDT1020L 35 AWG 12 V',144/15.6,'NSF','25 percent winding point. Current too high'),
        ('S-10-38 C',2,'EMO','0.29 N at 2.5 mm. Longer body'),
        ('S-10-38 I',4,'EMO','0.52 N at 2.5 mm. Longer body'),
        ('S-10-38 L',8,'EMO','Higher power. Longer body'),
        ('S-10-38 P',20,'EMO','Higher power. Longer body')]:
        eq=.40184+2*w/3.75
        options.append([name,source,f(w),f(eq),'above' if eq>2.5 else 'within',comment])
    write('options.csv',['Actuator operating point','Source key','W per coil nominal','Pair A from 5 V at 75 percent conversion','Relative to 2.5 A trial ceiling','Finding'],options)
    rows=[]
    for top,th,play,extra,drag,fl in itertools.product([2.80,2.65],[.94,1.0],[.10,.20],[0,.05,.10],[0,.03,.08,.12],[17.6,18.8,20.0]):
        lift=42.50-39.2-2.23-th
        tip=3.2-top-lift-play-extra
        nose=.4-lift-extra
        net=.072*(fl-15.2)-.061732-drag
        rows.append([top,th,play,extra,drag,fl,f(lift),f(tip),f(nose),f(top-extra),f(net),f(margin(0,fl,drag)),f(margin(3.2,fl,drag)),('meets assumed dimensions and positive return' if min(tip,nose)>=.20-1e-9 and top-extra>=2.5 and net>0 else 'hold')])
    write('clearance-and-return.csv',['High projection','Ring thickness','Reversal loss','Other position error','Drag N','Free length','Float','Low tip gap','Boss gap','Low engagement','Net return N','Pickup screen N','End screen N','Dimensional sensitivity only'],rows)
    assert len(pulls)==65 and len(rows)==288
    assert abs(margin(0)-.5634)<1e-8 and abs(margin(3.2)-.909)<1e-8
    assert abs(margin(.7)-.639)<1e-8 and .00980665*50<margin(0)
    assert 3.2-2.65-.13-.1-.05>.2 and .4-.13-.1<.2
    print('Cases',len(rows),len(options),'Max per coil',(.0025*1000-(ma0+100)/1e3)*3.75/2)
    print('I80,20 nominal',11.32/wire(62.6,80,1.05),12/62.6)
    print('2.5 test 0.7',margin(.7),'floor',margin(0),margin(3.2))
if __name__=='__main__':scenario()
