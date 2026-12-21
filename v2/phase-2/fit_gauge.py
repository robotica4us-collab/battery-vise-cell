"""Make a stationary clearance gauge from H01. Never use for workholding."""
from dx6_phase2 import *
from collections import Counter
import struct
def gauge():
    # Copy the mounting features exactly, then simplify the front face for printing.
    section=body().intersect(box(-110,110,-35,8.5,-48,48))
    # Loose sight hole, not a socket. Both M6 sight holes show a nominal 6 mm circle.
    section=add(section,bore(0,0,40.0,P.rear,8.5))
    section=cut(section,bore(0,0,11.5,0,11),*[vpin(q*P.adjust_x,P.adjust_y,3.,-14,38) for q in sides])
    # A shallow engraved legend from the vise side, away from the bearing surfaces.
    text=cq.Workplane('XZ',origin=(0,P.rear+.70,24)).text('FIT ONLY',8,1.2,font='Liberation Sans',kind='bold',combine=False)
    section=cut(section,*text.solids().vals())
    return as_one(section)
def mesh_check(path):
    data=path.read_bytes()
    n=struct.unpack_from('<I',data,80)[0]
    assert len(data)==84+n*50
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
def make_gauge():
    where=root/'fit-gauge';where.mkdir(exist_ok=True)
    u=gauge()
    path=where/'DX6-Fit-Gauge.step'
    u.exportStep(str(path))
    read=cq.importers.importStep(str(path)).val()
    assert read.isValid() and len(read.Solids())==1 and abs(read.Volume()-u.Volume())<.01
    v=u.rotate((0,0,0),(1,0,0),-90).translate((0,0,8.5))
    stl=where/'DX6-Fit-Gauge-mm.stl'
    v.exportStl(str(stl),tolerance=.035,angularTolerance=.09,relative=False)
    N,meshbox=mesh_check(stl)
    tests={label:abs(u.intersect(ref).Volume()) for label,ref in vise_refs()}
    assert max(tests.values())<1e-5
    jaw=dict(vise_refs())['Moving_jaw_limit']
    data=dict(intended_use='Stationary interference screen only. No loading, motion, clamping or cutting.',
      model_bounds_mm=bounds(u),print_bounds_mm=meshbox,solid_volume_cm3=round(v.Volume()/1000,3),
      stl_triangles=N,oriented_edge_pairs_verified=True,readback='Valid STEP, one solid',
      interference_mm3=tests,carrier_gap_mm=round(u.distance(jaw),4))
    print(data)
    (root/'checks/gauge.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':make_gauge()
