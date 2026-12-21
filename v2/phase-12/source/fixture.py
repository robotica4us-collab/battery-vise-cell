"""Rev L hand strip with the Rev J blind plate. Work from a copy."""
import sys, csv
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'phase-10'/'source'))
from module import *
from mesh_check import mesh_check
out=Path(__file__).resolve().parents[1]
(out/'cad').mkdir(exist_ok=True)
def archive(name,cols,rows):
    with (out/'records'/(name+'.csv')).open('w',newline='') as f:csv.writer(f).writerows([cols,*rows])
results=[]
def step(key,data):
    parts=[]
    asm=cq.Assembly(name="RevL-"+key)
    for k,(s,g,c) in data.items():
        s=as_one(s)
        parts.append(s)
        asm.add(s,name=k,color=cq.Color(*[int(c[i:i+2],16)/255 for i in (0,2,4)]))
    fn=out/'cad'/(key+'.step')
    asm.export(str(fn))
    imported=cq.importers.importStep(str(fn)).val()
    expected=sum(s.Volume() for s in parts)
    assert imported.isValid() and len(imported.Solids())==len(data)
    assert abs(imported.Volume()-expected)<max(.001,expected*1e-6), (key,expected,imported.Volume())
    results.append([key,len(parts),round(expected,4),round(imported.Volume(),4)])
def inert():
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
    def key(x,y):return add(hole(x,y,4.5,31,34),hole(x,y,2,34.,46.65))
    def follow(x,y):return add(hole(x,y,7.,31,34),hole(x,y,4.75,34.,46.50))
    bar=slideplate()
    # H reference leg held flat against right side of A. Lip is 5 mm long.
    stop=add(box(102.,107.,46.,62.,34.,52.),box(97.,103.,46.,62.,44.,52.))
    # Each J fits around an F shank. Manual pin displacement only. Two identical copies.
    def fork(x,y):
        t=rr(x,y-4.,10.8,17.,30.8,34.,1.1)
        return cut(t,hole(x,y,2.30,30,35),box(x-2.3,x+2.3,y,y+8,30,35))
    data={}
    def put(k,p,g,c):data[k]=(as_one(p),g,c)
    put('A',base,'base','658DA5');put('B',beam,'beam','25917D');put('C',bar,'plate','E9AC45')
    for i,(x,y) in enumerate(studs,1):
        put('D'+str(i),st(x,y),'head','314F68')
        put('Dtie'+str(i),cross(1,y,69.1,.875,x-6,x+6),'topkeeper','CAD9DE')
    for i,(x,y) in enumerate(rails,1):
        put('E'+str(i),gu(x,y),'rail','385772')
        put('Etie'+str(i),cross(1,y,32.9,.875,x-6,x+6),'lowkeeper','CAD9DE')
    for i,(x,y) in enumerate(bolts,1):
        put('F'+str(i),key(x,y),'lock'+str(i),'D04F35')
        put('J'+str(i),fork(x,y),'fork'+str(i),'42C4B4')
    put('H',stop,'gauge','0E9479')
    return data
def motion(d,x,down=(3.2,3.2),gauge=False,spacers=(False,False),lift=0):
    r={}
    for n,(p,g,c) in d.items():
        if g=='gauge' and not gauge:continue
        if g.startswith('fork') and not spacers[int(g[-1])-1]:continue
        dv=(x,0,0) if g=='plate' else (0,0,-down[int(g[-1])-1]) if g.startswith('lock') else (0,0,lift) if g in ['head','beam','topkeeper'] else (0,0,0)
        r[n]=(p.translate(dv),g,c)
    return r
def check():
    d=inert()
    # Compare to the digital master, with the STEP in the home coordinate frame.
    master=cq.importers.importStep(str(out.parent/'phase-10'/'cad'/'L01J_slide.step')).val()
    c=d['C'][0]
    assert abs(c.Volume()-master.Volume())<.01
    assert c.cut(master).Volume()<.001 and master.cut(c).Volume()<.001
    print('Master verified',c.Volume(),master.Volume())
    for x,y in bolts:
        probe=hole(x,y,1.,44.,47.14)
        assert abs(probe.intersect(c).Volume())<1.e-6
        roof=hole(x,y,1.,47.15,48.)
        assert abs(roof.intersect(c).Volume()-roof.Volume())<1.e-6
    
    log=[]
    for k,n,tag in [('A',1,'A-Base-RevH'),('C',1,'C-Blind-RevJ'),('F1',2,'F-Block-RevH'),('H',1,'H-Travel-stop'),('J1',2,'J-Pin-gauge')]:
        p=d[k][0]
        if k=='H':p=p.rotate((0,0,0),(1,0,0),90)
        b=p.BoundingBox()
        p=as_one(p.translate((-b.center.x,-b.center.y,-b.zmin)))
        path=out/'fixture'/(tag+'-mm.stl')
        p.exportStl(str(path),tolerance=.01,angularTolerance=.08,relative=False)
        tri,bb=mesh_check(path)
        log.append([k,n,tri,*bb])
        if k=='C':step(tag,{k:(p,'fixture','118C81')})
    archive('new_meshes',['ID','Copies','Triangles','Xmin','Xmax','Ymin','Ymax','Zmin','Zmax'],log)
    scenes=[
        ('Home',0,(0,0),False,(False,False),0),
        ('H seated',0,(0,0),True,(False,False),0),
        ('Left only down',0,(3.2,0),True,(True,False),0),
        ('Right only down',0,(0,3.2),True,(False,True),0),
        ('Both down',0,(3.2,3.2),True,(True,True),0),
        ('Against H',6.5,(3.2,3.2),True,(True,True),0),
        ('Left under plate',6.5,(2.65,3.2),True,(False,True),0),
        ('Both under plate',6.5,(2.65,2.65),True,(False,False),0),
        ('Open',11,(2.65,2.65),False,(False,False),0),
        ('Raised',11,(2.65,2.65),False,(False,False),15),
        ('Home again',0,(0,0),False,(False,False),0)]
    seen={};measures=[]
    for name,x,pins,h,j,lift in scenes:
        v=motion(d,x,pins,h,j,lift); values=[]
        for (n,(a,g,c)),(m,(b,t,rc)) in combinations(v.items(),2):
            key=(n,m,*(round(y,3) for y in (a.Center()-b.Center()).toTuple()))
            if key not in seen:seen[key]=clashing(a,b)
            values.append(seen[key])
            assert seen[key]<1e-5,(name,n,m,seen[key])
        measures.append([name,x,*pins,lift,len(v),len(values),max(values)])
        if name=='Against H':
            assert v['H'][0].distance(v['C'][0])<1e-5
            assert v['C'][0].translate((.1,0,0)).intersect(v['H'][0]).Volume()>.01
            for m in ['F1','F2']:assert abs(v[m][0].distance(v['C'][0])-.55)<1e-4
            step('L1-strip-with-gauges',v)
        if name=='Both under plate':
            for m in ['F1','F2']:assert v[m][0].distance(v['C'][0])<1e-5


    archive('dry_poses',['Pose','Plate mm','L down mm','R down mm','Lift mm','Parts','Pairs','Largest overlap mm3'],measures)
    archive('cad_import',['Name','Bodies','Before mm3','After mm3'],results)
    for p in (out/'fixture').glob('*.stl'):mesh_check(p)
    print(log,results)
if __name__=='__main__':check()
