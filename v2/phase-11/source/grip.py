"""Rev K, cold packaging model, not production. Pass original Radio_gripper_revA2_assembly.step."""
from pathlib import Path
import sys,math,re,csv,hashlib,json
import cadquery as cq
import numpy as np
from itertools import combinations
out=Path(__file__).resolve().parents[1]
file=Path(sys.argv[1])
data=file.read_bytes()
assert hashlib.sha1(b'blob %d\0'%len(data)+data).hexdigest()=='d907bc73e5d8a1801d2827331f35e7878ba8e7ee'
items=re.findall("= PRODUCT\\('([^']+)'",data.decode())[:-1]
shape=cq.importers.importStep(str(file)).val()
assert shape.isValid() and len(items)==len(list(shape))==99
parts=dict(zip(items,shape,strict=True))
def output(name,h,rows):
    with (out/'analysis'/(name+'.csv')).open('w',newline='') as f:csv.writer(f).writerows([h,*rows])
def sign(n):
    if n.startswith(('G5_','G6_','G7_','G8_','G9_')):return -1 if n.endswith('second') else 1
    if n.startswith('buy_gA'):return 1
    if n.startswith('buy_gB'):return -1
    return 0
def fingers(n):return n.startswith(('G6_','G7_','G9_')) or n[6:].startswith(('plg','rsc','fsc','thr')) and sign(n)!=0
def pose(a,x,inner=False):
    return {n:q.translate((sign(n)*(x-12*int(fingers(n) and inner)),0,0)) if sign(n) else q for n,q in a.items()}
def xgear(r,x,w,z,bore=0):
    a=cq.Solid.makeCylinder(r,w,(x,0,z),(1,0,0))
    if bore:a=a.cut(cq.Solid.makeCylinder(bore,w+1,(x-.5,0,z),(1,0,0)))
    return a
def design():
    global triminfo
    new=dict(parts)
    for n,q in parts.items():
        if n.startswith('G6_'):
            a,b=q.Solids();assert a.distance(b)<1e-6
            unified=a.fuse(b).clean()
            assert len(unified.Solids())==1 and unified.isValid()
            tool=cq.Workplane("XY",origin=(0,0,-27.0)).polyline([(71.5,10.0),(100,10.0),(100,30),(51.5,30)]).close().extrude(9).val()
            if sign(n)<0:tool=tool.rotate((0,0,0),(0,0,1),180)
            mod=unified.cut(tool).clean()
            assert mod.isValid() and len(mod.Solids())==1
            assert mod.Volume()<q.Volume()
            triminfo=[q.Volume(),mod.Volume()]
            new[n]=mod.Solids()[0]
    # Boundaries at pitch diameters. Supplier controls actual teeth and blank.
    hub=new.pop('G12_gear_hub_6061')
    driver=xgear(24,-51.9,6.2,47,5)
    for a in [0,2*math.pi/3,4*math.pi/3]:
        driver=driver.cut(cq.Solid.makeCylinder(1.7,9,(-53,12.15*math.cos(a),47+12.15*math.sin(a)),(1,0,0)))
    driver=driver.fuse(hub).clean()
    assert driver.isValid() and len(driver.Solids())==1
    new['Supplier_48T_integral_hub_pitch_space']=driver.Solids()[0]
    new['Supplier_33T_pitch_space']=xgear(16.5,-51.9,6.2,6.5,3.).Solids()[0]
    return new
def measure(d):
    meshes={}
    for n,q in d.items():
        vs,tri=q.tessellate(.012,.06)
        meshes[n]=np.array([(a.x,a.y) for a in vs]+[(b.X,b.Y) for b in q.Vertices()])
    return meshes
def radial(gr,x,inner):
    return max((float(np.sqrt(np.max((vec[:,0]+sign(n)*(x-12*int(fingers(n) and inner)))**2+vec[:,1]**2))),n) for n,vec in gr.items())
def colors(n):
    if n.startswith('G6'):return 'CA8127'
    if n.startswith('Supplier'):return 'B6743A'
    if n.startswith('G1_'):return '8DAFC3'
    if n.startswith('G5_'):return '426984'
    if n.startswith('G3_'):return '197D79'
    if n.startswith('G2_'):return '28637E'
    if n.startswith(('G7','G9','G4')):return '496476'
    if 'pack' in n:return '58A793'
    return '8599A7' if n.startswith('buy_') else 'AA7A4E'
def scene(d):
    arr=[]
    for n,s in d.items():
        v,t=s.tessellate(.045,.22)
        g='fixed' if not sign(n) else 'A' if sign(n)>0 else 'B'
        if n.startswith('G6'):g='finger'+g
        if n.startswith(('G2_','G3_','buy_gcs','buy_gws')):g='lid'
        arr.append(dict(name=n,group=g,col=colors(n),xyz=[[round(a,4) for a in p] for p in v],tri=t))
    (out.parent/'gripK.json').write_text(json.dumps(arr,separators=(',',':')))
def screen(d):
    test=[];results=[]
    def step(key,model):
        asm=cq.Assembly(name='K_'+key)
        for k,q in model.items():asm.add(q,name=k,color=cq.Color(*[int(colors(k)[i:i+2],16)/255 for i in (0,2,4)]))
        file=out/'cad'/(key+'.step');asm.export(str(file))
        imp=cq.importers.importStep(str(file)).val()
        assert imp.isValid() and len(imp.Solids())==sum(len(s.Solids()) for s in model.values())
        total=sum(s.Volume() for s in model.values())
        assert abs(imp.Volume()-total)<max(.001,total*2.e-5),(imp.Volume(),total)
        results.append([key,len(imp.Solids()),round(total,3),round(imp.Volume(),3)])
    distances={}
    for key,s in d.items():
        b=s.BoundingBox()
        distances[key]=(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)
    assert len([k for k in d if fingers(k)])==16,[k for k in d if fingers(k)]
    relevant=[];thread=[]
    for a,b in combinations(d,2):
        if sign(a)==sign(b) and not (sign(a) and fingers(a)!=fingers(b)):continue
        if (a.startswith('G11') and b.startswith('G8')) or (b.startswith('G11') and a.startswith('G8')):thread.append([a,b]);continue
        aa=distances[a];bb=distances[b]
        if all(aa[i+1]>bb[i]+1e-5 and bb[i+1]>aa[i]+1e-5 for i in (2,4)):relevant.append((a,b))
    assert len(thread)==2
    cache={};hits=[];fasteners=[]
    gearcheck=[]
    for gear in (n for n in d if n.startswith('Supplier')):
        for n,v in d.items():
            if gear==n or n.startswith('Supplier') or sign(n):continue
            a,b=distances[gear],distances[n]
            if any(a[j+1]<b[j] or b[j+1]<a[j] for j in (0,2,4)):continue
            val=round(abs(v.intersect(d[gear]).Volume()),6)
            print('gear',gear,n,val)
            gearcheck.append([gear,n,val])
    output('gear-pitch-spaces',['Pitch cylinder','Other fixed object','Overlap mm3'],gearcheck)
    park=-10.25+2*48/33*.30
    for small in [False,True]:
        for x in [-10.25,park,-5.,0.,5.,9.75,50.8-(43.5 if small else 55.5)]:
            high=0.;checks=0
            for a,b in relevant:
                dx=round(x*(sign(a)-sign(b))-12*small*(sign(a)*int(fingers(a))-sign(b)*int(fingers(b))),7)
                key=(a,b,dx)
                aa=distances[a];bb=distances[b]
                if aa[1]+dx<=bb[0]+1.e-5 or bb[1]<=aa[0]+dx+1.e-5:continue
                checks+=1
                if key not in cache:cache[key]=round(abs(d[a].translate((dx,0,0)).intersect(d[b]).Volume()),6)
                vol=cache[key]
                if a.startswith('G5_') and b.startswith(('buy_gAfsc','buy_gBfsc')) and sign(a)==sign(b):
                    # M5 nominal OD is drawn entering a 4.2 tap drill. Do not silently discard it.
                    assert 26.43<vol<26.46,(a,b,vol)
                    fasteners.append(['inner' if small else 'outer',round(x,4),a,b,vol])
                    continue
                high=max(high,vol)
                if vol>1.e-4:hits.append([small,x,a,b,vol])
            test.append(['inner' if small else 'outer',round(x,5),round(2*((43.5 if small else 55.5)+x),4),checks,high])
            print('pose',test[-1],hits[-2:],flush=True)
    output('motion',['Mount','Per slide from center mm','Opening mm','Bounding candidates','Maximum overlap mm3'],test)
    assert len(fasteners)==56
    output('thread-proxies',['Mount','Slide','Tap drill','Screw','Expected overlap mm3'],fasteners)
    assert not hits,hits[:4]
    step('K01-parked',pose(d,park))
    step('K02-four-inch',pose(d,-4.7))
    step('K03-finger',{'G6K':d['G6_finger_7075_make_2']})
    output('step-check',['File','Solids','Source volume','Read volume'],results)
def main():
    k=design()
    print('trim',triminfo,'counts',len(k),flush=True)
    old=measure(parts);new=measure(k)
    rows=[]
    for mode,pts in [('A2',old),('K',new)]:
        for sm in [False,True]:
            for turns in [0,.10,.15,.20,.25,.30,.35,.40,.45,.5,.6,1.2,3.6,6.70,6.875]:
                x=-10.25+turns*2*48/33
                r,n=radial(pts,x,sm)
                rows.append([mode,'inner' if sm else 'outer',turns,round(x,5),round(2*((43.5 if sm else 55.5)+x),4),round(r,4),round(2*r,4),round(63.5-r,4),n])
                if turns in (.30,.45):print(rows[-1],flush=True)
    output('park',['Revision','Finger mount','Motor turns from stop','Slide X','Opening mm','Sampled radius mm','Swept diameter mm','Radial margin to 127 mm','Limiting body'],rows)
    scene(k)
    screen(k)
if __name__=='__main__':main()
