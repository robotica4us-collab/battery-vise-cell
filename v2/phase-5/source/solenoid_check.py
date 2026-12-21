"""Catalog body overlay. Replaces placeholders only in this isolated space study."""
from latch import *
def screen():
    data=buildE()
    rows=[]
    for i,(x,y) in enumerate(bolts,1):
        # NSF SDT1020L pull, Rev 02/25. Body 10 x 20 plus 10 projected,
        # energized drawing. Direct axial alignment of tip at Z 43.6.
        # No spring, clevis, wiring or tip change included.
        sol=hole(x,y,5.,13.6,33.6)
        test=add(sol,hole(x,y,2.,33.6,43.6))
        for name,(s,g,c) in data.items():
            if g in ('housingbolt','bolt','vise'):continue
            if any(bounds(test)[k+1]<=bounds(s)[k] or bounds(s)[k+1]<=bounds(test)[k] for k in (0,2,4)):continue
            v=abs(test.intersect(s).Volume())
            if v>1.e-5:rows.append([i,name,round(v,6)])
    print(rows)
    assert not rows,rows
    for i,(x,y) in enumerate(bolts,1):
        test=add(hole(x,y,5.,13.6,33.6),hole(x,y,2.,33.6,43.6))
        distances=sorted((round(test.distance(s),6),name) for name,(s,g,c) in data.items()
                         if g not in ('housingbolt','bolt','vise','slide'))
        rows.append([i,distances[0][1],distances[0][0],0])
        print('Catalog envelope to nearest body',i,distances[:4])
    print('Recheck first attempt against original mounting bolts')
    for i,x in enumerate((-32.5,32.5),1):
        cyl=hole(x,51.,5,13.6,33.6)
        key='M4_mount_04' if i==1 else 'M4_mount_01'
        hit=abs(cyl.intersect(data[key][0]).Volume())
        assert hit>37.
        rows.append([i,key,0,round(hit,6)])
    with (out/'analysis'/'direct_fit.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['Position','Body','Revised nearest mm excluding slide','Rejected prior intersection mm3']);w.writerows(rows)
if __name__=='__main__':screen()
