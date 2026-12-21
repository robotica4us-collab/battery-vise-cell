"""Rev D packaging study for a five volt backup supply. No released interfaces.
Use python packaging_check.py to regenerate the STEP files and clearance CSV.
"""
from pathlib import Path
from itertools import combinations
import sys,csv,json,math
out=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(out/'source'/'reference'))
from cartridge import stages, moving, rr
from revb import cq, roundbox, box, bore, as_one, bounds, vpin
for d in (out/'cad',out/'analysis') :d.mkdir(exist_ok=True)
def main():
    parts=stages()
    nom=[k for k in parts if parts[k][1]!='vise']
    new=[]
    def put(k,s,g,c):
        parts[k]=(as_one(s),g,c)
        new.append(k)
    # Eaton maximum body dimensions. All terminations, mounts and circuits
    # still require detailing. Board heights are space allocations only.
    for side,p in enumerate((-11,11),1):
        put(f'E0{side}_Eaton_60F_body_max',bore(-66,p,9.25,18.,60.),'caps','2878AC')
    put('E03_logic_board_space',roundbox(-84,-48,63.,64.6,-24.,24.,7),'pcb','328773')
    put('E04_THN_15_4811WI_body',box(-82.7,-57.3,64.6,74.5,-12.7,12.7),'reg','CF812B')
    put('E05_backup_IC_and_passives_space',roundbox(-82.,-50.,64.6,73.,14.,22.,2.),'passives','78B5A4')
    put('E06_motor_gate_space',roundbox(49.,83.,48.,60.,-22.,22.,5),'motorpcb','985E9D')
    # Reserve a separate pilot. Tool volume is separate and deliberately
    # crosses existing walls. This is not a detail design or machine feature.
    pilot=rr(27.,26.,12.,14.,37.,56.,2.)
    nominal={k:bounds(v[0]) for k,v in parts.items()}
    sh=lambda key:parts[key][0]
    def screen(a,b):return any(a[i+1]<=b[i]+1e-6 or b[i+1]<=a[i]+1e-6 for i in (0,2,4))
    def check(a,b):
        if screen(nominal[a],nominal[b]):return 0.
        return abs(sh(a).intersect(sh(b)).Volume())
    pairs=[(i,j) for i in new for j in nom]+list(combinations(new,2))
    clashes=[(i,j,check(i,j)) for i,j in pairs]
    peaks=max(x[2] for x in clashes)
    print('CAD local pairs',len(pairs),'largest interference mm3',peaks,flush=True)
    if peaks>1.e-5: print([row for row in clashes if row[2]>1e-5]);raise ValueError()
    rows=[]
    for k in new:
        gaps=sorted((sh(k).distance(sh(n)),n) for n in nom)
        print(k,gaps[0],flush=True)
        rows.append([k,*nominal[k],gaps[0][1],round(gaps[0][0],4)])
    with open(out/'analysis'/'body_clearances.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['Proxy','Xmin','Xmax','Ymin','Ymax','Zmin','Zmax','Closest Rev C body','Gap mm']);w.writerows(rows)
    with open(out/'analysis'/'body_intersections.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['Body A','Body B','Overlap mm3']);w.writerows(clashes)
    # Validate pilot reservation separately. Collisions in H01C and P01 mean
    # that a future DFM change would be required before any material release.
    hits={}
    for k in nom+new:
        if not screen(bounds(pilot),nominal[k]):
            v=abs(pilot.intersect(sh(k)).Volume())
            if v>1.e-5:hits[k]=round(v,6)
    print('PILOT intentionally intersects',hits,flush=True)
    assert set(hits)=={'H01C_receiver_body','P01_cartridge'}
    gaps={k:round(pilot.distance(sh(k)),4) for k in ('REF_contact_face_seal','SPACE_isolation_electronics','SPACE_protected_pack_148x67x30','SPACE_collar_fixed')}
    pilotdata={'status':'Overlay only. Two known conflicts. No cuts applied.','bounds_mm':bounds(pilot),'intersection_mm3':hits,'nearby_mm':gaps,'ideal_min_bore_web_mm':round(math.hypot(21,37)-39,4)}
    (out/'analysis'/'pilot_study.json').write_text(json.dumps(pilotdata,indent=2)+'\n')
    fixed=[k for k in nom if parts[k][1] not in moving]
    parts['TEST_Pilot_reservation_requires_redesign']=(pilot,'pilot','E5B852')
    def export(name,keys):
        ass=cq.Assembly(name=name)
        for k in keys:
            s,g,co=parts[k]
            ass.add(s,name=k,color=cq.Color(*[int(co[i:i+2],16)/255 for i in (0,2,4)]))
        path=out/'cad'/(name+'.step')
        ass.export(str(path))
        t=cq.importers.importStep(str(path)).val()
        assert len(t.Solids())==len(keys) and t.isValid() and abs(t.Volume()-sum(sh(k).Volume() for k in keys))<.05
        print(name,len(keys),'STEP ok',flush=True)
    export('DX6-Logic-Fit-D',fixed+new)
    export('Electronics-envelopes-only',new)
    export('Pilot-study-overlap-only',['TEST_Pilot_reservation_requires_redesign'])
    if '--mesh' in sys.argv:
        mesh=[]
        for k,(s,g,c) in parts.items():
            if g=='vise':continue
            v,t=s.tessellate(.030,.15)
            mesh.append(dict(name=k,group=g,col=c,xyz=[[round(float(i),4) for i in p] for p in v],tri=t))
        (out/'analysis'/'render_mesh.json').write_text(json.dumps(mesh,separators=(',',':')))
if __name__=='__main__':main()
