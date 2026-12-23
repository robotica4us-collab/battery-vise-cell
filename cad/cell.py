"""The whole cell on the table of a VF-4SS.  Units mm.  +X right as you face the machine, +Y back, +Z up, table top = 0, table center X = 0, front edge Y = 0.
make_cell() -> parts in cell coordinates ; shared shapes (vise, drive, cap, rods, blanks) are listed once with the places they go"""
from model2 import *
from model2 import _ns
IN = 25.4
XV = {1: 179.0, 2: -179.0}; ZT = 36.78                          # vise centers, vise screw axis above the table
def vise_pt(i, x, y, z): return (XV[i]-x, -y, z+ZT)             # vise coordinates -> cell
YJ, ZP = 349.8, 61.6+ZT                                         # fixed jaw face, bottom of the part on the jaw steps
BX, BY, BZ = 4.0*IN, 6.0*IN, 1.5*IN; T1, T2 = 1.44*IN, 1.38*IN  # blank ; thickness after Op 1, after Op 2
FLIP = (0.0, 215.0, 60.0); FP, FD, FW = 14.0, 13.0, 25.0        # pivot ; pivot to channel floor, channel depth, half width of the shoe
PX, PY = 5.5*IN, 6.5*IN; TX, TY0, ZB = 370.8, 146.05, 36.0       # stack pitch ; first column, front row, height the blanks sit at
LAY = 3; ROD_H = 126.0; GAPR = 1.5; RODR = 4.0                              # layers, top of the rods, room round a blank
CAP = dict(h=1.5*IN, wall=3.0, gap=2.7, skirt=14.0)
XI = TX-BX/2-26.1                                               # inner ends of the runners. the end stop is bolted to them and the tray is pushed against it
WALL_X, WALL_H = XI-11.2, 150.0
PINX, PINY = 577.5, 62.0                                        # latch pin. the tray and the runners have this hole at the front and at the back
SL, OL = 80.0, 31.75                                            # the left station stands one T-slot nearer the door than the right one and 1.25 in further out : the back left corner stays free for a tool setter, and the station clears the battery end of the left drive
TXL, TYL = TX+OL, TY0-SL                                        # first stack of the left tray, front row
SETTER = (-610.0, 388.6, 31.25, 127.0)                          # such a tool setter in the middle of the last T-slot : x, y, radius, height. An example, 2.5 in across and 5 in tall
RX = 657.0-OL                                                   # outer ends of the runners. the left ones end 657 from the middle, 3 short of the end of the table
X, Y, Z = (1.0,0,0), (0,1.0,0), (0,0,1.0)
_K = _ns('vise.py', 'wires_b.py'); bx, bxy, bxx, tube_ = _K['bx'], _K['bxy'], _K['bxx'], _K['tube_']
def rods():
    """rod places for one tray, measured from the first stack"""
    o = [(c*PX+s*(BX/2+GAPR+RODR), r*PY+q*55.0) for c in (0,1) for r in (0,1) for s in (1,-1) for q in (1,-1)]
    return o+[(c*PX, -PY/2) for c in (0,1)]+[(c*PX, PY/2) for c in (0,1)]+[(c*PX, 1.5*PY) for c in (0,1)]
def cap():
    """cap for one stack : the top is a hollow blank the gripper can hold, the skirt hangs over the top blank. origin = center of the plane that rests on the blank"""
    w, g, t, sk = CAP['h'], CAP['gap'], CAP['wall'], CAP['skirt']; a, b = BX/2, BY/2
    s = fuse(bxy_(-a, a, -b, b, 0, w, 3), bxy_(-a-g-t, a+g+t, -b-g-t, b+g+t, -sk, t, 4)); s = cut(s, bxy_(-a-g, a+g, -b-g, b+g, -sk-1, 0, 1.5)); s = cut(s, bxy_(-a+t, a-t, -b+t, -4, -1, w-t, 2), bxy_(-a+t, a-t, 4, b-t, -1, w-t, 2))
    s = cut(s, [bx(*sorted((q*(a+.4), q*(a+14))), r*55-7.5, r*55+7.5, -sk-2, t+2) for q in (1,-1) for r in (1,-1)], [bx(-7.5, 7.5, *sorted((q*(b+.4), q*(b+14))), -sk-2, t+2) for q in (1,-1)]); return s      # slots for the rods
def bxy_(x0, x1, y0, y1, z0, z1, r):
    """box with round upright corners"""
    return slab(((x0+x1)/2, (y0+y1)/2, z0), Z, X, rrect(-(x1-x0)/2, -(y1-y0)/2, (x1-x0)/2, (y1-y0)/2, r), z1-z0)
def blank(): return bx(-BX/2, BX/2, -BY/2, BY/2, 0, BZ, 0, .5, .5) if False else bx(-BX/2, BX/2, -BY/2, BY/2, 0, BZ)
def part1():
    """after Op 1 : top faced, a pocket and four holes"""
    s = bx(-BX/2, BX/2, -BY/2, BY/2, 0, T1); s = cut(s, bxy_(-32, 32, -52, 52, T1-14, T1+1, 8)); s = cut(s, [cyl((x,y,T1-22), Z, 4.0, 30) for x in (40,-40) for y in (64,-64)]); return cut(s, cyl((0,0,T1-19), Z, 14, 10))
def part2():
    """after Op 2, still standing the way it sits in vise 2 : the pocket is underneath now"""
    s = part1(); q = np.array([1.0,-1.0,-1.0]); s = Sol(s.V*q+np.array([0,0,T1]), s.T, s.F, [(Surf(u.k, Frame(u.f.o*q+np.array([0,0,T1]), u.f.z*q, u.f.x*q), u.R, u.r, u.a), k) for u, k in s.S])
    s = cut(s, bx(-60, 60, -90, 90, T2, T1+1)); s = cut(s, [bxy_(x-6, x+6, -50, 50, T2-8, T2+1, 5.9) for x in (-38, 38)]); s = cut(s, cyl((0,0,T2-9), Z, 22, 20)); return cut(s, [cyl((x,y,T2-24), Z, 4.0, 40) for x in (40,-40) for y in (64,-64)])
def table():
    sl = [68.6+80.0*k for k in range(5)]; p = [(0,-42)]+[(457.2,-42),(457.2,0)]; q = []
    for y in sl[::-1]: q += [(y+8,0),(y+8,-15),(y+14,-15),(y+14,-26),(y-14,-26),(y-14,-15),(y-8,-15),(y-8,0)]
    return slab((-660.4,0,0), X, Y, poly(p+q+[(0,0)]), 1320.8)
def step_jaw(f):
    """soft jaw with a step the part stands on. vise coordinates"""
    g = -YJ if f else -YJ+BY; s = 1 if f else -1; return fuse(bx(-76.2, 76.2, *sorted((g-s*18.42, g)), 36.25, 80.3), bx(-70, 70, *sorted((g-s*1, g+s*5)), 36.25, 61.6))
UX0, UX1 = 27.5, 37.5                                           # uprights of the flip station
def shoe():
    """the flip shoe, channel facing +Y. the pivot is the X axis of this shape"""
    h = BZ/2+.8; t = 8.0; m = FP+FD; ol = poly([(-10,-12),(-10,12),(-4,h+t),(m,h+t),(m,h+3.2),(m-4.5,h),(FP,h),(FP,-h),(m-4.5,-h),(m,-h-3.2),(m,-h-t),(-4,-h-t)][::-1]); s = slab((-FW,0,0), X, Y, ol, 2*FW)
    s = cut(s, cyl((-60,0,0), X, 5.03, 120), cyl((0,0,-40), Z, 2.0, 80)); return cut(s, [cyl((x,-30,z), Y, 4.5, 70) for x in (-13,13) for z in (-13.5,13.5)])
def flip_parts():
    x0, y0, z0 = FLIP; o = {}; H = z0-12
    b = bxy_(-60, 60, 138.6, 238.6, 0, 12, 6); up = lambda s: slab((UX0 if s > 0 else -UX1, y0, 12), X, Y, [('l',(-15,-1),(15,-1)),('l',(15,-1),(15,4)),('l',(15,4),(11,H)),('a',(11,H),(-11,H),(0,H),True),('l',(-11,H),(-15,4)),('l',(-15,4),(-15,-1))], UX1-UX0)
    b = fuse(b, up(1)); b = fuse(b, up(-1)); b = cut(b, cyl((-60,y0,z0), X, 6.0, 120)); hb = [(x,y) for x in (-48,48) for y in (148.6,228.6)]; b = cut(b, [cyl((x,y,-1), Z, 5.15, 20) for x, y in hb]); b = cut(b, cyl((0,y0+16,-1), Z, 2.1, 20)); b = cut(b, cyl((UX1-6,y0,z0-18), X, .75, 10)); o['fbase'] = b
    for k, (x, y) in enumerate(hb): o['fbolt%d' % k] = screw('cap', (x,y,12), mZ, 9.5, 25, 14.3, 9.5, 7.9, 4.5)
    for k, sx in enumerate((1,-1)): o['fbush%d' % k] = turn((sx*(UX0+UX1)/2-5.0,y0,z0), X, [(5.03,0),(5.97,0),(5.97,10),(5.03,10)])
    o['fshaft'] = cut(turn((-38.5,y0,z0), X, [(0,0),(4.6,0),(4.98,.4),(4.98,89.1),(4.6,89.5),(0,89.5)]), cyl((48.0,y0,z0-8), Z, .75, 16), cyl((0,y0,z0-8), Z, 2.0, 16))
    o['fpin'] = cyl((0,y0,z0-11), Z, 1.96, 22); o['fstop'] = turn((0,y0+16,12), Z, [(0,0),(6,0),(6,18.6),(4.8,20.0),(0,20.0)]); return o
def flip_spring():
    """1 mm wire, 8 turns round the end of the shaft : one leg in the upright, one through the shaft. drawn only, not a solid for STEP"""
    x0, y0, z0 = FLIP; m = 8*20; h = [(39.2+8.0*k/m, y0+6.2*math.sin(TAU*k/20+math.pi), z0+6.2*math.cos(TAU*k/20+math.pi)) for k in range(m+1)]; return tube_(np.array([(34.0,y0,z0-18), (38.6,y0,z0-18), (39.1,y0,z0-12)]+h+[(48.0,y0,z0-5.0), (48.0,y0,z0+6.5)]), 1.0, 7)
mZ = (0,0,-1.0)
RB = (XI+30, 460.0, 598.25)                                     # bolts of the runners
def left(s):
    """a thing of the right station, turned half round and moved to where the left station stands"""
    q = np.array([-1.0,-1.0,1.0]); t = np.array([-OL,457.2-SL,0]); return Sol(s.V*q+t, s.T, s.F, [(Surf(u.k, Frame(u.f.o*q+t, u.f.z*q, u.f.x*q), u.R, u.r, u.a), k) for u, k in s.S])
def frame(side):
    """fixed part of one tray station : two runners on the T-slots and an end stop between them. side +1 = right, on the first and the last slot. -1 = left, on the first and the fourth"""
    if side < 0: return frame_left()
    o = {}; a, b = XI, RX
    for k, y in enumerate((68.6, 388.6)):
        L = [(40.0,0),(80.6,0),(80.6,14),(49.0,14),(49.0,26),(40.0,26)]; L = L if k == 0 else [(457.2-u, v) for u, v in L][::-1]; r = slab((a,0,0), X, Y, poly(L), b-a)
        r = cut(r, [cyl((side*x, y, -1), Z, 5.15, 20) for x in RB], [cyl((side*x, y, 4.2), Z, 7.95, 12) for x in RB]); r = cut(r, cyl((a-1 if side > 0 else b-16, 71.3 if k == 0 else 385.9, 7), X, 2.5, 17))
        r = cut(r, cyl((side*PINX, PINY if k == 0 else 457.2-PINY, -1), Z, 5.03, 20))
        o['run%d' % k] = r
        for j, x in enumerate(RB): o['rbolt%d%d' % (k, j)] = screw('cap', (side*x, y, 4.2), mZ, 9.5, 20, 14.3, 9.5, 7.9, 4.5)
    e0, e1 = sorted((side*(XI-9.1), side*(XI-.1))); e = bx(e0, e1, 62, 395, 0, 24); e = cut(e, [cyl((e0-1,y,7), X, 3.3, 12) for y in (71.3, 385.9)]); e = cut(e, [cyl((e0-1 if side > 0 else e0+2.6,y,7), X, 5.5, 7.4) for y in (71.3, 385.9)]); e = cut(e, [cyl((e0-1,y,16), X, 2.1, 12) for y in (100, 228.6, 357)]); o['endstop'] = e
    for j, y in enumerate((71.3, 385.9)): o['ebolt%d' % j] = screw('cap', (side*(XI-2.7), y, 7), (side,0,0), 6, 16, 10, 6, 5, 3)
    o['pin'] = turn((side*PINX, PINY, .5), Z, [(0,0),(4.4,0),(4.98,.8),(4.98,17),(6.5,17),(6.5,22),(5,23.5),(5,40),(9,43),(9,50),(8,51.5),(0,51.5)]); return o
FEET = ((-RX-OL, -RB[2]-OL+20), (-RB[1]-OL-20, -RB[1]-OL+20), (-RB[0]-OL-20.35, -XI-OL))     # the three feet of the left front runner, from x to x
def left_front():
    """front runner of the left station, where it stands. the tray runs 1.6 in in front of the table there, so the rail hangs over the edge and three feet reach back to the first T-slot"""
    a, b = -RX-OL, -XI-OL; r = slab((a,0,0), X, Y, poly([(-40.0,0),(80.6,0),(80.6,14),(-31.0,14),(-31.0,26),(-40.0,26)]), b-a)
    r = cut(r, [bxy_(p[1], q[0], .6, 120, -1, 20, 8) for p, q in zip(FEET, FEET[1:])]); r = cut(r, [cyl((-x-OL, 68.6, -1), Z, 5.15, 20) for x in RB], [cyl((-x-OL, 68.6, 4.2), Z, 7.95, 12) for x in RB])
    return cut(r, cyl((b-16, 457.2-SL-385.9, 7), X, 2.5, 17), cyl((-PINX-OL, PINY-SL, -1), Z, 5.03, 20))
def frame_left():
    """the left station, where it stands. its back runner is a second front runner of the right side, its end stop and pin are the same parts too"""
    f = frame(1); o = {'run0': left(f['run0']), 'run1': left_front(), 'endstop': left(f['endstop']), 'pin': f['pin'].moved((-2*PINX-OL, -SL, 0))}
    for k in f:
        if k[:6] == 'rbolt0' or k[:5] == 'ebolt': o[k] = left(f[k])
    for j, x in enumerate(RB): o['rbolt1%d' % j] = screw('cap', (-x-OL, 68.6, 4.2), mZ, 9.5, 20, 14.3, 9.5, 7.9, 4.5)
    return o
def setter():
    """a table tool setter in the back left corner. stands for the user's own, only for checking the room"""
    x, y, r, h = SETTER; return turn((x,y,0), Z, [(0,0),(r,0),(r,h-34.5),(4,h-34.5),(4,h-8),(6.35,h-8),(6.35,h),(0,h)])
BARS = [(c*PX, r*PY+q*55) for c in (0,1) for r in (0,1) for q in (1,-1)]
TXA, TXB = -BX/2-26, PX+BX/2+26                                 # tray edges, measured from the first stack
def tray():
    """one tray, measured from the first stack, columns going +X : pan, eight bars the blanks stand on, handle"""
    x0, x1, y0, y1 = TXA, TXB, 49.6-TY0, 407.6-TY0; z = 14.0; o = {}; HY = (142-TY0, 315-TY0)
    p = cut(bxy_(x0, x1, y0, y1, z, z+14, 3), bxy_(x0+3, x1-3, y0+3, y1-3, z+3, z+30, 2)); p = cut(p, [bxy_(c*PX-44, c*PX+44, r*PY-30, r*PY+30, z-1, z+5, 6) for c in (0,1) for r in (0,1)])
    sc = rods()+[(x+q, y) for x, y in BARS for q in (30,-30)]; p = cut(p, [turn((x,y,z-.01), Z, [(0,0),(4.2,0),(2.25,1.95),(2.25,5),(0,5)]) for x, y in sc]); p = cut(p, [cyl((PINX-TX, y-TY0, z-1), Z, 5.2, 6) for y in (PINY, 457.2-PINY)], [cyl((x1-5, y, z+8), X, 2.7, 10) for y in HY]); o['pan'] = p
    b = [cut(bx(x-46, x+46, y-7, y+7, z+3, ZB, 0, .5, .5), [cyl((x+q,y,z+2), Z, 1.65, 11) for q in (30,-30)]) for x, y in BARS]; o['bars'] = join(b); o['bar1'] = b[0]
    h = slab((0,0,z+2), Z, X, poly([(x1+.1,135-TY0),(x1+40,135-TY0),(x1+40,322-TY0),(x1+.1,322-TY0),(x1+.1,308-TY0),(x1+26,308-TY0),(x1+26,149-TY0),(x1+.1,149-TY0)]), 12, (), 1, 1); o['handle'] = cut(h, [cyl((x1-.5,y,z+8), X, 2.1, 13) for y in HY]); return o
def rod(): return cut(turn((0,0,17), Z, [(0,0),(4,0),(4,ROD_H-17-2.5),(2,ROD_H-17),(0,ROD_H-17)]), cyl((0,0,16), Z, 1.65, 12))
def wall(side):
    """2 mm sheet between a vise and its tray, half an inch shorter than the tray is deep. the left one ends 4 mm short of the plug in the end of the drive"""
    w = cut(bx(WALL_X, WALL_X+2, 48.6, 395.1, 0, WALL_H), [cyl((WALL_X-1,y,16), X, 2.75, 5) for y in (100, 228.6, 357)]); return w if side > 0 else left(w)
def nose():
    """front end of the spindle. origin = gauge line"""
    return turn((0,0,0), Z, [(35.5,-4),(58,-4),(64,2),(64,34),(82,34),(82,78),(24,78),(22.5,2.5),(35.5,2.5)])
def fan(n=4):
    """chip fan, 260 mm open, 3/4 in shank, in the same kind of holder. origin = gauge line"""
    o = {'hold': holder()}; o['fhub'] = turn((0,0,-172-24), Z, [(0,0),(30,0),(34,4),(34,34),(26,48),(16,60),(9.525,60),(9.525,150),(0,150)]); B = []
    for k in range(n):
        a = TAU*k/n; ca, sa = math.cos(a), math.sin(a); R = lambda p: np.array([p[0]*ca-p[1]*sa, p[0]*sa+p[1]*ca, p[2]]); tw = math.radians(24); s = bx(24, 130, -13, 13, -1.6, 1.6); V = s.V.copy(); V = np.c_[V[:,0], V[:,1]*math.cos(tw)-V[:,2]*math.sin(tw), V[:,1]*math.sin(tw)+V[:,2]*math.cos(tw)-172-8]; V = np.c_[V[:,0]*ca-V[:,1]*sa, V[:,0]*sa+V[:,1]*ca, V[:,2]]
        def fr(u): z = np.array([u.f.z[0], u.f.z[1]*math.cos(tw)-u.f.z[2]*math.sin(tw), u.f.z[1]*math.sin(tw)+u.f.z[2]*math.cos(tw)]); x = np.array([u.f.x[0], u.f.x[1]*math.cos(tw)-u.f.x[2]*math.sin(tw), u.f.x[1]*math.sin(tw)+u.f.x[2]*math.cos(tw)]); q = np.array([u.f.o[0], u.f.o[1]*math.cos(tw)-u.f.o[2]*math.sin(tw), u.f.o[1]*math.sin(tw)+u.f.o[2]*math.cos(tw)-180]); return Surf(u.k, Frame(R(q), R(z), R(x)), u.R, u.r, u.a)
        B.append(Sol(V, s.T, s.F, [(fr(u), q) for u, q in s.S]))
    o['fblade'] = join(B); return o
def holder():
    """the CAT40 end mill holder of the gripper, with the gauge line at 0"""
    s = _G['gcat']; return s.moved((0,0,-_GK['GAUGE']))
def mill():
    """a 2 in face mill, for the two example cuts. origin = gauge line"""
    o = {'hold': holder(), 'mbody': turn((0,0,-128), Z, [(0,6),(23,6),(24,8),(24,34),(16,46),(9.525,46),(9.525,120),(0,120)])}; o['mtip'] = join([bx(16*math.cos(a)+3.5*math.cos(a)-4.5, 16*math.cos(a)+3.5*math.cos(a)+4.5, 19.5*math.sin(a)-4.5, 19.5*math.sin(a)+4.5, -128, -121.5) for a in [TAU*k/5 for k in range(5)]]); return o
_G, _GK = make_g()
if __name__ == '__main__':
    t = time.time(); L = {'cap': cap(), 'blank': blank(), 'part1': part1(), 'part2': part2(), 'table': table(), 'jawF': step_jaw(1), 'jawM': step_jaw(0), 'shoe': shoe(), **flip_parts(), **{'r_'+k: v for k, v in frame(1).items()}, **{'t_'+k: v for k, v in tray().items()}, 'rod': rod(), 'wall': wall(1), 'nose': nose(), **{'fan_'+k: v for k, v in fan().items()}, **{'mill_'+k: v for k, v in mill().items()}}
    for k, s in L.items(): o = s.open() if isinstance(s, Sol) else s.weld().open(); lo, hi = s.V.min(0), s.V.max(0); print('%-12s tris %5d open %d vol %10.1f' % (k, len(s.T), o, s.vol()), lo.round(1).tolist(), hi.round(1).tolist())
    print('%.1f s' % (time.time()-t), 'cap %.0f g in aluminium' % (L['cap'].vol()*2.7e-3), 'blank %.2f lb alu %.2f lb stainless' % (L['blank'].vol()*2.7e-3/453.6, L['blank'].vol()*8e-3/453.6), 'rods', len(rods()))
