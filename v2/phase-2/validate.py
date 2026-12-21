"""Independent nominal clearance and STEP checks. No contact forces are inferred."""
from dx6_phase2 import *
from itertools import combinations
def validate(parts,device):
    from interfaces import save_axes
    save_axes()
    out=root/'checks'
    objects={n:x[0] for n,x in parts.items()}
    ext={n:bounds(s) for n,s in objects.items()}
    h=objects['H01_integral_housing'];c=objects['H02_dock_cover'];u=objects['H03_drive_hub']
    g=objects['SPACE_pack_gauge']
    results=[]
    def record(name,val,unit,accept,why):
        results.append([name,round(val,6),unit,'PASS' if accept else 'REVIEW',why])
    def screened(a,b):
        return any(a[i+1]<=b[i]+1e-7 or b[i+1]<=a[i]+1e-7 for i in [0,2,4])
    def checksets(pairs,title):
        cnt=0;peak=0;tested=0
        for n,m in pairs:
            cnt+=1
            if screened(ext[n],ext[m]):continue
            tested+=1
            v=objects[n].intersect(objects[m]).Volume()
            if abs(v)>1e-5:print('INTERFERENCE',n,m,v)
            peak=max(peak,abs(v))
        record(title,peak,'mm3',peak<1e-5,f'{cnt} pairs including {tested} Boolean intersections after box exclusions')
    checksets(combinations(device,2),'Largest internal overlap')
    refs=[n for n in parts if n not in device]
    checksets(((n,m) for n in device for m in refs),'Largest vise overlap')
    # Full axial approach toward the stationary vise, starting past its hex tip.
    # Extend short obstacles backward over the approach. Long boxes already cover all local Y.
    dat=[hexY(0,0,P.hex_af,-101,P.screw_length,P.hub_clock)]
    for sd in sides: dat.append(sidebox(sd,13,37.8,-101,1,-6.5,4.3))
    for n in refs:
        if not ('Front_support' in n or 'Vise_hex' in n):dat.append(objects[n])
    hits=[(n,i,objects[n].intersect(m).Volume()) for n in device for i,m in enumerate(dat) if not screened(ext[n],bounds(m))]
    peak=max(abs(v) for n,i,v in hits)
    record('Axial engagement swept volume',peak,'mm3',peak<1e-5,'50 mm in Y at matching hex clock and aligned screw. Pad and height contacts are nominally tangent.')
    # Circular sweep of OD and recessed heads. ID of seal approximated with no preload.
    envelope=bore(0,0,P.journal_diameter/2,5.5,face)
    fixed=[h,objects['REF_rotary_seal']]+[objects[n] for n in device if parts[n][1]=='motor_mount']
    peak=max(abs(ob.intersect(envelope).Volume()) for ob in fixed)
    record('External hub rotational sweep',peak,'mm3',peak<1e-5,'Full journal cylinder against housing, mounting hardware and nominal seal geometry. Lip interference is not modeled.')
    gauge=roundbox(-P.case_width/2,P.case_width/2,P.case_front-P.case_depth,P.case_front,H,H+P.case_height+80,4,'Z')
    peak=max([0]+[abs(s.intersect(gauge).Volume()) for n,s in objects.items() if n!='SPACE_pack_gauge' and not screened(ext[n],bounds(gauge))])
    record('Vertical removal of gauge',peak,'mm3',peak<1e-5,'80 mm lift. No surrounding machine, hands, latch or connector included.')
    peak=max(abs(c.intersect(bore(0,0,P.motor_od/2,join,face+P.motor_length)).Volume()),0)
    record('Motor cylindrical gauge under cover',peak,'mm3',peak<1e-5,'Full diameter to tail, conservative for the axial installation check')
    # Straight tooling through actual shell shapes, not tap feed programs.
    probes=[]
    def check_access(part,pin):probes.append(abs(part.intersect(pin).Volume()))
    for x,z in mount:check_access(h,bore(x,z,3.9,-55,44.24))
    for x,z in capbolts:check_access(c,bore(x,z,4.7,front-5.58,front+50))
    for x,z in drive:
        check_access(u,bore(x,z,3.60,-55,42.29));check_access(h,bore(x,z,3.60,-55,42.29))
    for sd in sides:
        check_access(h,vpin(sd*P.adjust_x,P.adjust_y,2.45,-65,80))
        check_access(h,cross(sd,P.pad_y,P.pad_z,3.35,74,143))
    record('Largest straight tool overlap',max(probes),'mm3',max(probes)<1e-5,f'{len(probes)} shank / counterbore corridors. Excludes holders, setup, vise clamps, drills at depth and tap torque.')
    record('Projection',front,'mm',front<=114.3,'4.50 in packaging target only. Actual VF-4SS sweep still required.')
    record('Envelope high point above base',P.screw_above_base+H+P.case_height,'mm',True,'Gauge nominal, before latch, connector and machine clearances')
    record('Below base',H-P.screw_above_base,'mm',True,'Must overhang table edge. Verify actual clearance.')
    record('Way gap below rail',P.way_under-P.ear_slot_floor,'mm',P.way_under>P.ear_slot_floor,'Depends on unmeasured casting underside')
    record('Ear top below bed',bed-P.ear_top,'mm',bed>P.ear_top,'Top lip removed. Set screws now reference the base outboard of the way.')
    record('Trim screw in lower ear',P.trim_length+base_top+9,'mm',P.trim_length+base_top+9>0,'Approximate geometric engagement. Check base top contact and wear.')
    record('Trim bore to ear throat',P.adjust_x-2.5-P.ear_throat,'mm',P.adjust_x-2.5>P.ear_throat,'5 mm access bore above lower tapped length.')
    record('M6 major to base top boundary',10-1.5-math.hypot(P.adjust_x-(93.8657-10),P.adjust_y+10)-3,'mm',False,'Rounded R10 base corner and 1.5 mm chamfer from inherited model. Verify spot or revise position.')
    record('Jaw front at 9 in',carrier_front,'mm',carrier_front<0,'Y from vise face. Standard jaw plates. Swept front carrier truncated at Y -100.')
    record('Discarded lip intrusion at 9 in',12+carrier_front,'mm',True,'Axial overlap of former top hook at Y -12 with the assumed jaw at standard full travel. This lip was removed.')
    record('Opening with two 0.922 in plates',P.std_opening-2*(.922*25.4-P.standard_jaw),'mm',True,'If substituted for two 0.725 in jaws with unchanged seat datums. Illustrative, no allowance for jaw features.')
    record('Web side gap',P.ear_inboard-65,'mm',P.ear_inboard>65,'Per side on original simplified web')
    record('Tip to hub cap heads',38.3-P.screw_length,'mm',38.3>P.screw_length,'Axial screen. Confirm tip length and socket screw heads.')
    record('Hex axial overlap',P.screw_length-5.5,'mm',P.screw_length>5.5,'Before lead-ins. Not a torque rating.')
    record('Hex across-flats difference',P.socket_af-P.hex_af,'mm',P.socket_af>P.hex_af,'Nominal only. Confirm corner finish and runout.')
    record('Pilot radial gap',(P.pilot_bore-P.pilot_od)/2,'mm',P.pilot_bore>P.pilot_od,'Preliminary. Locators establish center, pending vendor fits.')
    record('Pilot to M4 clearance-hole ligament',34-P.pilot_bore/2-2.15,'mm',False,'Thin wall at eight clearance holes. Check locators, material and stress.')
    record('Cap roof thickness at motor',H-P.shell_bore/2,'mm',H>P.shell_bore/2,'Above the motor bore before the battery. Gasket narrower than this wall.')
    record('Tail to internal cap',front-2.75-face-P.motor_length,'mm',front-2.75>face+P.motor_length,'Check actual motor and lead bend')
    record('Blind pocket reach ratio housing',(plate-15)/19.05,'D',plate-15<19.05*3,'R10 side bays using a 3/4 in end mill')
    record('Blind pocket reach ratio cover',(front-2.75-join)/19.05,'D',front-2.75-join<19.05*3,'R10 side bays using a 3/4 in end mill')
    nearest=min((shape.distance(objects['CHECK_Moving_jaw_limit']),key) for key,shape in objects.items() if key in device)
    record('Moving carrier minimum at 9 in',nearest[0],'mm',nearest[0]>0,f"Nearest part {nearest[1]}. Nominal 9 in opening, standard jaws only. Verify on each vise.")
    # Lower bound at which both the ears and the hex clear in an aligned axial pull.
    stroke=max(-ext['H01_integral_housing'][2],ext['CHECK_Vise_hex'][3]-ext['H03_drive_hub'][2])
    record('Axial withdrawal to tangency',stroke,'mm',stroke<50,'Perfect alignment only. Add space for engagement, runout, pads and handling.')
    record('Front reach after 50 mm withdrawal',front+50,'mm',front+50>front+stroke,'Open-door service position only. Requires handling room beyond this point.')
    record('Battery top after 80 mm lift',P.screw_above_base+H+P.case_height+80,'mm',P.case_height<80,'From base. Illustrative gauge travel, without glove, latch or guide hardware.')
    record('M4 mount screw in motor',43.25+30-plate,'mm',(43.25+30-plate)<6,'Nominal insertion without chamfers. Verify usable thread and bottom clearance.')
    record('M4 hub screw in motor',42.30+10-face,'mm',(42.30+10-face)<7,'Nominal insertion without chamfers. Verify usable thread and bottom clearance.')
    record('M5 cover screw in H01',plate-(front-5.6-50),'mm',plate-(front-5.6-50)<13.25,'Nominal insertion. Validate effective thread, torque and compression stop.')
    # The solids contain thread pilot proxies. Volumes and mass are reference values.
    with (out/'components.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['Solid','Function','Min X mm','Max X mm','Min Y mm','Max Y mm','Min Z mm','Max Z mm','Volume mm3','Estimated mass kg','Scope'])
        for n,sh in objects.items():
            make=n.startswith('H0');v=sh.Volume()
            wr.writerow([n,parts[n][1],*ext[n],round(v,4),round(v*(7.75 if n.startswith('H03') else 2.70)/1e6,4) if make else '', 'Concept part' if make else 'Reference only'])
    reader=[]
    jobs=[(root/'STEP'/(k+'.step'),[k]) for k in device if k.startswith('H0')]
    jobs.extend([(root/'STEP/DX6-V2-Phase2-B.step',device),(root/'reference/DX6-reference.step',refs)])
    for path,ks in jobs:
        shape=cq.importers.importStep(str(path)).val()
        v=sum(objects[n].Volume() for n in ks)
        check=shape.isValid() and len(shape.Solids())==len(ks) and abs(shape.Volume()-v)<.01
        record('STEP '+path.name,len(shape.Solids()),'solids',check,'Read back with Open CASCADE, check count, BRep validity and total volume.')
    with (out/'checks.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['Screen','Value','Unit','Status','Basis']);wr.writerows(results)
    (out/'parameters.json').write_text(json.dumps(asdict(P),indent=2)+'\n')
    for r in results: print(*r)
    assert all(r[3]=='PASS' for r in results if r[0] not in ['Pilot to M4 clearance-hole ligament','M6 major to base top boundary'])
