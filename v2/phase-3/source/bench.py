"""Inert print aids. No live battery or machine use."""
from cartridge import *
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
    # A 6 mm thick desk stand with integral guide simulators. This is a geometry
    # test. The two turning locks and contact hardware are deliberately absent.
    plate=rr(0,57.875,204.,112.75,38.,44.,6.)
    for x,y in guides:
        plate=add(plate,hole(x,y,3.995,43.,57.5),cq.Solid.makeCone(3.995,2.5,1.5,(x,y,57.5),Z))
    plate=cut(plate,mouth(37.,46.),sealpad(42.5,45.),*[hole(x,y,7.035,37.,46.) for x,y in locks])
    tray=shellC()
    module=box(-74,74,40.5,107.5,49.5,79.5)
    assert abs(plate.intersect(tray).Volume())<1e-5 and abs(module.intersect(tray).Volume())<1e-5
    data={}
    for lab,solid,base in [('Desk-dock',plate,38.),('Trial-shell',tray,44.),('Module-block',module,49.5),('Trial-lid',lidPlate(),83.)]:
        v=as_one(solid).translate((0,0,-base))
        path=D/'fit'/(lab+'-mm.stl')
        v.exportStl(str(path),tolerance=.025,angularTolerance=.10,relative=False)
        n,b=mesh_check(path)
        data[lab]={'triangles':n,'bounds_mm':b,'opposed_edges_verified':True}
    (D/'checks'/'print.json').write_text(json.dumps(data,indent=2)+'\n')
    # Estimate the lower mass budget for a gravity/peel screen, excluding leads,
    # inserts, elastomers and electronics. Knob mass at its axis from IMAO.
    pieces=[('P01',tray.Volume()*2.7e-6,tray.Center().y),('P02',lidPlate().Volume()*2.7e-6,lidPlate().Center().y),('Block',1.1*.45359237,74.),('Two knobs',.080,locks[0][1])]
    mass=sum(v[1] for v in pieces)
    cg=sum(k*y for n,k,y in pieces)/mass
    F=mass*9.80665
    available=2*60*(locks[0][1]-3.5)
    arm=cg-3.5
    r=dict(subset_kg_mm=pieces,subtotal_kg=mass,centroid_y_mm=cg,moment_1g_Nmm=F*arm,nominal_cam_moment_Nmm=available,illustrative_3g_Nmm=3*F*arm,ideal_ratio=available/(F*arm),note='Rear edge pivot, 1g and 3g net uplift examples only. No safety factor, vibration, tolerance, gasket reaction or proof load included.')
    (D/'checks'/'retention.json').write_text(json.dumps(r,indent=2)+'\n')
    print(r)
if __name__=='__main__':trial()
