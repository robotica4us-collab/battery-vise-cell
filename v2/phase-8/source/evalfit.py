"""Dimensional evidence for the layout and access plan. CAD intersections are geometry only."""
from module import *
def test(d):
    slidebody=d['L01H_slide'][0]
    layout=[]
    for x,y in [(48.,46.85),(46.75,46.15),(46.22,47.66)]:
        for flat in [False,True]:
            seat1=seat(x,y)
            mx=add(seat1,hole(x,y,8.455,41.40,42.50))
            tap=tapY(43,37,2.1,plate,13.25) if not flat else cover_drill(43,37,2.1,plate,13.25)
            disc=hole(58,54,3.60,40.15,45)
            gap=[mx.distance(disc),mx.distance(sealpad(42.5,44)),mx.distance(tap),mx.distance(bore(43,37,2.5,plate-(11.5 if flat else 13.25),plate+1))]
            row=[x,y,'flat 11.5' if flat else 'drill 13.25',*[round(v,4) for v in gap],round(y-42.75-2.35,3)]
            print(row,flush=True)
            layout.append(row)
    archive('layout',['Abs X','Y','M5 form','Guide web','Seal pocket web','Drill gap','Conservative thread major gap excluding tip','Slide hole to edge'],layout)
    assert min(layout[-1][3:])>1.
    dct={k:v for k,v in d.items() if v[1] not in attached|{'slide','rail'}}
    clear=[];sweep=[]
    for x,y in bolts:
        sign=1 if x>0 else -1
        f=seat(x,y);z=cartridge()
        for gs in [('motor','motor_mount'),('bank',),('lid_bolts',),('socket',),('guide',),('hub',),('seal',),('rail',),('pcb','reg','boost','passives','motorpcb')]:
            low,k=min((f.distance(a),n) for n,(a,g,c) in d.items() if g in gs)
            clear.append([x,k,round(low,4)])
        print(clear[-9:],flush=True)
        shelf=box(sign*50-1.5,sign*50+1.5,y,67,-25,-22)
        assert not collisions(shelf,d),collisions(shelf,d)
        sweep.append([x,'straight tail reservation 3 x 3 mm',0,0.])
        m=move(z,x,y)
        for k,(s,g,c) in m.items():assert not collisions(s,d),(x,k,collisions(s,d))
        sweep.append([x,'locked versus surroundings',0,0.])
        # Full solid sweep, excluding deformed seal and free wire. Other side remains.
        q=add(hole(x,y,6.95,-20,39.2+66),hole(x,y,7.92,39.2,41.43+66),hole(x,y,3.75,41.43,46.65+66))
        a={**dct,**move(z,-x,y)}
        assert not collisions(q,a),collisions(q,a)
        sweep.append([x,'66 mm vertical swept envelope after access',66,0.])
        for obj,s,h,tag in [('K01_Guide',slidebody,4,'slide in place'),('K01_Guide',m['B05_RingSpace'][0],.5,'ring retained'),('K03_Stop',slidebody.translate((.50,0,0)),0,'single raised stop vs 0.50 travel')]:
            val=clashing(m[obj][0].translate((0,0,h)),s)
            assert val>0,(tag,val)
            sweep.append([x,tag,h,val])
        for travel,drop in [(0.,0.),(0.,3.2),(6.5,3.2),(6.5,2.65),(11.,2.65),(11.,3.2)]:
            t=slidebody.translate((travel,0,0));moved=move(cartridge(drop),x,y)
            assert not collisions(t,moved)
            sweep.append([x,'slide %g mm / down %g mm'%(travel,drop),0,0.])
    archive('clearances',['X','Nearest in group','Seat to component mm'],clear)
    archive('service',['X','Test','Lift Z mm','Intersection mm3'],sweep)
    return d
if __name__=='__main__':test(base())
