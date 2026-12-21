"""DX6 V2 • housing study B, 2026-12-20. Requires CadQuery 2.7.0.
Units mm. +Y toward door, Z vertical, X across vise. Origin at vise face on screw.
Provisional catalog / modeled fits. Never use the models as toolpaths.
Run with Python 3.12. Use --quick to skip STEP readback and geometric tests.
"""
from pathlib import Path
import math, json, sys, csv
from dataclasses import dataclass,asdict
import cadquery as cq
from cadquery import Vector as V
root=Path(__file__).resolve().parent
for d in ('STEP','reference','checks'): (root/d).mkdir(exist_ok=True)
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
@dataclass(frozen=True)
class Inputs:
    body_half_width:float=102.0
    height_half:float=44.0
    rear:float=1.5
    ear_end:float=-31.0
    motor_mount:float=68.25
    front:float=114.25
    gasket:float=.50
    motor_nose:float=21.75
    motor_length:float=62.5
    motor_od:float=76.
    pilot_od:float=61.
    pilot_bore:float=61.2
    shell_bore:float=79.0
    screw_above_base:float=1.448*25.4
    bed_above_base:float=2.875*25.4
    way_half:float=76.2
    way_under:float=12.1708
    screw_length:float=1.46*25.4
    hex_af:float=.750*25.4
    socket_af:float=19.25
    case_depth:float=80.
    case_width:float=160.
    case_height:float=42.
    case_front:float=103.
    rail_gap:float=.65
    motor_clock:float=22.5
    hub_clock:float=0.
    ear_slot_floor:float=11.40
    ear_top:float=34.50
    base_height:float=21.0
    vise_length:float=16.810*25.4
    fixed_length:float=2.312*25.4
    standard_jaw:float=0.725*25.4
    carrier_length:float=4.*25.4
    std_opening:float=9.*25.4
    trim_length:float=20.
    ear_inboard:float=66.50
    ear_throat:float=84.
    pad_y:float=-17.5
    pad_z:float=24.
    adjust_x:float=88.0
    adjust_y:float=-8.0
    journal_diameter:float=39.98
P=Inputs()
w,H,plate,join,front=P.body_half_width,P.height_half,P.motor_mount,P.motor_mount+P.gasket,P.front
bed=P.bed_above_base-P.screw_above_base
face=plate-P.motor_nose
base_top=-P.screw_above_base+P.base_height
carrier_front=-P.vise_length+P.fixed_length+2*P.standard_jaw+P.std_opening+P.carrier_length
sides=(-1,1)
def box(a,b,c,d,e,f):
    return cq.Solid.makeBox(b-a,d-c,f-e,(a,c,e))
def bore(x,z,r,y0,y1):
    return cq.Solid.makeCylinder(r,y1-y0,(x,y0,z),Y)
def vpin(x,y,r,z0,z1):
    return cq.Solid.makeCylinder(r,z1-z0,(x,y,z0),Z)
def cross(s,y,z,r,a,b):
    return cq.Solid.makeCylinder(r,b-a,(s*a,y,z),(s,0,0))
def sidebox(s,x0,x1,y0,y1,z0,z1):
    return box(*sorted([s*x0,s*x1]),y0,y1,z0,z1)
def roundbox(a,b,c,d,e,f,r,axis='Y'):
    return cq.Workplane('XY').newObject([box(a,b,c,d,e,f)]).edges('|'+axis).fillet(r).val()
def capsule(s,x0,x1,y0,y1,z0,z1,r,axis='Y'):
    return roundbox(*sorted([s*x0,s*x1]),y0,y1,z0,z1,r,axis)
def cut(obj,*tools):
    return obj.cut(*tools).clean()
def add(obj,*parts):
    return obj.fuse(*parts).clean()
def pattern(rad,N,theta):
    return [(rad*math.cos(math.radians(theta+360*i/N)),rad*math.sin(math.radians(theta+360*i/N))) for i in range(N)]
def hexY(x,z,af,y0,y1,ang=0):
    return cq.Workplane('XZ', origin=(x,y1,z)).polyline(pattern(af/math.sqrt(3),6,ang)).close().extrude(y1-y0).val()
def ring(r,R,y0,y1,x=0,z=0):
    return cut(bore(x,z,R,y0,y1),bore(x,z,r,y0-1,y1+1))
def as_one(obj):
    assert obj.isValid() and len(obj.Solids())==1, ('invalid or disconnected body',len(obj.Solids()))
    return obj.Solids()[0]
def machined(obj,c=.5):
    return cq.Workplane('XY').newObject([obj]).edges('|Y').chamfer(c).val()
def tapY(x,z,r,opening,depth):
    end=opening-depth
    return bore(x,z,r,end,opening+1).fuse(cq.Solid.makeCone(r,0,r/1.6643,(x,end,z),(0,-1,0)))
mount=pattern(34,8,P.motor_clock)
alignment=[(-34,0),(34,0)]
drive=pattern(12.5,6,P.hub_clock)
dowels=pattern(12,3,P.hub_clock+30)
capbolts=[(s*x,t*z) for s in sides for t in sides for x,z in ((95,24),(43,37))]
# Rear-entry, open-top hooks engage below the ways. The tool can reach from -Y.
def ear(side):
    s=side
    b=sidebox(s,P.ear_inboard,w,P.ear_end,3.,-9,P.ear_top)
    b=cut(b,capsule(s,55,P.ear_throat,-35,0,P.ear_slot_floor,46.,6.5))
    # Outboard hex key access from above. M6 is tapped from the ear underside.
    b=cut(b,cross(s,P.pad_y,P.pad_z,3.4,70,106),
        vpin(s*P.adjust_x,P.adjust_y,2.5,-12,50))
    return b
def body():
    b=roundbox(-w,w,P.rear,plate,-H,H,4)
    b=add(b,ear(-1),ear(1))
    # Keep the roots continuous against the rear plate, with a bull-nose transition.
    seams=[ed for ed in b.Edges() if ed.geomType()=='LINE'
            and abs(ed.Center().y-P.rear)<1e-4
            and abs(abs(ed.Center().x)-P.ear_inboard)<1e-4 and ed.Length()>40]
    if len(seams)==2:
        b=as_one(b).fillet(1.0,seams)

    # Hook end walls at Y=0 are integral face stops. The rest of the body
    # stands 1.5 mm off the vise casting. No separate keys or stop pads.
    # Coaxial turned/boring features. The full rear opening passes the M4 driver.
    for r,a,b1 in ((39,-4,36.5),(26,36,45),(22,44,47.5),(P.pilot_bore/2,47.5,72)):
        b=cut(b,bore(0,0,r,a,b1))
    # Side bays are open to the front, R10 and 53.25 mm deep.
    b=cut(b,*[capsule(s,45,87,15,plate+1,-28,28,10) for s in sides])
    b=cut(b,*[bore(x,z,4.0,33,44.25) for x,z in mount])
    b=cut(b,*[bore(x,z,2.15,43.9,plate+1) for x,z in mount])
    b=cut(b,*[tapY(x,z,2.0,plate,6.35) for x,z in alignment])
    b=cut(b,*[tapY(x,z,2.10,plate,13.25) for x,z in capbolts])
    return b
def cavity(a,b):
    return add(roundbox(-87,87,a,b,-29,29,10),bore(0,0,P.shell_bore/2,a,b))
def skin():
    f=roundbox(-w,w,join,front,-H,H,4)
    f=cut(f,cavity(join-2,front-2.75))
    f=cut(f,*[bore(x,z,2.75,join-1,front+1) for x,z in capbolts])
    f=cut(f,*[bore(x,z,4.8,front-5.6,front+1) for x,z in capbolts])
    # Two fixed cover guide islands and two front stops, open drain gaps.
    # Access from +Z. A split stop avoids closing the chip/drain channel.
    for s in sides:
        x=P.case_width/2+P.rail_gap
        f=add(f,capsule(s,x,x+7,71,91,H-.8,H+5.0,3,'Z'),
              capsule(s,19,66,P.case_front+P.rail_gap,P.case_front+P.rail_gap+7,H-.8,H+5.0,3,'Z'))
    return f
def coupling():
    # Output journal, lead-in and rear edge break, all one piece.
    R=P.journal_diameter/2
    t=cq.Workplane("XY").polyline([(0,5.50),(R-1.2,5.5),(R,7.5),(R,face-.6),(R-.6,face),(0,face)]).close().revolve(360,(0,0),(0,1)).val()
    t=cut(t,hexY(0,0,P.socket_af,4,38.5,P.hub_clock))
    t=cut(t,cq.Solid.makeCone(12.1,9.55,2.55,(0,5.49,0),Y))
    t=cut(t,*[bore(x,z,3.65,4,42.30) for x,z in drive])
    t=cut(t,*[bore(x,z,2.25,42,face+1) for x,z in drive])
    t=cut(t,*[bore(x,z,2,42.5,face+1) for x,z in dowels])
    return t
def gasket():
    g=roundbox(-w+.5,w-.5,plate,join,-H+.5,H-.5,3.5)
    return cut(g,cavity(plate-1,join+1),*[bore(x,z,2.85,plate-1,join+1) for x,z in capbolts])
def motor():
    a=add(bore(0,0,P.pilot_od/2,face+1.75,plate+.01),
          bore(0,0,P.motor_od/2,plate,face+52.5),bore(0,0,28.5,face+52.5,face+P.motor_length))
    a=cut(a,bore(0,0,19.5,face,face+9.1))
    a=cut(a,*[bore(x,z,2.03,plate-1,plate+6) for x,z in mount+alignment])
    a=add(a,bore(0,0,15.4,face,face+9.15))
    a=cut(a,bore(0,0,5.15,face-1,face+7.6),*[bore(x,z,2.03,face-1,face+7) for x,z in drive+dowels])
    return a
def screw(x,z,major,seat,direction,length,headD,headH,af,root_d=None,run=0):
    # A fully recessed, simplified socket head. Threaded portions use core proxies.
    tip=seat+direction*length;end=seat-direction*headH
    root_d=root_d or major
    a=bore(x,z,root_d/2,*sorted((seat,tip)))
    if run: a=add(a,bore(x,z,major/2,*sorted((seat,seat+direction*run))))
    a=add(a,bore(x,z,headD/2,*sorted((seat,end))))
    return cut(a,hexY(x,z,af,*sorted((end-direction*.4,end+direction*headH*.53))))
def side_stud(s):
    a=add(cross(s,P.pad_y,P.pad_z,3.3,84,102),cross(s,P.pad_y,P.pad_z,2.7,81.7,84.1))
    p=cq.Workplane("YZ",origin=(s*97.5,P.pad_y,P.pad_z)).polygon(6,4/math.cos(math.pi/6)).extrude(s*6).val()
    return cut(a,p)
def height_adjuster(s):
    x=s*P.adjust_x
    # M6 flat-point trim screw installed from below, socket facing the access bore.
    top=base_top+P.trim_length
    return cut(vpin(x,P.adjust_y,2.42,base_top,top),cq.Workplane("XY",origin=(x,P.adjust_y,top-3)).polygon(6,3/math.cos(math.pi/6)).extrude(4).val())
def vise_refs():
    # Truncated, conservative contact-side proxies only. No manufacturer solid is included.
    g=hexY(0,0,P.hex_af,-2,P.screw_length,P.hub_clock)
    yield 'Vise_hex',g
    for s in sides:
        yield 'Way_'+('A' if s==1 else 'B'),sidebox(s,27,P.way_half,-100,0,P.way_under,bed)
    base=roundbox(-93.8657,93.8657,-100,0,-P.screw_above_base,base_top,10,'Z')
    yield 'Vise_base',cq.Workplane('XY').newObject([base]).edges('>Z').chamfer(1.5).val()
    yield 'Vise_web',box(-65,65,-100,-3,base_top,P.way_under)
    yield 'Moving_jaw_limit',box(-P.way_half,P.way_half,-100,carrier_front,bed,bed+37.72)
    for s in sides: yield 'Front_support_'+('A' if s==1 else 'B'),sidebox(s,13,37.8,-3,1,-6.5,4.3)
def build():
    parts={}
    def put(name,obj,group,rgb):
        assert name not in parts
        parts[name]=(as_one(obj),group,rgb)
    put('H01_integral_housing',body(),'housing','648CA0')
    put('H02_dock_cover',skin(),'cover','314F62')
    put('H03_drive_hub',coupling(),'hub','D29751')
    put('REF_joint',motor(),'motor','40515E')
    for s,lab in [(-1,'L'),(1,'R')]:
        put('SPACE_plug_'+lab,sidebox(s,28.55,54,face+53,face+62,-9,9),'connector','485964')
    put('REF_rotary_seal',ring(20,26,38,45),'seal','1C272E')
    put('REF_gasket',gasket(),'gasket','1C2C32')
    for i,(x,z) in enumerate(mount,1):
        put('M4_mount_%02d'%i,screw(x,z,4,43.25,1,30,7,4,3),'motor_mount','B7C6CA')
        put('M4_seal_%02d'%i,ring(2.15,3.8,43.25,44.25,x,z),'motor_mount','2D4149')
    for i,(x,z) in enumerate(alignment,1):
        put('Motor_locator_%d'%i,bore(x,z,1.997,plate-6.1,plate+5.9),'motor_mount','BCC4CA')
    for i,(x,z) in enumerate(drive,1):
        put('M4_hub_%d'%i,screw(x,z,4,42.3,1,10,7,4,3),'hub_mount','CCD1CF')
    for i,(x,z) in enumerate(dowels,1):
        put('Hub_locator_%d'%i,bore(x,z,1.997,face-3.9,face+6.1),'hub_mount','D8DBDC')
    for i,(x,z) in enumerate(capbolts,1):
        put('M5_cover_%d'%i,screw(x,z,5,front-5.6,-1,50,8.5,5,4,4.05,front-5.6-plate-.2),'lid_bolts','CFDBDF')
    for side,tag in [(-1,'L'),(1,'R')]:
        put('M6_trim_'+tag,height_adjuster(side),'adjust','D8DDE2')
        put('M8_clamp_'+tag,side_stud(side),'adjust','BBC3CE')
        put('Pad_'+tag,cross(side,P.pad_y,P.pad_z,8,P.way_half,81.7),'adjust','B9C0C4')
    put('SPACE_pack_gauge',roundbox(-P.case_width/2,P.case_width/2,P.case_front-P.case_depth,P.case_front,H,H+P.case_height,4,'Z'),'pack','0B9087')
    for label,obj in vise_refs():put('CHECK_'+label,obj,'vise','87969F')
    return parts
def assembly(parts,keys):
    a=cq.Assembly(name='DX6_V2_study_B')
    for label in keys:
        shape,kind,color=parts[label]
        a.add(shape,name=label,color=cq.Color(*[int(color[i:i+2],16)/255 for i in (0,2,4)]))
    return a
def bounds(s):
    b=s.BoundingBox()
    return [round(q,5) for q in [b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax]]
def generate():
    parts=build()
    print('Built',len(parts),'solids',flush=True)
    for key,(s,k,c) in parts.items():
        if key.startswith('H0'):
            print(key,bounds(s),s.Volume(),flush=True)
            s.exportStep(str(root/'STEP'/(key+'.step')))
    device=[key for key in parts if parts[key][1]!='vise']
    assembly(parts,device).export(str(root/'STEP/DX6-V2-Phase2-B.step'))
    assembly(parts,[key for key in parts if key.startswith('CHECK')]).export(str(root/'reference/DX6-reference.step'))
    if '--quick' not in sys.argv:
        from validate import validate
        validate(parts,device)
    return parts
if __name__=='__main__': generate()
