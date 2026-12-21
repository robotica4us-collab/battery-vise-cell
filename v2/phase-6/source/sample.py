"""Phase F. Dry inspection aid and side-probe packaging only, dimensions in mm."""
from mesh_check import *
results=[]
def step(key,data):
    parts=[]
    asm=cq.Assembly(name=key)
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
def fixture():
    # Single printed block. Flat head seat, 90-degree V, two pairs of strap holes.
    b=rr(0,28,24,56,0,3,2)
    b=add(b,box(-10,10,1,37,2,7.5),box(-8,8,51,54,2,7))
    a=5.5-2*math.sqrt(2)
    notch=cq.Workplane('XZ',origin=(0,37.01,0)).polyline([(-6,a+6),(6,a+6),(0,a)]).close().extrude(37.2).val()
    b=cut(b,notch,*[box(x-.95,x+.95,y-2,y+2,-1,10) for x in [-7,7] for y in [16,31]])
    parts={'V_saddle':(b,'test','217C7E'),'Head_sample':(stud(0,46,16,-1),'testhead','F3AD42'),
     'Barrel':(bore(0,5.5,2,10.35,39.55),'sample','A4B8C9'),
     'Sensor_end':(bore(0,5.5,2,39.55,40.55),'sample','D4653F'),
     'Lead_start':(bore(0,5.5,1.25,-6,10.35),'sample','364662')}
    for (name,(s,*_)), (key,(q,*_)) in combinations(parts.items(),2):
        assert s.intersect(q).Volume()<1.e-6,(name,key)
    assert abs(parts['Head_sample'][0].distance(parts['Sensor_end'][0])-.45)<1.e-5
    step('F01-sensor-saddle',{'V_saddle':parts['V_saddle']})
    step('F02-dry-sample',parts)
    path=out/'fit'/'F01-sensor-saddle-mm.stl'
    b.exportStl(str(path),tolerance=.01,angularTolerance=.09)
    stats=mesh_check(path)
    print('Mesh checked',stats,flush=True)
    (out/'analysis'/'saddle_mesh.json').write_text(json.dumps(dict(triangles=stats[0],limits_mm=stats[1]),indent=2))
    return parts
def study():
    d=buildE()
    body=d['H01E_receiver'][0]
    solids={k:v for k,v in d.items() if v[1] in {'stud','bolt','rail','slide','follower','housingbolt','well'}}
    rows=[];holes=[]
    for i,(x,y) in enumerate(studs,1):
        # Closure target 0.45 only valid on tighter, measured guides.
        # No claim of manufacturability, sealing, bending or cable passage.
        nose=y-5-.45
        b=bore(x,41.30,2,nose-30.2,nose)
        drill=bore(x,41.30,2.05,1.40,nose)
        old=body.intersect(b).Volume()
        others=[(v[0].intersect(drill).Volume(),k) for k,v in d.items() if k!='H01E_receiver' and v[0].BoundingBox().zmax>39]
        nearest=max(others)
        print('Study',x,old,nearest,flush=True)
        clear=b.distance(d['L02_stud_'+str(i)][0])
        assert abs(clear-.45)<.0001
        holes.append(drill)
        solids['Sensor_'+str(i)]=(b,'sens','448ACC')
        solids['Wire_start_'+str(i)]=(bore(x,41.30,1.25,3.,nose-30.2),'lead','253A58')
        rows.append([x,41.30,round(nose-30.2,2),nose,round(clear,4),round(old,4),round(nearest[0],4),nearest[1] if nearest[0]>1e-6 else 'none'])
    with (out/'analysis'/'side_probe.csv').open('w') as f:
        csv.writer(f).writerows([['X mm','Z mm','start Y','end Y','Gap mm','Rev E body clash mm3','Max other bore clash mm3','Object'],*rows])
    assert all(r[6]<1.e-5 for r in rows)
    a=cut(body,*holes)
    # For inspection export only a local section so it cannot be mistaken for a machine housing.
    section=as_one(a.intersect(box(69,94,1.5,64,35,44.5)))
    cutaway={'Section_only':(section,'detail','718FA5')}
    cutaway.update({k:v for k,v in solids.items() if k in ['Sensor_2','Wire_start_2','L02_stud_2','SPACE_follower_2']})
    for (n,(s,*_)), (k,(q,*_)) in combinations(cutaway.items(),2):
        assert s.intersect(q).Volume()<1e-6,(n,k)
    step('F03-receiver-section-only',cutaway)
    step('F04-paired-probes-layout',solids)
    return solids
if __name__=='__main__':
    samples=fixture(); paired=study();mesh({**samples,**paired})
    with (out/'analysis'/'cad_import.csv').open('w') as f:csv.writer(f).writerows([['File','Solids','Original mm3','Reimport mm3'],*results])
    print(results)
