"""Rev J. Integrated packaging only. Probe and actuator are evaluation envelopes."""
from module import *
from mesh_check import mesh_check
results=[]
def step(key,data):
    parts=[]
    asm=cq.Assembly(name="RevJ-"+key)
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
from functools import lru_cache
def buildJ():
    d=base()
    b,group,col=d.pop('H01H_receiver')
    d['L01J_slide']=d.pop('L01H_slide')
    d['P01J_tray']=d.pop('P01E_tray')
    for letter,(x,y) in zip(('L','R'),studs):
        b=cut(b,bore(x,40.45,2.05,1.40,48.55))
        d[letter+'_Probe_space']=(bore(x,40.45,2.,18.35,48.55),'probe','BB4850')
        d[letter+'_Lead_space']=(bore(x,40.45,1.25,3.,18.35),'lead','413D4A')
    d['H01J_receiver']=(as_one(b),group,col)
    for tag,(x,y) in zip(('L','R'),bolts):
        for key,value in move(cartridge(),x,y).items():
            d[tag+'_'+key]=value
    return d
def inspection(d):
    parts={n:v[0] for n,v in d.items()}
    ext={n:bounds(s) for n,s in parts.items()}
    bodies={}
    for v in [0.,1.6,2.65,3.2]:
        bodies[v]=dict(parts)
        if v:
            for tag,(x,y) in zip(('L','R'),bolts):
                bodies[v][tag+'_B03_Return']=retreat(v,False).translate((x,y,0))
    @lru_cache(None)
    def pair(a,b,x,y,z,drop):
        A=ext[a];B=ext[b]
        if any(A[i+1]+m<=B[i]+1e-6 or B[i+1]<=A[i]+m+1e-6 for i,m in zip([0,2,4],[x,y,z])):return None
        return round(abs(bodies[drop][a].translate((x,y,z)).intersect(bodies[drop][b]).Volume()),6)
    rows=[];issues=[]
    def test(stage,X,Z,r,full=False):
        loc={}
        for k,(s,g,c) in d.items():
            loc[k]=(0,0,-r) if g in ['pinH','linkH','axleH','tipH'] else displacement(g,X,Z,r)
        count=calc=0;mx=0
        for a,b in combinations(d,2):
            ga,gb=d[a][1],d[b][1]
            if ga==gb=='vise':continue
            spr='springH' in (ga,gb)
            if not full and loc[a]==loc[b] and not spr:continue
            count+=1
            m=[round(i-j,6) for i,j in zip(loc[a],loc[b])]
            v=pair(a,b,*m,r if spr else 0.)
            if v is None:continue
            mx=max(mx,v);calc+=1
            if v>1e-5:issues.append((stage,a,b,v))
        rows.append([stage,X,Z,r,count,calc,mx])
        print(rows[-1],issues[-3:],flush=True)
    test('home',0,0,0.,True)
    for h in [1.6,2.65,3.2]:test('withdraw',0,0,h)
    for x in [.35,.5,2,4.35,5.48,6.5]:test('slide',x,0,3.2)
    for x in [6.5,8.,9.,9.51,10.,11.]:test('touch',x,0,2.65)
    for z in [.25,.6,1.,2.,4.,6.,7.7,10.,12.,15.,20.,40.,80.]:test('lift',11.,z,2.65)
    archive('assembled',['Stage','Plate motion mm','Pack lift mm','Pin down mm','Pairs','Box candidates','Max overlap mm3'],rows)
    assert not issues,issues[:5]
    faults=[]
    s=parts['L01J_slide']
    for i,label in enumerate(('L','R'),1):
        probe=parts[label+'_Probe_space'];st=parts['L02_stud_'+str(i)]
        assert abs(probe.distance(st)-.45)<.0001
        for name,x,t,z,hit in [('raised pin',.5,parts[label+'_K03_Stop'],0,True),('head lift',0,st,.5,True),('no stud follower up',9,parts['SPACE_follower_'+str(i)],7.7,True),('no stud follower jam',0,parts['SPACE_follower_'+str(i)],0,False),('early free',10,st,2,False)]:
            v=clashing(s.translate((x,0,0)),t.translate((0,0,z)))
            assert (v>1e-5)==hit,(label,name,v)
            faults.append([name,label,x,z,v,'blocked' if hit else 'clear'])
        wrong=parts['P01J_tray'].rotate((0,58,0),(0,58,1),180).translate((0,0,12))
        for a in [-1,0,1]:
            for b in [-1,0,1]:
                v=clashing(wrong.translate((a,b,0)),parts['REF_guide_'+str(i)])
                assert v>1
                faults.append(['reversed dx %g dy %g'%(a,b),label,'',12,v,'blocked'])
    archive('challenges',['Scenario','Side','Slide X','Lift Z','Overlap mm3','Geometric result'],faults)
def main():
    d=buildJ()
    inspection(d)
    app={n:v for n,v in d.items() if v[1]!='vise'}
    print(len(app),'installed parts')
    step('J00-installed-study',app)
    for n in ('H01J_receiver','P01J_tray','L01J_slide'):
        step(n,{n:app[n]})
    archive('step-check',['Assembly','Solids','Before mm3','After mm3'],results)
    rows=[]
    for n,(s,g,col) in app.items():rows.append([n,g,*bounds(s),round(s.Volume(),4)])
    archive('bodies',['Name','Group','X min','X max','Y min','Y max','Z min','Z max','Volume mm3'],rows)
    mesh(app);(out.parent/'mesh.json').replace(out.parent/'installedJ.json')
if __name__=='__main__':main()
