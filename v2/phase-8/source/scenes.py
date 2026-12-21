from module import *
def section(d):
    m={}
    half=box(-11,11,0.,12,-25.,51.)
    for n,(s,g,c) in d.items():
        if g not in ('cupH','guideH','ringH','sealH','coilH','linkH'):
            m[n]=(s,g,c)
        else:
            for j,z in enumerate(s.intersect(half).Solids()):
                m[n+'_'+str(j)]=(z,g,c)
    return m
if __name__=='__main__':
    d=cartridge(0,True)
    for name,parts in [('lock',d),('section',section(d))]:
        mesh(parts)
        (out.parent/'mesh.json').replace(out.parent/(name+'.json'))
    print('moving parts',[(k,round(s.Volume(),3)) for k,(s,g,c) in d.items() if g in ['pinH','linkH','axleH']])
