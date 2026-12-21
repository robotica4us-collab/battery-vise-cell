"""Check an already isolated, pack-absent state. Tests exclude tools, parts not modeled and cables."""
from module import *
def run():
    d=base()
    stay={k:(s.translate((0,0,7.7 if g=='follower' else 0)),g,c) for k,(s,g,c) in d.items() if g not in attached|{'slide','rail'}}
    plate=d['L01H_slide'][0].translate((11,0,0))
    rows=[]
    for sign,(x,y) in zip(('L','R'),bolts):
        stay.update({sign+'_'+k:v for k,v in move(cartridge(2.65),x,y).items()})
    for x,y in rails:
        # Shaft and head swept envelopes, conservative on axial extents.
        a=add(hole(x,y,2.09,34.15,67),hole(x,y,3,40.15,69),hole(x,y,5.,48.15,74))
        h=collisions(a,{**stay,'slide':(plate,'slide','')})
        print('guide',x,h,flush=True)
        assert not h
        rows.append(['guide withdrawal envelope',x,0,2.65,0])
    for lift in (0,.2,.4,.8,2.5,3.0,8.,12.,20.):
        drop=max(2.65-lift,0.)
        vals={k:((s.translate((0,0,2.65-drop)) if g in ('pinH','linkH','axleH','tipH') else s),g,c) for k,(s,g,c) in stay.items()}
        hits=collisions(plate.translate((0,0,lift)),vals)
        print('slide',lift,hits,flush=True)
        assert not hits
        rows.append(['slide at +11 and followers raised','',lift,round(drop,4),0])
    archive('access',['Condition','Guide X','Lift of plate mm','Pin drop mm','Overlap mm3'],rows)
if __name__=='__main__':run()
