"""Offline tests for the nominal solid model. Nothing connects to a machine."""
from latch import *
from functools import lru_cache
from math import sqrt,hypot
res=out/'analysis'
def save(name,fields,rows):
    with (res/name).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(fields.split('|'));w.writerows(rows)
def check():
    d=buildE()
    names=list(d); assert len(names)==106
    s={k:v[0] for k,v in d.items()}; g={k:v[1] for k,v in d.items()}; ext={k:bounds(t) for k,t in s.items()}
    G=[k for k in names if g[k]!='vise']; V=[k for k in names if g[k]=='vise']
    assert len(G)==98 and len(V)==8
    @lru_cache(None)
    def diff(a,b,dx,dy,dz):
        A=ext[a];B=ext[b]
        for i,x in zip((0,2,4),(dx,dy,dz)):
            if A[i+1]+x<=B[i]+1e-6 or B[i+1]<=A[i]+x+1e-6:return None
        return abs(s[a].translate((dx,dy,dz)).intersect(s[b]).Volume())
    issues=[];results=[]
    def scan(label,x,z,rev,base=False):
        n=0;b=0;high=0.;pos={k:displacement(g[k],x,z,rev) for k in names}
        for a,t in combinations(names,2):
            if g[a]==g[t]=='vise' or (not base and pos[a]==pos[t]):continue
            n+=1
            move=[round(i-j,6) for i,j in zip(pos[a],pos[t])]
            v=diff(a,t,*move)
            if v is None:continue
            b+=1;high=max(high,v)
            if v>1e-5:issues.append([label,a,t,v])
        results.append([label,x,z,rev,n,b,round(high,7)])
        print(results[-1],issues[-2:],flush=True)
    scan('Seated',0,0,0,True)
    for r in [1.,2.8,3.2]:scan('Pin withdrawal',0,0,r)
    for j in range(1,23):scan('Translation',j*.5,0.,3.2)
    for z in [.1,.2,.5,1,2,3,4,5,6,7,7.7,8,9,10,12,15,20,25,40,60,80]:
        scan('Vertical exchange',11,z,3.2)
    save('pose_checks.csv','Stage|Slide mm|Lift mm|Pin drop mm|Pairs screened|Box candidates|Max intersection mm3',results)
    if issues:raise ValueError(issues[:8])
    # Test intentional interference to see whether absent studs or a retained pin block motion.
    hits=[]
    def expect(test,side,k,x,z,min_v=0,negative=False):
        v=diff(k,'L01_slide',-x,0,z) or 0.
        ok=(v<1e-5 if negative else v>min_v)
        hits.append([test,side,k,x,z,round(v,6),'clear' if negative else 'blocked',ok])
        assert ok,hits[-1]
    for i in [1,2]:
        st='L02_stud_'+str(i);f='SPACE_follower_'+str(i);bt='SPACE_blocking_pin_'+str(i)
        expect('One pin extended',i,bt,.5,0,.001)
        expect('One pin extended',i,bt,1.,0,.1)
        expect('Lift while locked',i,st,0,.5,.1)
        expect('Still captive at 9',i,st,9,2.,.01)
        expect('Head free at 10',i,st,10,2.,negative=True)
        expect('Partial seat +0.5',i,st,5.,.5,.01)
        expect('Partial seat +3',i,st,5.,3.,.01)
        expect('No stud / follower up',i,f,9.,stroke,.001)
        expect('No stud / follower up',i,f,6.,stroke,.1)
        expect('No stud / failed low',i,f,0,0,negative=True)
        expect('Both pins withdrawn',i,bt,5.,-3.2,negative=True)
    wrong=s['P01E_tray'].rotate((0,58,0),(0,58,1),180).translate((0,0,12))
    hit=sum(abs(wrong.intersect(s['REF_guide_'+str(i)]).Volume()) for i in [1,2])
    assert hit>1
    anti=[]
    for dx in [-1.,0.,1.]:
        for dy in [-1.,0.,1.]:
            for i in (1,2):
                bad=wrong.translate((dx,dy,0))
                measure=abs(bad.intersect(s['REF_guide_'+str(i)]).Volume())
                assert measure>1
                anti.append([dx,dy,i,12,round(measure,6)])
    save('reverse_offsets.csv','Offset x mm|Offset y mm|Pin|Lift mm|Overlap mm3',anti)
    hits.append(['Reversed centered',0,'Tray vs both guides',11,12,round(hit,6),'blocked',True])
    save('challenge_checks.csv','Challenge|Side|Affected body|Slide X mm|Body dz mm|Interference mm3|Expected geometry|Matched',hits)
    # Compare the first layout to the relocated plungers using uncut base tooling.
    clear=[]
    for k,i in [(1,4),(2,8)]:
        sg=-1 if k==1 else 1
        tx='M5_cover_'+str(i)
        for x,y,tag in [(sg*37.8,54.,'DRAFT'),(sg*32.5,51.,'INTERMEDIATE'),(sg*48.,46.85,'REVISED')]:
            tool=hole(x,y,5.8,9 if tag=='REVISED' else 18,45)
            boreCut=tapY(sg*43,37,2.1,plate,13.25)
            clear.append([tag,k,round(abs(carrier(x,y).intersect(s[tx]).Volume()),8),round(tool.distance(boreCut),6),round(abs(tool.intersect(boreCut).Volume()),7)])
    save('bolt_revision.csv','Layout|Side|Body versus cover screw mm3|Proposed bore to tap gap mm|Bore to tap overlap mm3',clear)
    assert clear[2][3]>0 and clear[5][3]>0 and clear[0][4]>0
    # Follower keep-out compared with previous power board and its revised location.
    oldgate=roundbox(49.,83.,48.,60.,-22.,22.,5)
    f=s['SPACE_presence_body_2']
    metrics={'old_gate_hit_mm3':abs(oldgate.intersect(f).Volume()),'new_gate_gap_mm':f.distance(s['E06_moved_gate']),
      'new_gate_to_motor_mm':s['E06_moved_gate'].distance(s['REF_joint']),
      'new_gate_to_cover_mm':s['E06_moved_gate'].distance(s['H02C_guide_cover']),
      'follower_to_upper_can_mm':s['SPACE_presence_body_1'].distance(s['E02_60F']),
      'pilot_to_gasket_mm':s['REF_contact_face_seal'].distance(s['SPACE_pilot_fixed']),
      'max_forward_mm':max(ext[k][3] for k in G),'max_top_mm':max(ext[k][5] for k in G),
      'pack_to_tray_mm':s['P01E_tray'].distance(s['SPACE_pack_148x67x30']),
      'rod_rise_before_stud_entry_mm':15-(44-stand),
      'poses':len(results),'pairs_across_poses':sum(e[4] for e in results),'reversed_hit_mm3':hit}
    mass=[]
    for k,rho in [('P01E_tray',2.70e-6),('P02_top_plate',2.70e-6),('L02_stud_1',None),('L02_stud_2',None),('SPACE_pack_148x67x30',None)]:
        m=s[k].Volume()*rho if rho else (.005 if 'stud' in k else 1.1*.45359237)
        mass.append([k,m,s[k].Center().y])
    kg=sum(z[1] for z in mass);cg=sum(t[1]*t[2] for t in mass)/kg
    metrics.update({'subset_kg':kg,'subset_CG_Y_mm':cg,'3g_example_N':kg*9.80665*3,'plate_volume_mm3':s['L01_slide'].Volume(),'3g_example_total_stud_reaction_N':kg*9.80665*3*(cg-3.5)/(54.-3.5)})
    save('pack_mass.csv','Item|Estimate kg|CG Y mm',mass)
    save('bounds.csv','Body|Group|Xmin|Xmax|Ymin|Ymax|Zmin|Zmax',[[k,g[k]]+[round(v,4) for v in ext[k]] for k in names])
    metrics={k:round(v,7) for k,v in metrics.items()}
    (res/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
    print(metrics,clear,flush=True)
if __name__=='__main__':check()
