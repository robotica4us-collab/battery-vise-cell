"""Read J/K assemblies and compare axis-aligned stock to part bounds. Review copies only."""
from pathlib import Path
import cadquery as cq
import csv,re
d=Path(__file__).resolve().parents[1]
def load(path):
    file=d.parent/path
    names=re.findall(r"= PRODUCT\('([^']+)'",file.read_text())[1:]
    body=cq.importers.importStep(str(file)).val()
    assert body.isValid() and len(names)==len(set(names))==len(list(body))
    return dict(zip(names,list(body),strict=True))
drive=load('phase-10/cad/J00-installed-study.step')
hand=load('phase-11/cad/K02-four-inch.step')
assert len(drive)==125 and len(hand)==100
folder=d/'cad'/'detail'
folder.mkdir(exist_ok=True)
parts=[]
def use(id,n,alloy,name,stock,task,roundbar=False):
    # Stock is given by thickness, width, length (in). For round, diameter and length.
    ref=drive if not id.startswith('G') else hand
    matches=[k for k in ref if k.startswith(name) and 'second' not in k]
    assert len(matches)==1,(id,matches)
    part=ref[matches[0]];bb=part.BoundingBox();dim=[bb.xlen,bb.ylen,bb.zlen]
    assert part.isValid() and len(part.Solids())==1
    if roundbar:
        axis={'H03':1,'G7':0,'G9':0,'G10':0}.get(id,2)
        comp=[max(s for i,s in enumerate(dim) if i!=axis),dim[axis]]
    else:comp=sorted(dim)
    gaps=[round(i*25.4-p,3) for i,p in zip(stock,comp,strict=True)]
    print(id, [round(n,3) for n in dim],stock,gaps,flush=True)
    assert all(g>0 for g in gaps), (id,dim)
    if id not in ('H01J','L01J','P01J','G6K'):
        path=folder/(id+'-study.step')
        part.exportStep(str(path))
        s=cq.importers.importStep(str(path)).val()
        assert s.isValid() and len(s.Solids())==1 and abs(s.Volume()-part.Volume())<.03
        link='phase-12/cad/detail/'+path.name
    elif id=='G6K':link='phase-11/cad/K03-finger.step'
    else:link='phase-10/cad/'+matches[0]+'.step'
    assert (d.parent/link).is_file(),link
    num=lambda a:' x '.join(str(round(z,3)) for z in a)
    parts.append([id,n,alloy,('D ' if roundbar else '')+num(stock),num(comp),num(gaps),task,link])
al='6061-T651'
ss='17-4 PH trial'
pre='4140 prehard'
use('H01J',2,al,'H01J_',[3.625,4,8.25],'Common datum for reaction shoulders, joint pilot and seal. Gauge two rear sensors, thin roof and cable exit.')
use('H02C',2,al,'H02C_',[2,3.75,8.25],'Locate cover and guides on a master. Check flatness, service alignment and retained support.')
use('H03',2,ss,'H03_',[1.625,1.75],'Turn journal and pilot on the same axis. Check internal hex engagement, corners and runout.',True)
use('L01J',2,ss,'L01J_',[.625,1,7.75],'Support 4 mm web. Verify flatness, burrs, 3.15 blind depth, 0.85 roof and both lands.')
use('P01J',3,al,'P01J_',[2,4.5,8.25],'Support rim for reverse features. Check round pilot, slot, head seating and cable envelope on both receivers.')
use('P02',3,'6061','P02_',[.1875,4.25,6.625],'Use a full backing plate. Check flatness, clamping pattern, relief and gasket after finish.')
for k,mat,stock,msg in [('01',ss,[.6875,1.375],'Finish guide lands together. Check bore after treatment.'),('02','6061-T6',[.625,1.75],'Turn then locate flex slot and cross pin. Check coil removal.'),('03','Hard steel trial',[.375,1.5],'Check tip hardness, stem concentricity, thread root and retention.'),('04','Steel trial',[.3125,.5],'Verify plunger and cross-pin before any turning.')]:
    use('Lock'+k,4,mat,'L_K'+k+'_',stock,msg,True)
use('G1',1,'6061-T6','G1_',[2.75,4.375,4.375],'Establish rail surface then motor pilot and screw axis. Quote actual center distance and wiring exit.')
use('G2',1,'6061 sheet','G2_',[.1,2.5,3.375],'Extra thickness vs legacy 0.080 stock. Back the sheet to finish the 2 mm cover or specify finished gauge.')
use('G3',1,'Clear polycarbonate','G3_',[.125,3.75,3.875],'Verify actual gauge, mounting and coolant compatibility. No safety guarding function.')
use('G4',1,pre,'G4_',[2.5,2.5],'Check holder engagement, shank runout, pull stud and static load retention.',True)
use('G5',2,'6061-T6','G5_',[.625,1.75,4],'Machine the pair against the same rail and nut datums.')
use('G6K',2,'7075-T6','G6_',[1.25,1.75,4.25],'Common profile including the diagonal through the foot. Inspect pair envelope and both bolt patterns.')
use('G7',2,pre,'G7_',[1,.75],'Turn pad pair. Confirm contact and low-friction rotation under load.',True)
use('G9',2,'1018','G9_',[.75,.25],'Allow extra bar for parting and thin washer finishing.',True)
use('G10',1,pre,'G10_',[.5625,.375],'Confirm ring attachment and home repeatability before finish.',True)
with (d/'records'/'stock.csv').open('w',newline='') as f:
    csv.writer(f).writerows([['ID','Pieces','Material','Stock in','CAD span mm','Total excess mm in order of stock','Setup and inspection priorities','Review CAD'],*parts])
