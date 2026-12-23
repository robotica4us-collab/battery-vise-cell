"""A 3D print of the vise drive's mounting side : the back of the housing with its two arms, drawn at the height the drive will sit.
Print it before you cut any metal and slide it on each vise.   python3 fit_gauge.py      writes ../step/fit_gauge/DX6_fit_gauge.stl and .step

Arms 0.2 mm further apart than the real ones, so a print that comes out a little tight still goes on.  The front face goes flat on the print bed.
"""
import os, sys, struct, tempfile
from model2 import *
import stepwrite, brep as _br
from stepwrite import Step, brep
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), 'step', 'fit_gauge')
P, K = make_b(); bx, bxy, slab, cyl, fuse, cut, poly = (K[k] for k in ('bx', 'bxy', 'slab', 'cyl', 'fuse', 'cut', 'poly')); X, Y, Z, mY = K['X'], K['Y'], K['Z'], K['mY']
BY0, REL, BED, DZ = K['BY0'], K['REL'], K['BED'], K['DZ']
T = 8.0                                                         # plate thickness
SIDE = 0.2                                                      # extra room at each arm
HOLE = 12.5                                                     # round hole over the vise's 3/4 hex, 22 mm across the corners
def gauge():
    g = slab((0,BY0+T,0), mY, X, K['rr4'](-K['BX'], -K['BZ'], K['AX1'], K['BZ'], 6, 2, 0, 6), T)      # the housing's outline, cut off where the left arm ends
    lx = K['LIP'][0]; g = cut(g, bx(-lx, lx, BY0-1, REL, -60, 60))         # the housing's back is relieved between the ledges
    g = cut(g, cyl((0,-5,0), Y, HOLE, 30), bxy(26, 66, -5, 30, -32, 32, 6), bxy(-66, -26, -5, 30, -32, 32, 6))   # look through at the casting
    g = cut(g, slab((0,30,0), mY, X, poly([(94,-16),(104,-22),(104,-10)]), 40))   # the notch goes to your left, on the battery side
    for s in (1, -1): g = K['arm_b'](g, s, SIDE); g = fuse(g, cyl((s*K['HX'],-5.75,BED), Z, 4.0, K['AZ1']-1-BED))       # pads at the bed, where the height screws will stand
    return clean(g)
def write_stl(path, s):
    V = np.c_[s.V[:,0], s.V[:,2], BY0+T-s.V[:,1]]; V -= V.min(0)      # front face down, arms up
    with open(path, 'wb') as f:
        f.write(b'DX6 vise drive fit gauge, millimeters'.ljust(80, b' ')); f.write(struct.pack('<I', len(s.T)))
        for t in s.T: p = V[t]; n = np.cross(p[1]-p[0], p[2]-p[0]); l = np.linalg.norm(n); f.write(struct.pack('<12fH', *(n/l if l > 0 else n), *p.ravel(), 0))
    return V.max(0)
if __name__ == '__main__':
    g = gauge(); assert not g.open(), g.open(); lo, hi = g.box(); os.makedirs(OUT, exist_ok=True)
    size = write_stl(OUT+'/DX6_fit_gauge.stl', g)
    b = brep(g, 'fit_gauge'); f = Step('DX6 vise drive fit gauge, print before cutting'); f.head(); f.part('DX6_fit_gauge', [b], (.95,.55,.2)); p = OUT+'/DX6_fit_gauge.step'; f.save(p)
    m = _br.StepModel(p); vols = [_br.volume(*(lambda w: (w[0], w[2]))(_br.mesh_solid(m.solid(s_)))) for nm, col, sols in m.parts() for s_ in sols]
    print('fit gauge %.1f x %.1f x %.1f mm in the printer, %.0f cm3, STEP reads back %.4f%% off' % (*size, g.vol()/1e3, 100*(vols[0]/g.vol()-1)))
    S = {k: (v if isinstance(v, Sol) else v.weld()) for k, v in P.items() if k[0] == 'v' and k != 'vent'}
    print('on the vise it touches', [(k, round(float(v), 2)) for k in S for v in [overlap(g, S[k])] if v > .05] or 'nothing')
