"""Rev J packaging from DX6 V2 E / millimeters, desk geometry only. No production or powered use.
+X is release travel, +Y is toward the door and Z is up from the screw axis.
All interfaces are studies. Tap cylinders use proxies rather than thread forms.
"""
from pathlib import Path
import sys, json, csv
from itertools import combinations
out=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(out/'source'/'reference'))
from cartridge import *
for sub in ['cad','analysis','fit']:(out/sub).mkdir(exist_ok=True)
pitch=81.; area=54.; slide=11.; entry=6.10; throat=3.70
follower=4.75; stand=38.8; stroke=7.7; roof=51.8
studs=[(s*pitch,area) for s in sides]
rails=[(s*58.,area) for s in sides]
bolts=[(s*48.,46.85) for s in sides]
pilot=(27.,26.)
pads=[(x,y) for x in (24.5,29.5) for y in (23.5,28.5)]
def pill(x0,x1,y,r,z0,z1):
    return add(hole(x0,y,r,z0,z1),hole(x1,y,r,z0,z1),box(x0,x1,y-r,y+r,z0,z1))
def pilotb(lo,hi):return rr(*pilot,12.,14.,lo,hi,2.)
def stud(x,y,z,sign):
    # Accu SSH-M5-8-A2. Nominal shoulder and head, simplified M5 engagement.
    a=add(hole(x,y,3,z,z+sign*8),hole(x,y,5,z+sign*8,z+sign*13),
       hole(x,y,2.09,z-sign*6,z))
    h=cq.Workplane('XY',origin=(x,y,z+sign*13.2)).polygon(6,3/math.cos(math.pi/6)).extrude(-sign*2.6).val()
    return cut(a,h)
def slideplate():
    a=rr(-5.5,53.375,192,21.25,44,48,2.5)
    # Raised finger lands in the same blank. Long pocket uses a flat tool.
    for x in (-100.,89.):
        a=add(a,rr(x,54.,3.,15.,47.7,55.5,1.45))
    for x,y in studs:
        a=cut(a,add(hole(x-slide,y,entry,43.,49.),pill(x-slide,x,y,throat,43.,49.)))
    for x,y in rails:a=cut(a,pill(x-slide,x,y,3.15,43.,49.))
    for x,y in bolts:a=cut(a,hole(x,y,2.35,43.,47.15))
    return as_one(a)
def housing():
    a=cut(body(),mouth(17.,45.),sealpad(42.5,45.),pilotb(36.75,45.))
    for x,y in rails:
        a=cut(a,hole(x,y,3.6,40.15,45),counter(x,y,2.1,40.15,32.90))
    for x,y in studs:
        # A proposed guided follower cartridge occupies each stepped seat.
        a=cut(a,hole(x,y,6.15,37.8,45.),hole(x,y,6.,15.,40.))
    for x,y in bolts:
        a=cut(a,hole(x,y,5.8,9.,45.))
    return as_one(a)
def tray():
    a=add(shell(44.,91.50),rr(0,9.75,126.,12.5,44.,50.,3.5))
    for s in sides:
        a=add(a,rect(s,70.,87.,39.,77.,44.,63.5,5),wing(s))
        # Without the former knob ears a reversed tray misses BOTH guides.
        # Leave two low integral lands to catch them on the reversed approach.
        a=add(a,rect(s,67.,97.,15.,41.9,44.,51.,4.))
    a=cut(a,inner(57.,93.),mouth(43.,60.),pilotb(43.,58.))
    # One transverse open cut plus extra clearance around fixed screw heads.
    a=cut(a,box(-110,110,42.,66.,42.,roof))
    for x,y in rails:a=cut(a,hole(x,y,6.55,49.,53.8))
    for x,y in studs:
        a=cut(a,hole(x,y,2.1,50.,59.2),cq.Solid.makeCone(2.1,0,1.26,(x,y,59.2),Z))
    for x in (42.,60.):a=cut(a,rr(x,6.,4.,13.,43.,45.2,1.9))
    for x,y in guides:
        if x<0:a=cut(a,hole(x,y,4.035,42.,62.),cq.Solid.makeCone(5.035,4.035,1.0,(x,y,44.),Z))
        else:a=cut(a,rr(x,y,11.,8.07,42.,62.,4.03))
    for x,y in screws:a=cut(a,counter(x,y,1.25,91.5,82.4))
    for s in sides:a=cut(a,capsule(s,79.25,107.,50.,89.,70.5,80.5,4.9,'X'))
    # Accessible underside lightening recesses, keep lands on both sides of the latch.
    a=cut(a,rr(0,88.,140.,33.,43.,53.,6.),rr(-31.,25.,66.,24.,43.,53.,5.))
    return as_one(a)
def follower_body(x,y):
    # The ring reserves the spring return unit, seal and proof sensor. Not a supplier part.
    return cut(hole(x,y,5.90,16.2,37.8),hole(x,y,4.90,19.,39.))
def carrier(x,y):
    # Intentional allowance. Two unselected independent spring-engaged blocking units.
    return cut(hole(x,y,5.65,9.3,43.85),hole(x,y,2.16,30.,45.))
def buildE():
    d=build()
    for k in ['SPACE_pack_gauge','H01_integral_housing','H02_dock_cover']:d.pop(k)
    def put(k,s,g,col):d[k]=(as_one(s),g,col)
    def rise(s):return s.translate((0,0,9))
    put('H01E_receiver',housing(),'housing','88A8B9')
    put('H02C_guide_cover',lidC(),'cover','395A76')
    put('P01E_tray',tray(),'case','168678')
    put('P02_top_plate',rise(lidPlate()),'lid','4CB5A0')
    put('REF_lid_gasket',rise(lidseal()),'lidseal','263B4F')
    for i,(x,y) in enumerate(screws,1):put('REF_lid_screw_'+str(i),rise(flatbolt(x,y)),'lidscrew','D2DEDD')
    for i,(x,y) in enumerate(guides,1):put('REF_guide_'+str(i),guidepin(x,y),'guide','C2D6DE')
    put('SPACE_pack_148x67x30',box(-74.,74.,40.5,107.5,58.5,88.5),'battery','364A59')
    put('SPACE_source_supervisor',rr(-21.,25.5,78.,19.,58.5,85.,2.),'safety','538466')
    for key,za,zb,g in [('fixed',19.15,44.,'socket'),('pack',44.,68.85,'plug')]:
        put('SPACE_SBS_'+key,rr(*port,22.5,12.0,za,zb,1.5),g,'C84F35')
        a,b=(28.25,44.) if key=='fixed' else (44.,60.)
        collar=cut(rr(*port,27.8,16.8,a,b,2.95),rr(*port,22.8,12.3,a-1,b+1,1.55))
        put('SPACE_collar_'+key,collar,g,'223E48')
    put('REF_contact_face_seal',sealpad(42.5,44.),'face','E9A742')
    # Two independent pilot loops with four contact spots. Split at the mated face.
    for ab,z0,z1,group in [('fixed',37.,44.,'pilotbase'),('pack',44.,57.,'pilottop')]:
        a=rr(*pilot,11.7,13.7,z0,z1,1.90)
        for i,(x,y) in enumerate(pads,1):
            a=cut(a,hole(x,y,1.22,z0-.1,z1+.1))
            put('SPACE_pilot_'+ab+str(i),hole(x,y,1.20,z0,z1),group,'F3BD5D')
        put('SPACE_pilot_'+ab,a,group,'3C4E63')
    for i,z in enumerate((-11.,11.),1):put('E0'+str(i)+'_60F',bore(-66,z,9.25,18.,60.),'caps','2878AC')
    put('E03_board',roundbox(-84,-48,63.,64.6,-24.,24.,7),'pcb','328773')
    put('E04_converter',box(-82.7,-57.3,64.6,74.5,-12.7,12.7),'reg','CF812B')
    put('E05_passives',roundbox(-82.,-50.,64.6,73.,14.,22.,2.),'passives','78B5A4')
    put('E06_moved_gate',roundbox(49.,83.,79.,91.,-22.,22.,5),'motorpcb','985E9D')
    put('L01_slide',slideplate(),'slide','ECA240')
    for i,(x,y) in enumerate(studs,1):
        put('L02_stud_'+str(i),stud(x,y,roof,-1),'stud','2D677E')
        put('SPACE_presence_body_'+str(i),follower_body(x,y),'well','324E60')
        put('SPACE_follower_'+str(i),hole(x,y,follower,24.,stand),'follower','13988C')
    for i,(x,y) in enumerate(rails,1):put('L02_guide_screw_'+str(i),stud(x,y,40.15,1),'rail','425E70')
    for i,(x,y) in enumerate(bolts,1):
        put('SPACE_blocker_body_'+str(i),carrier(x,y),'housingbolt','5A5872')
        put('SPACE_blocking_pin_'+str(i),hole(x,y,2.,35.,46.8),'bolt','CF4337')
    return d
attached={'case','lid','lidseal','lidscrew','battery','safety','plug','stud','pilottop'}
def displacement(g,travel=0.,rise=0.,retract=0.):
    if g in attached:return (0,0,rise)
    if g=='slide':return (travel,0,0)
    if g=='bolt':return (0,0,-retract)
    if g=='follower':return (0,0,min(max(0,rise),stroke))
    return (0,0,0)
def pose(d,*args):
    return {k:(s.translate(displacement(g,*args)),g,c) for k,(s,g,c) in d.items()}
def mesh(d):
    data=[]
    for k,(s,g,col) in d.items():
        if g=='vise':continue
        v,t=s.tessellate(.025,.16)
        data.append(dict(name=k,group=g,col=col,xyz=[[round(float(i),4) for i in p] for p in v],tri=t))
    (out.parent/'mesh.json').write_text(json.dumps(data,separators=(',',':')))
if __name__=='__main__':
    d=buildE();print(len(d));mesh(d)
