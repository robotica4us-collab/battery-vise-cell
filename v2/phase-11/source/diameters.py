"""Screen outer gear disks against surrounding parts except their mating gear."""
import sys
from grip import parts,xgear,output,sign
from itertools import chain
rows=[]
for title,z,r,bore,skip in [('Driver',47,25,5,'G12'),('Pinion',6.5,17.5,3,'G11')]:
    disk=xgear(r,-51.9,6.2,z,bore)
    for n,s in parts.items():
        if n.startswith(skip):continue
        q=s.BoundingBox()
        if q.xmin-10*abs(sign(n))>-45.7 or q.xmax+10*abs(sign(n))<-51.9 or q.zmin>z+r or q.zmax<z-r:continue
        for x in ([-10.25,-9.37727,-4.7,0,9.75] if sign(n) else [0]):
            a=s.translate((x*sign(n),0,0))
            val=round(abs(a.intersect(disk).Volume()),5)
            rows.append([title,n,x,val])
output('gear-clearance',['OD disk','Other component','Outer mount slide X','Nominal overlap mm3'],rows)
print(len(rows),[r for r in rows if r[-1]>.0001])
