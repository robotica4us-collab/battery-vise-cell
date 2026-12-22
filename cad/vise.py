"""Kurt DX6, simplified from the maker's table, and the helper shapes the other files lean on.  Units mm.

Origin : vise screw axis, at the front end of the vise.  +X = your left as you face the vise, +Y = toward you, +Z = up.
model2.py runs this file first and the others after it in the same namespace.
"""
import math
IN = 25.4
X, Y, Z = (1,0,0), (0,1,0), (0,0,1); mX, mY, mZ = (-1,0,0), (0,-1,0), (0,0,-1)
# ---------------------------------------------------------------- Kurt DX6 (catalog page 12)
HEX = 0.750*IN; HEX_L = 1.46*IN; WAY = 3.000*IN; SCREW_H = 1.448*IN; BED = 2.875*IN-SCREW_H; TABLE = -SCREW_H; DZ = (1.750-1.448)*IN; WAYB = 4.5+DZ       # screw height measured on a real vise. DZ = how far that moved the bed from the first drawing
VISE_L = 16.810*IN; BASE_W = 7.391*IN; JAW_T = 0.725*IN; JAW_H = 1.735*IN; CARR_H = 1.485*IN; FIX_L = 2.312*IN; MOV_L = 4.000*IN
SCREW_L = 18.25*IN; SCREW_R = 0.5*IN                             # Kurt's part DX6-5 : 18-1/4 long with its 3/4 hex, 1"-8 thread, so the jaw moves 1/8 in a turn
# ---------------------------------------------------------------- helper shapes
def bx(x0, x1, y0, y1, z0, z1, r=0.0, c0=0.0, c1=0.0): return slab((0,0,z0), Z, X, rrect(x0,y0,x1,y1,r) if r else poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]), z1-z0, (), c0, c1)
def bxy(x0, x1, y0, y1, z0, z1, r): return slab((0,y1,0), mY, X, rrect(x0,z0,x1,z1,r), y1-y0)          # rounded corners seen from the front
def bxx(x0, x1, y0, y1, z0, z1, r): return slab((x0,0,0), X, Y, rrect(y0,z0,y1,z1,r), x1-x0)          # rounded corners seen from the end
def hexpts(af, rot=0.0): r = af/math.sqrt(3); return poly([(r*math.cos(rot+k*math.pi/3), r*math.sin(rot+k*math.pi/3)) for k in range(6)])
def hexbar(p, d, x, af, h): return slab(p, d, x, hexpts(af), h)
def ringy(x, y0, y1, z, ro, ri, c=0.0):
    b = [(ri,0),(ro,0),(ro,y1-y0),(ri,y1-y0)] if not c else [(ri+c,0),(ro-c,0),(ro,c),(ro,y1-y0-c),(ro-c,y1-y0),(ri+c,y1-y0),(ri,y1-y0-c),(ri,c)]; return turn((x,y0,z), Y, b)
def ringz(x, y, z0, z1, ro, ri, c=0.0):
    b = [(ri,0),(ro,0),(ro,z1-z0),(ri,z1-z0)] if not c else [(ri+c,0),(ro-c,0),(ro,c),(ro,z1-z0-c),(ro-c,z1-z0),(ri+c,z1-z0),(ri,z1-z0-c),(ri,c)]; return turn((x,y,z0), Z, b)
P = {}                                                                                              # name -> solid
def put(n, s): assert n not in P, n; P[n] = s; return s
def vise():
    """simplified DX6 from Kurt's table ; only the front end matters here"""
    L = VISE_L; w = BASE_W/2; sl = -L+152.5
    base = bx(-w, w, -L, 0, TABLE, TABLE+21, 10, 1, 1.5); base = cut(base, [bx(*sorted((s*(75.8-8.33), s*110)), sl-8.33, sl+8.33, TABLE-5, 0, 8.3) for s in (1,-1)])
    base = fuse(base, slab((0,0,TABLE+20), Z, X, poly([(-65,-L+4),(65,-L+4),(65,-3),(42,-3),(42,-L+70),(-42,-L+70),(-42,-3),(-65,-3)]), WAYB-TABLE-20)); base = cut(base, cyl((0,-30,0), Y, 20.2, 40), cyl((0,-L-1,0), Y, 13.6, 80)); put('vbase', base)
    put('vways', cut(bx(-WAY, WAY, -L, 0, WAYB, BED), bx(-26.9, 26.9, -L+85, 5, 0, 40), cyl((0,-L-1,0), Y, 13.6, 100)))
    sup = turn((0,-24,0), Y, [(13,0),(19,0),(19,22.5),(17.5,23.2),(13,23.2)]); sup = fuse(sup, bxy(18, 37.8, -20, -2, -6.5, 4.3, 4), bxy(-37.8, -18, -20, -2, -6.5, 4.3, 4)); sup = cut(sup, [cyl((x,-30,-1), Y, 3.02, 40) for x in (29,-29)]); put('vsup', sup); put('vsups0', screw('cap', (29,-2,-1), mY, 6, 12, 10, 3, 5, 2)); put('vsups1', screw('cap', (-29,-2,-1), mY, 6, 12, 10, 3, 5, 2))
    b = SCREW_L-HEX_L; sc = turn((0,-b,0), Y, [(0,0),(SCREW_R-1.5,0),(SCREW_R,1.5),(SCREW_R,b-.2),(0,b-.2)]); hx = common(hexbar((0,-1,0), Y, X, HEX, HEX_L+1), turn((0,-2,0), Y, [(0,0),(12,0),(12,HEX_L+.8),(9.6,HEX_L+2.2),(0,HEX_L+2.2)])); put('vscrew', fuse(sc, hx))
    f = -L+FIX_L; put('vfix', bx(-WAY, WAY, -L, f, BED, BED+CARR_H)); put('vjawF', bx(-WAY, WAY, f, f+JAW_T, BED, BED+JAW_H)); g = f+JAW_T; part = 6.0*IN; m = g+part
    put('vpart', bx(-50.8, 50.8, g, m, BED+25.4, BED+25.4+38.1)); put('vpar0', bx(-38, 38, g+.5, g+8.5, BED, BED+25.4)); put('vpar1', bx(-38, 38, m-8.5, m-.5, BED, BED+25.4)); put('vjawM', bx(-WAY, WAY, m, m+JAW_T, BED, BED+JAW_H))
    e = m+JAW_T+MOV_L; put('vmov', cut(bx(-WAY, WAY, m+JAW_T, e, BED, BED+CARR_H), [cyl((x,e+5,BED+.94*IN), mY, 5.5, 30) for x in (-1.9375*IN, 1.9375*IN)]))
