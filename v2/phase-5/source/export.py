"""Run this script to generate STEP models. Component spaces are not released parts."""
from latch import *
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
def vol(s):
    props=GProp_GProps()
    BRepGProp.VolumeProperties_s(s.wrapped,props,1e-8)
    return props.Mass()
def export_set(d):
    stats=[]
    def write(k,dd,keys):
        path=out/'cad'/(k+'.step')
        asm=cq.Assembly(name=k+'_Review')
        for name in keys:
            s,g,col=dd[name]
            asm.add(s,name=name,color=cq.Color(*[int(col[i:i+2],16)/255 for i in (0,2,4)]))
        asm.export(str(path))
        imp=cq.importers.importStep(str(path)).val()
        delta=abs(vol(imp)-sum(vol(dd[f][0]) for f in keys))
        print(k,len(keys),round(delta,6),flush=True)
        assert imp.isValid() and len(imp.Solids())==len(keys) and delta<.03
        stats.append([path.name,len(keys),round(delta,7)])
    items=[k for k,(_,g,c) in d.items() if g!='vise']
    movable=[k for k in items if d[k][1] in attached]
    dock=[k for k in items if d[k][1] not in attached]
    for obj in ['H01E_receiver','P01E_tray','L01_slide']:write(obj,d,[obj])
    write('DX6-Phase5-Locked',d,items)
    write('DX6-Phase5-Life-size-dock',d,dock)
    write('DX6-Phase5-Cartridge',d,movable)
    write('DX6-Phase5-Open',pose(d,slide,25,3.2),items)
    write('Latch-interface-only',d,[k for k in items if d[k][1] in ['slide','bolt','stud','rail','follower','well','housingbolt']])
    with (out/'analysis'/'cad_import.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['File','Solids','Reimport absolute volume error mm3']);w.writerows(stats)
if __name__=='__main__':
    d=buildE()
    if '--mesh' in sys.argv:mesh(d)
    export_set(d)
