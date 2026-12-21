"""Rev H. Run without -O. Isolated geometry studies only."""
from fixture import *
def perform():
    check()
    z=cartridge()
    for n in z:
        if n.startswith('K'):step(n,{n:z[n]})
    tests=[]
    for drop in [0,.4,.8,1.2,1.6,2.,2.4,2.65,3.,3.2]:
        parts=cartridge(drop)
        hits=[clashing(a,b) for (a,g,c),(b,h,r) in combinations(parts.values(),2)]
        assert max(hits)==0,(drop,max(hits))
        tests.append([drop,round(46.65-drop,3),round(15.2-drop,3),round(parts['K04_Link'][0].distance(parts['B01_Coil'][0]),4),len(hits),max(hits)])
        if drop in (0,2.65,3.2):step('Lock-'+{0:'high',2.65:'touch',3.2:'down'}[drop],parts)
    archive('internal',['Down mm','Pin tip Z','Spring L mm','Link to nose mm','Pairs','Largest overlap mm3'],tests)
    d=base()
    for n in ('H01H_receiver','L01H_slide'):step(n,{n:d[n]})
    ins={n:t for n,t in d.items() if t[1] in ['housing','slide','rail']}
    for x,y in bolts:ins.update({('L' if x<0 else 'R')+'_'+n:v for n,v in move(z,x,y).items()})
    step('H-Installed-pair',ins)
    archive('cad_import',['Name','Bodies','Before mm3','After mm3'],results)
    # Two placement meshes for the viewer. Detailing is limited to the receiver and the lock interface.
    mesh(ins)
    (out.parent/'mesh.json').replace(out.parent/'installed.json')
    print('STEP files',len(results),'inert strip positions 11, lock positions',len(tests))
if __name__=='__main__':perform()
