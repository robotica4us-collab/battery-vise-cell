"""Geometry, sensitivity and fault counterexamples. No control logic or hardware interface."""
from bridge import *
from math import sqrt,hypot,pi
from itertools import product
def passage(e,r,t):
    return 11-sqrt(e*e-t*t)+sqrt(r*r-t*t)
def screening():
    # Chosen sensitivities, all radius errors in mm. Bench operating windows are illustrative.
    rp,rh=2.,2.35
    nominal=passage(6.10,5.,3.70)
    # Impact of sharper effective wear edges taken at 0.10 mm. Centered throat permits earliest escape.
    worn=passage(6.25,4.85,3.85)
    upper=worn-.20-.25
    # pos error at either lock ±.20, indicated travel ±.25, pin +.025 and bore +.05, edge loss .10
    lower=2.025+2.4+.10+.20+.25
    outboard=4.10-.2-.05-.10-2.025
    slot=7.15-.2-3.2-.10-2.025
    assert 4.97<lower<4.98 and 8.57<upper<8.58
    assert lower+.5<6.50<upper-.5
    rows=[]
    for h in [4.70,4.7625,4.80,5.00]:
        for tol in [.12,.15,.20,.25]:
            margin=h/2-.05-2.025-hypot(tol,tol)
            delay=h/2+.05-1.975+tol
            rows.append([h,tol,round(margin,5),round(delay,5),round(4.10-h/2-tol-.05-.10,5),'possible bind' if margin<0 else 'geometric only'])
    archive('registration',['Hole diameter','Error per axis','Min radial entry margin mm','Latest first obstruction mm','Outer web estimate mm','Assessment'],rows)
    # For each pin center the guide slot is always at least 7.15 mm away transversely.
    # The closest other keyhole feature is at least 22 mm away in X over full travel.
    # Below is a separable worst-corner bound for both sides and every intermediate position.
    rows=[]
    for i in range(221):
        t=i*.05; m=min(t-lower,outboard,slot);remaining=upper-t
        rows.append([round(t,2),round(t-4.35,4),round(m,4),round(remaining,4),'in trial range' if m>=.5 and remaining>=.5 else 'outside'])
    archive('motion_window',['Indicated X mm','Nominal beyond bore mm','Minimum flat land bound mm','Before early passage bound mm','With 0.50 mm buffers'],rows)
    corners=[]
    for pe,xe,rp,rh,edge,head,entry,throat in product([-.20,.20],[-.25,.25],[1.975,2.025],[2.30,2.40],[0.,.10],[4.95,5.05],[6.05,6.15],[3.65,3.75]):
        t=6.50+xe
        # Use an independent adverse 0.2 mm head displacement for this comparison.
        land=min(t-pe-rh-edge-rp,outboard,slot)
        escape=passage(entry+edge,head-edge,throat+edge)-.20-t
        assert land>.5 and escape>.5
        corners.append([pe,xe,rp,rh,edge,head,entry,throat,round(land,5),round(escape,5)])
    archive('corners',['Lock offset X','Travel error','Pin radius','Bore radius','Edge loss','Head radius','Entry radius','Throat half width','Land bound at 6.50','Escape margin at 6.50'],corners)
    data={'nominal_full_land':4.35,'nominal_first_pass':nominal,'flat_bound':lower,'escape_bound':upper,'minimum_indicated':lower+.5,'maximum_indicated':upper-.5,'test_position':6.5,'remaining_land':min(6.5-lower,slot,outboard),'remaining_to_escape':upper-6.50,'slot_land':slot,'edge_land':outboard,'nominal_shift_under_spring':.4}
    print(data,flush=True)
    (out/'analysis'/'geometry.json').write_text(json.dumps(data,indent=2))
def tests():
    b=slideplate()
    rows=[]
    # Area by clipping a unit-height face slice of the actual plate. Repeat each end independently.
    for i,(x,y) in enumerate(bolts,1):
        for pos in [0.,.34,.35,.36,.5,1.,3.,4.34,4.35,4.36,5.,5.5,6.,6.5,7.,8.,8.5,9.,9.5,9.51,9.52,10.,11.]:
            a=b.translate((pos,0,0))
            bearing=a.intersect(hole(x,y,2.,45.,46.)).Volume()
            hx,hy=studs[i-1]
            remain=a.intersect(hole(hx,hy,5,45,46)).Volume()
            pin=hole(x,y,2,35,46.80)
            hit=pin.intersect(a).Volume()
            gap=pin.translate((0,0,-3.20)).distance(a)
            if pos>.35:assert hit>1e-5
            else:assert hit<1e-5
            assert (remain>1e-6)==(pos<9.51329),(pos,remain)
            if pos>=4.35:
                assert abs(bearing-4*pi)<1e-5 and abs(gap-.4)<1.e-5
            rows.append([i,pos,round(bearing,6),round(100*bearing/(4*pi),4),round(hit,6),round(gap,6),round(remain,6)])
    archive('overlap',['Side','X mm','Plate over pin mm2','Pin face covered percent','Extended pin collision mm3','Retracted min separation mm','Plate over stud mm2'],rows)
    # One pin stuck high, low or both low, using actual independent CAD members.
    fault=[]
    for x in (0.,.50,6.50,10.,11.):
        a=b.translate((x,0,0))
        for ll,rr in product((0.,3.2),repeat=2):
            cv=[hole(xx,yy,2.,35-z,46.80-z).intersect(a).Volume() for (xx,yy),z in zip(bolts,[ll,rr])]
            blocked=max(cv)>1.e-5
            assert blocked==(x>0.35 and min(ll,rr)==0.)
            fault.append([x,ll,rr,*map(lambda y:round(y,5),cv),'incompatible pose' if blocked else 'pose fits'])
    archive('faults',['X mm','Left drop','Right drop','Left hit mm3','Right hit mm3','Static full-up or full-down pins'],fault)
if __name__=='__main__':screening();tests()
