"""Inert fit strip, intentionally separate from machine geometry. No powered use."""
from latch import *
import struct
from collections import Counter
def mesh_check(path):
    data=path.read_bytes()
    n=struct.unpack_from('<I',data,80)[0]
    assert len(data)==84+n*50
    rows=[data[i:i+50] for i in range(84,len(data),50)]
    valid=[r for r in rows if len(set(struct.iter_unpack('<3f',r[12:48])))==3]
    if n!=len(valid):
        # Some Open CASCADE triangles collapse when converted to 32-bit STL.
        # Discard only coincident vertex pairs and verify all remaining edges.
        n=len(valid)
        data=data[:80]+struct.pack('<I',n)+b''.join(valid)
        path.write_bytes(data)
    edges=Counter()
    xyz=[[],[],[]]
    for i in range(n):
        row=struct.unpack_from('<12fH',data,84+i*50)
        a,b,c=row[3:6],row[6:9],row[9:12]
        for point in (a,b,c):
            for k,m in enumerate(point):xyz[k].append(m)
        assert a!=b and b!=c and a!=c
        for pair in ((a,b),(b,c),(c,a)):edges[pair]+=1
    assert all(v==1 and edges[b,a]==1 for (a,b),v in edges.items())
    return n, [round(t,5) for vals in xyz for t in (min(vals),max(vals))]
def trial():
    # Tool-free, removable simulation pins. No working sensors, spring or electrical terminals.
    base=rr(0,54.,204.,36.,34.,44.,4.)
    beam=rr(0,54.,174.,18.,60.,68.,3.)
    for x,y in studs:
        base=cut(base,hole(x,y,6.15,37.8,46),hole(x,y,4.98,32,39.))
        beam=add(beam,rr(x,y,12.,17.,51.8,62.,2.))
        beam=cut(beam,hole(x,y,2.62,50,69))
    for x,y in rails:base=cut(base,hole(x,y,2.6,31,46))
    for x,y in bolts:base=cut(base,hole(x,y,2.2,31,46))
    def pin(x,y,a,b,sh,post):
        return add(hole(x,y,5,a,b),hole(x,y,3,b,sh),hole(x,y,2.46,sh,post))
    def st(x,y):
        return cut(pin(x,y,38.8,43.8,51.8,72.0),cq.Solid.makeCylinder(1.05,8,(x-4,y,69.10),X))
    def gu(x,y):
        return cut(add(hole(x,y,5,48.15,53.15),hole(x,y,3,44,48.15),hole(x,y,2.45,30.,44.)),
                   cq.Solid.makeCylinder(1.05,8,(x-4,y,32.9),X))
    def key(x,y):return add(hole(x,y,4.5,31,34),hole(x,y,2,34.,46.8))
    def follow(x,y):return add(hole(x,y,7.,31,34),hole(x,y,4.75,34.,46.50))
    bar=slideplate()
    parts=[('A-Base',base,False,1),('B-Top',beam,True,1),('C-Slide',bar,False,1),
           ('D-Stud',st(0,0),False,2),('E-Guide',gu(0,0),True,2),
           ('F-Block',key(0,0),False,2),('G-Missing-stud',follow(0,0),False,2)]
    log=[]
    for tag,b,flip,qty in parts:
        if flip:b=b.rotate((0,0,0),(1,0,0),180)
        box0=b.BoundingBox()
        v=as_one(b).translate((-box0.center.x,-box0.center.y,-box0.zmin))
        path=out/'fit'/(tag+'-mm.stl')
        v.exportStl(str(path),tolerance=.02,angularTolerance=.1,relative=False)
        triangles,B=mesh_check(path)
        log.append([tag,qty,triangles]+B)
    with (out/'analysis'/'print_strip.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['Name','Copies','Triangles','Xmin','Xmax','Ymin','Ymax','Zmin','Zmax']);w.writerows(log)
    aa=[base,*[gu(*k) for k in rails]]
    ab=[beam,*[st(*k) for k in studs]]
    # Temporary 1.75 mm filament keepers only for this inert hand model.
    for x,y in studs:ab.append(cq.Solid.makeCylinder(.875,12.,(x-6,y,69.1),X))
    for x,y in rails:aa.append(cq.Solid.makeCylinder(.875,12.,(x-6,y,32.9),X))
    scenes=[aa+ab+[bar]+[key(*k) for k in bolts],
            aa+ab+[bar.translate((slide,0,0))],
            aa+[p.translate((0,0,14)) for p in ab]+[bar.translate((slide,0,0))]+[follow(*k) for k in studs]]
    for loc in scenes:
        for a,b in combinations(loc,2):
            assert abs(a.intersect(b).Volume())<1e-5
    for xy in studs:
        assert follow(*xy).intersect(bar.translate((8.,0,0))).Volume()>0.01
    print('Fit strip',len(log),'meshes,',sum(i[1] for i in log),'pieces with both fault pins. Three scenes clear.')
if __name__=='__main__':trial()
