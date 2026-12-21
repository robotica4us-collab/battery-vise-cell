"""DX6 Phase 3, Rev C. Dimensional study only. All positions in assembly mm.
No energized operation. Bought components and contact carriers are keep-outs.
Run this file with Python 3.12 to regenerate CAD, then run test_fit.py.
"""
from revb import *
D=Path(__file__).resolve().parent.parent
for subdir in ('STEP','checks','fit'):(D/subdir).mkdir(exist_ok=True)
zdeck=44.
locks=[(-88.,31.),(88.,31.)]
guides=[(-90.,80.),(90.,94.)]
screws=[(s*x,y) for s in (-1,1) for x,y in [(68.,12.5),(78.7,48.),(78.7,78.),(78.7,105.5)]]
port=(53.,26.)
def rr(x,y,wid,dep,z0,z1,rad):
    return roundbox(x-wid/2,x+wid/2,y-dep/2,y+dep/2,z0,z1,rad,'Z')
def rect(s,a,b,c,d,z0,z1,r):
    return capsule(s,a,b,c,d,z0,z1,r,'Z')
def hole(x,y,r,a,b):return vpin(x,y,r,min(a,b),max(a,b))
def counter(x,y,r,upper,lower):
    return hole(x,y,r,upper+.05,lower).fuse(cq.Solid.makeCone(r,0,r/1.6643,(x,y,lower),(0,0,-1)))
def grid(x,y,ang=90):return [(x+a,y+b) for a,b in pattern(10.5,3,ang)]
def mouth(z0,z1):
    return rr(*port,28.,17.,z0,z1,3.)
def sealpad(z0,z1):
    return cut(rr(*port,35,24,z0,z1,6),rr(*port,30.,19.,z0-1,z1+1,3.5))
def shell(z0,z1):
    a=add(rr(0, (7.5+58)/2,146.,50.5,z0,z1,6.),
               rr(0,(34.5+112.5)/2,165.,78.,z0,z1,7.))
    return cut(a,*[hole(x,y,13.5,z0-1,z1+1) for x,y in locks])
def inner(z0,z1):
    return add(rr(0,31.,136.,36.,z0,z1,4.),rr(0,74.,151.,70.,z0,z1,4.),
               *[hole(x,y,3.,z0,z1) for x in (-73.,73.) for y in (41.5,106.5)])
def baseC():
    # All receiver and connector details are milled in the existing TOP setup.
    # The electrical insert is a potted volume only. Its detailed fastening is open.
    a=body()
    # A lead exit into the side bay, relieved below the sealed insert.
    a=cut(a,mouth(17.,45.),sealpad(42.5,45.))
    for x,y in locks:
        a=cut(a,hole(x,y,13.,39.,46),hole(x,y,7.035,32.,45.))
        a=cut(a,*[counter(x1,y1,.8,39.,34.45) for x1,y1 in grid(x,y)])
    return a
def lidC():
    # Replacing the earlier islands allows a straight, guided extraction.
    a=cut(skin(),box(-110,110,68.,120.,44.,55.))
    for x,y in guides:a=cut(a,hole(x,y,4.005,33.7,45.))
    return a
def wing(s):
    # Front cheeks support a round locating hole and a transverse relief slot.
    g=rect(s,74.5,99.,68.,106.,44.,61.,6)
    return g
def shellC():
    a=add(shell(44.,82.50),rr(0,9.75,126.,12.5,44.,50.,3.5))
    for s in (-1,1):
        a=add(a,rect(s,61.,101.7,14.5,49.,44.,50.,7),wing(s))
    a=cut(a,inner(48.,84.),mouth(43.,50.))
    # Two pressure relief channels on the dirty side, open at the rear.
    # They stop short of the face seal and need a wet-chip test.
    a=cut(a,*[rr(x,6.,4.,13.,43.,45.2,1.9) for x in (42.,60.)])
    for x,y in locks:
        a=cut(a,hole(x,y,7.035,42.,53.))
        for xx,yy in grid(x,y):
            a=cut(a,hole(xx,yy,1.2,42,52),hole(xx,yy,2.2,43.,46.5))
    for x,y in guides:
        if x<0:a=cut(a,hole(x,y,4.32,42.,62.))
        else:a=cut(a,rr(x,y,11.,8.64,42,62,4.3))
    for x,y in screws:a=cut(a,counter(x,y,1.25,82.5,73.4))
    # Open side purchase, shallow radiused scallop. The rim above is continuous.
    for s in (-1,1):
        a=cut(a,capsule(s,79.25,107.,50.,89.,61.5,71.5,4.9,'X'))
    return a
def lidPlate():
    a=shell(83.,86.)
    for x,y in screws:
        a=cut(a,hole(x,y,1.7,82,87),cq.Solid.makeCone(1.7,3.35,1.65,(x,y,84.4),Z))
    return a
def lidseal():
    a=cut(shell(82.5,83.),inner(82.,83.5))
    a=cut(a,*[hole(x,y,1.8,82.,84.) for x,y in screws])
    return a
def flatbolt(x,y):
    top=85.90
    sh=add(hole(x,y,1.22,top-10,top-1.46),
        cq.Solid.makeCone(1.5,3.0,1.5,(x,y,top-1.50),Z))
    return cut(sh,cq.Workplane('XY',origin=(x,y,top-.95)).polygon(6,2./math.cos(math.pi/6)).extrude(1.1).val())
def guidepin(x,y):
    return add(hole(x,y,3.995,34.,57.50),cq.Solid.makeCone(3.995,2.50,1.5,(x,y,57.50),Z))
def cam(x,y):
    # Receiver gauge. The rotational profile and actual engagement are excluded.
    a=add(hole(x,y,12.47,39.,44.),hole(x,y,6.99,35.,39.05))
    a=cut(a,hole(x,y,3.30,34.,45.))
    for xx,yy in grid(x,y):a=cut(a,hole(xx,yy,1.2,38.,46.),hole(xx,yy,2.1,41.50,45.))
    return a
def turn(x,y):
    # Catalog keep-out with nominal spindle, upper flange and representative knob.
    a=add(hole(x,y,12.5,50,56.5),hole(x,y,6.99,44.05,50.1),
        hole(x,y,2.49,34.5,48),hole(x,y,7.,56.4,58.),hole(x,y,10.,58.,69.))
    # Profile recesses represent grip and witness mark only.
    a=cut(a,*[hole(x+p,y+q,0.60,58.,70.) for p,q in pattern(10.32,24,0)])
    a=cut(a,box(x-1,x+1,y+.8,y+11,68.4,70.))
    for xx,yy in grid(x,y):a=cut(a,hole(xx,yy,.82,49.,53.))
    return a
def smallscrew(x,y,top,down):
    sign=-1 if down else 1
    return add(hole(x,y,1.95,top,top+2*sign),hole(x,y,.78,top+1.95*sign,top+7*sign))
def stages():
    data=build()
    data.pop('SPACE_pack_gauge')
    data['H01C_receiver_body']=data.pop('H01_integral_housing')
    data['H02C_guide_cover']=data.pop('H02_dock_cover')
    def put(k,s,g,col):data[k]=(as_one(s),g,col)
    put('H01C_receiver_body',baseC(),'housing','86A8BB')
    put('H02C_guide_cover',lidC(),'cover','365872')
    put('P01_cartridge',shellC(),'case','11887D')
    put('P02_top_plate',lidPlate(),'lid','39A692')
    put('REF_lid_seal',lidseal(),'lidseal','203939')
    for i,(x,y) in enumerate(screws,1):put('REF_M3_lid_'+str(i),flatbolt(x,y),'lidscrew','BECFD0')
    for i,(x,y) in enumerate(locks,1):
        put('SPACE_quarter_turn_'+str(i),turn(x,y),'clamp','D8A358')
        put('SPACE_cam_seat_'+str(i),cam(x,y),'seat','72848B')
        for j,(xx,yy) in enumerate(grid(x,y),1):
            put('REF_M2_top_%d_%d'%(i,j),smallscrew(xx,yy,44.5,False),'upperfix','697D8A')
            put('REF_M2_seat_%d_%d'%(i,j),smallscrew(xx,yy,43.5,True),'lowerfix','DADFE3')
    for i,(x,y) in enumerate(guides,1):put('REF_guide_'+str(i),guidepin(x,y),'guide','BDD0D8')
    # Solid block includes the supplier PCM. Leads must exit into the rear service bay.
    put('SPACE_protected_pack_148x67x30',box(-74.,74.,40.5,107.5,49.5,79.5),'battery','364A59')
    put('SPACE_isolation_electronics',rr(-21.,25.5,78.,19.,49.5,76.,2.),'safety','538466')
    # Serviceable carrier envelopes, dry side. The red halves are a split mated
    # envelope. There is no assertion of contact depth, mate timing or sealing.
    for key,za,zb,g in [('fixed',19.15,44.,'socket'),('pack',44.,68.85,'plug')]:
        put('SPACE_SBS_'+key,rr(*port,22.5,12.0,za,zb,1.5),g,'C84F35')
        a,b=(28.25,44.) if key=='fixed' else (44.,51.)
        collar=cut(rr(*port,27.8,16.8,a,b,2.95),rr(*port,22.8,12.3,a-1,b+1,1.55))
        put('SPACE_collar_'+key,collar,g,'223E48')
    put('REF_contact_face_seal',sealpad(42.5,44.),'face','E9A742')
    return data
moving={'case','lid','lidseal','lidscrew','clamp','upperfix','battery','safety','plug'}
def exportC(d):
    kit=[k for k,(s,g,c) in d.items() if g!='vise']
    cassette=[k for k in kit if d[k][1] in moving]
    jobs={}
    for k in ('H01C_receiver_body','H02C_guide_cover','P01_cartridge','P02_top_plate','H03_drive_hub'):
        path=D/'STEP'/(k+'.step')
        d[k][0].exportStep(str(path));jobs[path]=[k]
    for key,keys in [('DX6-V2-Phase3-C',kit),('Removable-cartridge',cassette),('Fixed-drive',[k for k in kit if k not in cassette]),('DX6-vise-reference',[k for k in d if k not in kit])]:
        path=D/'STEP'/(key+'.step')
        a=cq.Assembly(name=key)
        for k in keys:
            s,g,col=d[k];a.add(s,name=k,color=cq.Color(*[int(col[i:i+2],16)/255 for i in (0,2,4)]))
        a.export(str(path));jobs[path]=keys
    return jobs
if __name__=='__main__':
    data=stages();exportC(data);print('Solids',len(data))
