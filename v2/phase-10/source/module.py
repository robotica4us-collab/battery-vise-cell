"""DX6 Rev H. Dry cartridge packaging concept only. mm, reference Z 44 on deck.
Supplier shapes, threads, adhesive, optical path and coil interfaces are assumptions.
"""
from bridge import *
from mesh_check import mesh_check
bolts[:]=[(s*46.22,47.66) for s in sides]
def axial(r,a,b):return hole(0,0,r,a,b)
def ann(a,b,z,w):return cut(axial(b,z,w),axial(a,z-1,w+1))
def cone(r1,r2,z,w):return cq.Solid.makeCone(r1,r2,w-z,(0,0,z),Z)
def ring():
    # Bounding annulus at lugs with a split. Not the vendor's actual ring profile.
    a=ann(4.60,8.40,41.45,42.45)
    return cut(a,box(-.75,.75,4.,10,41.,43.))
def shell():
    s=add(axial(6.95,14.30,39.20),axial(7.92,39.2,41.43),axial(3.75,41.43,43.60))
    s=cut(s,ann(3.10,4.,41.68,42.90),ann(6.20,7.50,37.42,38.77))
    s=cut(s,axial(5.75,14.,37.10),axial(2.04,37.0,44),axial(2.40,39.55,40.65))
    return s
def profile(x,pts):
    return cq.Workplane('YZ',origin=(-x,0,0)).polyline(pts).close().extrude(2*x).val()
def lower():
    s=add(axial(6.95,-19.80,14.30),axial(5.70,14.30,20.10))
    s=cut(s,axial(5.05,-20,.80),axial(4.60,.60,17.20),axial(1.06,17.0,20.5))
    return cut(s,cross(1,0,12.40,1.15,-8,8),profile(1.61,[(5.73,-20.1),(5.73,4),(5.32,11),(5.32,20.5),(8,20.5),(8,-20.1)]))
def fx():
    return profile(1.38,[(5.81,-20),(5.81,4),(5.40,11),(5.40,37.05),(5.55,37.05),(5.55,11),(5.96,4),(5.96,-20)])
def makepin(): return add(axial(2,37.1,46.65),axial(3.70,35.30,37.10),axial(.80,14.35,35.30))
def pinx():return cross(1,0,12.40,.75,-3.,3.)
def cutpin():return cross(1,0,12.40,.80,-6.,6.)
def clevis():
    s=cut(axial(3.25,9.40,16.85),axial(2.10,9,14.15),axial(.8,14.35,17.),cross(1,0,12.4,.75,-6.,6.))
    return s
def actuator():return add(cut(axial(5,-19.20,.80),axial(2.15,-5.60,1.)),ann(2.15,3.85,.8,5.80))
def retreat(z,wire):
    ht=15.2-z
    if not wire:return ann(1.15,1.35,20.1,35.3-z)
    # Helical sketch of the active section only. End coils and seating require supplier CAD.
    span=ht-.2;pitch=span/12.5
    path=cq.Wire.makeHelix(pitch,span,1.25)
    q=cq.Workplane('XZ',origin=(0,0,20.20)).center(1.25,0).circle(.10)
    return q.sweep(path.translate((0,0,20.20)),isFrenet=True).val()
def cartridge(z=0,wire=False):
    d={}
    def put(n,p,g,c,move=False):d[n]=(as_one(p.translate((0,0,-z if move else 0))),g,c)
    put('K01_Guide',shell(),'guideH','7293A9')
    put('K02_Cup',lower(),'cupH','476981')
    put('K03_Stop',makepin(),'pinH','E4A439',True)
    put('K04_Link',clevis(),'linkH','BE653E',True)
    put('B01_Coil',actuator(),'coilH','34465B')
    put('B01_Tip',cut(axial(2,-2.,14.),cutpin()),'tipH','92ABB8',True)
    put('B02_Axle',pinx(),'axleH','A8BBC4',True)
    put('B03_Return',retreat(z,wire),'springH','DB773E')
    put('B04_SealSpace',ann(6.20,7.00,37.55,38.64),'sealH','1E3743')
    put('B05_RingSpace',ring(),'ringH','9EABB5')
    put('B06_Flex',fx(),'flexH','299577')
    for n,h in [('UP',35.95),('DOWN',32.75)]:put('B07_'+n,box(-1.25,1.25,4.60,5.40,h-1.,h+1.),'optoH','CE512E')
    return d
def move(d,x,y,h=0):return {k:(p.translate((x,y,h)),g,c) for k,(p,g,c) in d.items()}
def seat(x,y):
    return add(hole(x,y,7.,-25.00,45.),cq.Solid.makeCone(7.,7.37,.48,(x,y,38.72),Z),
               hole(x,y,8,39.2,46.),hole(x,y,8.40,41.40,42.50))
def cover_drill(x,z,r,opening,depth):
    if abs(x)==43 and z==37 and r==2.1:
        return bore(x,z,r,opening-11.50,opening+1)
    return tapY(x,z,r,opening,depth)
def base():
    # Keep identical fasteners. Flat-bottom two upper inner M5 holes only.
    import revb
    old=revb.tapY
    try:
        revb.tapY=cover_drill
        d=buildF()
    finally:
        revb.tapY=old
    d={k:v for k,v in d.items() if v[1] not in ('bolt','housingbolt')}
    d['L01H_slide']=d.pop('L01_slide')
    s,g,c=d.pop('H01E_receiver')
    d['H01H_receiver']=(as_one(cut(s,*[seat(*p) for p in bolts])),g,c)
    return d
