"""Phase 7 relative packaging comparison. All lengths mm. No manufacturing dimensions."""
from latch import *
from pathlib import Path
import csv, json
def archive(name,cols,rows):
    with (out/'analysis'/(name+'.csv')).open('w') as f:csv.writer(f).writerows([cols,*rows])
def clashing(s,t):
    b,c=bounds(s),bounds(t)
    if any(b[i+1]<=c[i]+1e-7 or c[i+1]<=b[i]+1e-7 for i in (0,2,4)):return 0
    return round(abs(s.intersect(t).Volume()),6)
def collisions(p,parts):
    return {k:v for k,(s,g,c) in parts.items() if (v:=clashing(p,s))>1.e-5}
def buildF():
    d=buildE()
    for k in ('E01_60F','E02_60F'):del d[k]
    for i,z in enumerate((-11,11),1):d['Cell_'+str(i)]=(bore(-66,z,9.25,18.,78.50),'bank','3D789E')
    for k in ('E03_board','E04_converter','E05_passives'):
        b,g,c=d[k]
        d[k]=(b.translate((0,18.5,0)),g,c)
    d['Boost']=(box(-79,-63.76,95.,100.59,-7.62,7.62),'boost','F19B36')
    return d
def study():
    d=buildF()
    # Remove E's generic stop and sleeve volumes in all candidates.
    d={k:v for k,v in d.items() if v[1] not in ('bolt','housingbolt')}
    def actuator(x,tip):
        return add(hole(x,46.85,5,tip-30,tip-10),hole(x,46.85,2,tip-10,tip))
    rows=[]
    def test(label,x,p):
        hit=collisions(p,d)
        pocket=hit.pop('H01E_receiver',0.)
        rows.append([label,x,pocket,round(sum(hit.values()),5),' | '.join(hit) or 'none',json.dumps(hit)])
        return hit,pocket
    # One rigid bridge. Rectangular swept zone includes all intermediate translations.
    b=box(-51,51,43.85,49.85,39,42)
    sweep=box(-51,51,43.85,49.85,35.8,42)
    test('bridge high',0,b)
    test('bridge low',0,b.translate((0,0,-3.2)))
    test('bridge sweep',0,sweep)
    # A centered actuator reaches the underside when retracted. Position scan ignores couplings.
    for x in range(-48,49,4):test('single below bridge',x,actuator(x,35.8))
    for x,y in bolts:
        result=test('independent E catalog proxy',x,actuator(x,43.6))
        assert not result[0] and result[1]<.00001
    archive('bridge',['Candidate','Pull X mm','Interference with receiver mm3','Sum other intersections mm3','Affected excluding receiver','Breakdown mm3'],rows)
    # CAD motion review for the existing slide and 2 individually guided stops.
    d=buildF()
    checks=[]
    for i,(x,y) in enumerate(bolts,1):
        pin=d['SPACE_blocking_pin_'+str(i)][0]
        tube=d['SPACE_blocker_body_'+str(i)][0]
        for z in [0.,-2.8,-3.2]:
            moved=pin.translate((0,0,z))
            skip={'slide','bolt'}
            hits=collisions(moved,{k:v for k,v in d.items() if v[1] not in skip})
            assert not hits,hits
            checks.append([i,z,round(moved.distance(tube),4),'none'])
    archive('pin_clearance',['Pin','Z motion mm','Radial gap to proxy sleeve mm','Other interference excluding slide'],checks)
    # Rejected comparison colors are used in the separate concept view.
    views={'Bridge':(b,'bridge','DA7037'),'Single':(add(actuator(0,35.8),hole(0,46.85,2.,35.7,39.)),'single','B32C20')}
    for i,(x,y) in enumerate(bolts,1):
        views['Post'+str(i)]=(hole(x,y,2.,42,46.8),'post','A93631')
    for k in ('L01_slide','REF_joint','H03_drive_hub'):
        views[k]=d[k]
    for k,(s,g,c) in d.items():
        if g=='motor_mount' and k.startswith('M4_mount'):views[k]=(s,g,c)
    mesh(views);(out.parent/'mesh.json').replace(out.parent/'bridge.json')
    print(rows[:3],rows[15],rows[-2:])
if __name__=='__main__':study()
