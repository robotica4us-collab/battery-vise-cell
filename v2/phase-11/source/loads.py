"""Assumed efficiencies and loads. Not measured limits."""
import csv,math,itertools
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'analysis'
def save(name,h,a):
    with (root/name).open('w',newline='') as f:csv.writer(f).writerows([h,*a])
t=[];mu=[]
for e in [.2,.25,.3,.35,.4,.45,.5]:
    norm=106*4.44822161526
    ideal=norm*.002/math.pi
    screw=ideal/e
    joint=screw*48/33/.90
    force=1.2*.9*33/48*e*math.pi/.002
    t.append([e,.90,round(ideal,4),round(screw,4),round(joint,4),round(force,3),round(force/4.44822161526,3)])
for weight,g,sf in itertools.product([1,5,10],[1,1.5,2],[1,2,3]):
    mu.append([weight,g,sf,106,round(weight*g*sf/(2*106),5)])
save('torque.csv',['Screw efficiency','Gear efficiency','Ideal screw Nm','Actual screw Nm for 106 lbf','Joint Nm for 106 lbf','N per pad at 1.2 Nm','lbf per pad at 1.2 Nm'],t)
save('slip.csv',['Part weight lbf','Equivalent acceleration g incl gravity','Illustrative factor','Normal lbf per pad','Required mu at each pad'],mu)
print(t[1],t[-2],mu[-2])
assert 1.93<t[1][4]<1.95 and 1.07<t[-2][4]<1.09
