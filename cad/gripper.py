"""Radio gripper for a CAT40 carousel, rev A.  Runs after vise.py in the same namespace.  Units mm.

Origin : spindle axis, underside of the body.  X = the way the jaws move, Z = up to the spindle, -Y = the side with the clear cover.
Drive  : DAMIAO DM-J4310-2EC joint -> 48T/33T gears -> 8 mm screw, left and right hand, 2 mm lead -> two jaws on MGN12 rails.  The screw holds by itself.
Each jaw has its own full-length rail, so the two slides pass beside each other.  Jaw B is jaw A turned half round.
"""
GX = dict(body=(-45.2, 54.0), y=32.0, top=108.0)
ZS, ZM = 6.5, 47.0                                              # screw axis, joint axis
Z1G, Z2G = 48, 33                                               # gear on the joint, gear on the screw, module 1
XW0, XW1 = -45.2, -39.7                                         # wall the joint bolts to
XG0, XG1 = -51.9, -45.7                                         # gear faces
TP, TN = 1.5875, 28                                             # serrations under the slide and on top of the finger : 1/16 in pitch, 90 degrees, like a lathe's top jaws. how many teeth a finger can go in
FC = lambda n=0: 55.5-TP*n                                      # pad face from the slide's center with the finger n teeth in. 0 holds 3.6 to 5.1 in, every tooth on both sides takes off 1/8 in, 28 holds 0.1 to 1.6 in
STOPL = 5.5                                                     # length of the stop ring : jaws stop 10.25 mm in from the middle
STK = 10.0                                                      # each slide moves this far either way
PADZ, LEGB = -111.0, 14.0                                       # pad axis, radius of the finger's end
ZPL = (-27.0, -13.0)                                            # slide plate
GAP_F = 6.5                                                     # how far the body can float up
GAUGE = GX['top']+GAP_F+10+2+66.7                               # gauge line of a 2.63 in long end mill holder
RTY = 18.5                                                      # rails
COV_S = [(x, z) for x in (-33, 5, 43) for z in (14.2, 99.8)]
BOT = .6                                                        # the boss and its cover stay this far above the body's underside
def boss_yz(x0, x1, r=30.5, w=24.0, t=14.0):
    """boss over the gears seen from the end, one outline : wide below, round over the joint, a flat lug on top for two screws"""
    c = (0,ZM); f = 3.2; q = r+f; za = ZM-math.sqrt(q*q-(w+f)**2); zb = ZM+math.sqrt(q*q-(t+f)**2); ca, cb = (w+f, za), (t+f, zb)      # f : the four inside corners, for a 1/4 in cutter
    on = lambda p: (p[0]*r/q, ZM+(p[1]-ZM)*r/q); m = lambda p: (-p[0], p[1]); pa, pb = on(ca), on(cb)
    return slab((x0,0,0), X, Y, [('l',(-w,BOT),(w,BOT)),('l',(w,BOT),(w,za)),('a',(w,za),pa,ca,False),('a',pa,pb,c,True),('a',pb,(t,zb),cb,False),('l',(t,zb),(t,81)),('l',(t,81),(-t,81)),('l',(-t,81),(-t,zb)),('a',(-t,zb),m(pb),m(cb),False),('a',m(pb),m(pa),c,True),('a',m(pa),(-w,za),m(ca),False),('l',(-w,za),(-w,BOT))], x1-x0)
def hull_yz(x0, x1, r1, r2, ybot=0.0):
    """gear pocket seen from the end, one outline : round over the joint, straight walls below"""
    a = ZM-math.sqrt(r1*r1-r2*r2); return slab((x0,0,0), X, Y, [('l',(-r2,ybot),(r2,ybot)),('l',(r2,ybot),(r2,a)),('a',(r2,a),(-r2,a),(0,ZM),True),('l',(-r2,a),(-r2,ybot))], x1-x0)
def g_body():
    x0, x1 = GX['body']; h = GX['y']; b = bx(x0, x1, -h, h, 0, GX['top'], 2, .8, .8); b = fuse(b, boss_yz(-52.6, x0+3))
    b = cut(b, hull_yz(-54, XW0, 28.4, 18.9, -2))                                                                 # gear pocket, open at the bottom
    b = cut(b, bxy(XW1, 49.6, -h-1, 28.9, 17.5, 96.5, 5)); b = cut(b, bxy(-42.6, 51.9, -h-1, -29, 11, 103, 6))          # battery and joint chamber, ledge for the cover
    b = cut(b, cyl((XW1+3.7,-h-1,21.2), Y, 5.0, h+1+28.4))                                                              # corner relief, so the joint sits flat on the wall
    b = cut(b, bx(XW1, 47, -10.2, 10.2, -1, 14.5, 4.1)); b = cut(b, cyl((-60,0,ZS), X, 4.5, 130))                                   # nut channel, bush bores
    b = cut(b, cyl((-50,0,ZM), X, 18.4, 20)); b = cut(b, [cyl((-50,25*math.cos(a),ZM+25*math.sin(a)), X, 1.65, 20) for a in [math.radians(30+60*k) for k in range(6)]])
    b = cut(b, [turn((XW0-.01,25*math.cos(a),ZM+25*math.sin(a)), X, [(0,0),(3.1,0),(1.64,1.46),(0,1.46)]) for a in [math.radians(30+60*k) for k in range(6)]])
    b = cut(b, [cyl((x,s*RTY,-1), Z, 1.25, 9) for x in (-33.2,-8.2,16.8,41.8) for s in (1,-1)]); b = cut(b, [cyl((x,-30,z), Y, 1.05, 8) for x, z in COV_S])
    b = cut(b, [cyl((sx*16.3,sy*16.3,98.2), Z, 2.1, 12) for sx in (1,-1) for sy in (1,-1)]); b = cut(b, [cyl((*q,GX['top']-5), Z, 4.4, 6) for q in ((23,0),(-23,0),(0,23),(0,-23))])
    b = cut(b, cyl((*CHG, 90), Z, 3.75, 20))                                                                        # M8 x 0.5 for the charging socket
    return cut(b, [cyl((-53,y,z), X, 1.05, 6.5) for y, z in GCOV_S])
CHG = (44.0, -12.0)                                             # charging socket, in the top wall over the battery
GCOV_S = [(10,77.8),(-10,77.8),(21.4,10),(-21.4,10)]
def g_gcover():
    c = boss_yz(-54.6, -52.6); return cut(c, [cyl((-60,y,z), X, 1.35, 10) for y, z in GCOV_S])
def g_window(): w = bxy(-42.4, 51.7, -32, -29, 11.2, 102.8, 5.8); return cut(w, [cyl((x,-40,z), Y, 1.35, 20) for x, z in COV_S], [turn((x,-32.01,z), Y, [(0,0),(2.6,0),(1.34,1.26),(0,1.26)]) for x, z in COV_S])
def g_shank():
    z0 = GX['top']+GAP_F; s = turn((0,0,z0), Z, [(0,0),(30.2,0),(31,.8),(31,9.2),(30.2,10),(9.525,10),(9.525,59),(8.5,60),(0,60)]); s = cut(s, bx(-15, 15, 7.3, 15, z0+25, z0+38))
    s = cut(s, [cyl((sx*16.3,sy*16.3,z0-1), Z, 3.02, 20) for sx in (1,-1) for sy in (1,-1)]); s = cut(s, [cyl((sx*16.3,sy*16.3,z0+5.3), Z, 5.3, 20) for sx in (1,-1) for sy in (1,-1)]); return cut(s, [cyl((*q,z0-1), Z, 4.4, 5) for q in ((23,0),(-23,0),(0,23),(0,-23))])
BLK_S = [(x+dx, RTY+dy) for x in (-17.5,17.5) for dx in (-7.5,7.5) for dy in (-10,10)]                # screws into the rail blocks
in_slot = lambda x, y: y < 14
FSY, FSX = 8.5, (-17.0, 0.0, 17.0, 34.0, 51.0)                   # line of the finger screws, and their holes in the slide. the finger's slot is two spaces long, so two of them are always in it
FYA, FYB, SWALL = .4, 16.9, 17.2                                # the finger's foot stays on its own side of the middle, so the two feet can pass each other. wall of the slide's slot
NSY = 1.9                                                       # screw into the nut block
ZR, ZT = -19.95, .6                                             # roots of the slide's teeth, height of a tooth
def teeth(x0, x1, z, zb, c, ks=None):
    """saw outline (x, z) between x0 and x1 : crests at z over c + k pitches, valleys ZT lower, down to zb. crests and valleys are 0.19 flat. ks : first and last crest, flat at the valley past them"""
    f = (TP-2*ZT)/4; Q = [(x0,zb),(x1,zb)]; k1 = math.floor((x1-c)/TP); k0 = math.ceil((x0-c)/TP); up = []
    for k in (range(ks[0], ks[1]+1) if ks else range(k0-1, k1+2)):
        q = c+k*TP; up += [(q-f-ZT,z-ZT),(q-f,z),(q+f,z),(q+f+ZT,z-ZT)]
    up = np.array(up); g = lambda x: float(np.interp(x, up[:,0], up[:,1])); mid = [tuple(p) for p in up if x0+.05 < p[0] < x1-.05]; return poly(Q+[(x1,g(x1))]+mid[::-1]+[(x0,g(x0))])
def polyr(Q, R):
    """straight outline with some corners rounded. R : corner number -> radius"""
    Q = [np.array(q, float) for q in Q]; n = len(Q); E = []
    for i, p in enumerate(Q):
        if i not in R: E.append((p, p, None)); continue
        a, b = unit(Q[i-1]-p), unit(Q[(i+1) % n]-p); h = math.acos(float(np.clip(a@b, -1, 1)))/2; t = R[i]/math.tan(h); E.append((p+a*t, p+b*t, p+unit(a+b)*R[i]/math.sin(h)))
    S = []
    for i, (p, q, c) in enumerate(E):
        if c is not None: S.append(('a', tuple(p), tuple(q), tuple(c), bool((p-c)[0]*(q-c)[1]-(p-c)[1]*(q-c)[0] > 0)))
        S.append(('l', tuple(q), tuple(E[(i+1) % n][0])))
    return S
def slide_a():
    """slide plate of jaw A at its middle position. teeth across the slot's ceiling, a clear channel over them for the screws, five threads for the finger"""
    z0, z1 = ZPL; p = slab((0,0,z0), Z, X, polyr([(-31,2.2),(10.6,2.2),(10.6,-1.6),(68,-1.6),(70,.4),(70,14),(66,20),(36,20),(36,31.2),(34,33.2),(-29,33.2),(-31,31.2)], {1: 1.65, 7: 4.1}), z1-z0)
    p = cut(p, slab((0,SWALL,0), mY, X, teeth(-40, 80, ZR, z0-1, FC()), SWALL+6)); p = cut(p, bx(-41, 81, 5.4, 11.6, z0-2, ZR+.05), bx(-42, 82, -7, .15, z0-3, ZR+.25)); p = cut(p, bx(12.95, 28.05, -9, 5.6, z1-1, z1+2, 1.65), bx(-41, 9.2, -5, 4.9, z1-1.15, z1+2, 1.65))      # seat for this jaw's nut, and a step so the other jaw's nut can pass
    p = cut(p, [cyl((x,y,z0-1), Z, 1.65, 20) for x, y in BLK_S]); p = cut(p, [cyl((x,y,z0-1), Z, 3.0, 8.5) for x, y in BLK_S if not in_slot(x, y)]); p = cut(p, [turn((x,y,ZR+.04), Z, [(0,0),(2.9,0),(1.64,1.26),(0,1.26)]) for x, y in BLK_S if in_slot(x, y)])
    p = cut(p, [cyl((x,FSY,z0), Z, 2.1, 20) for x in FSX]); p = cut(p, cyl((19.5,NSY,z0-1), Z, 3.05, ZR+.05-z0+1)); return cut(p, cyl((19.5,NSY,z0), Z, 1.65, 20), turn((19.5,NSY,ZR+.04), Z, [(0,0),(2.95,0),(1.64,1.31),(0,1.31)]))
def finger_a(c):
    """7075. foot with teeth on top and one long slot, leg down to the pad. above the slides' underside the leg is cut back to its own half"""
    z0 = ZPL[0]; a, b = c-42.4, c+17; f = slab((0,FYB,0), mY, X, teeth(a, b, ZR-.05, z0, c, (-26, 9)), FYB-FYA); f = cut(f, bx(a-1, b+1, 15.0, FYB+1, ZR-ZT-.25, ZR+3))      # no teeth beside the slot's wall, the cutter for the slide's teeth can't get into that corner
    f = cut(f, obz(c-36, c-2, FSY, z0-1, z0+9, 2.75)); f = cut(f, obz(c-36, c-2, FSY, z0-1, z0+3.6, 4.6))
    leg = slab((c+3,0,0), X, Y, [('l',(-14,z0+2.2),(-14,PADZ)),('a',(-14,PADZ),(14,PADZ),(0,PADZ),True),('l',(14,PADZ),(14,z0+2.2)),('l',(14,z0+2.2),(-14,z0+2.2))], 15); leg = common(leg, slab((0,0,PADZ-20), Z, X, poly([(c+2,-14.5),(c+11.5,-14.5),(c+20,-6),(c+20,15),(c+2,15)]), 130)); leg = cut(leg, bx(c, c+20, -20, FYA+.1, z0-.6, z0+9)); f = cut(fuse(f, leg), slab((0,0,PADZ-20), Z, X, poly([(c+16,-20),(c+20,-20),(c+20,19),(c+7,19),(c+16,10)]), 130))      # the end and its 45 degree corner, foot and leg in one cut : the corner sets how far across the parked gripper is
    f = cut(f, cyl((c+2,0,PADZ), X, 5.02, 30)); f = cut(f, cyl((c+2,0,PADZ), X, 12.4, 5.2), cyl((c+13.6,0,PADZ), X, 8.2, 10))
    return cut(f, cyl((c+10.4,0,PADZ-16), Z, 1.65, 12))                                  # M4, tap drill
def obz(xa, xb, y, z0, z1, r):
    """round-ended slot along X"""
    return slab((0,0,z0), Z, X, [('l',(xa,y-r),(xb,y-r)),('a',(xb,y-r),(xb,y+r),(xb,y),True),('l',(xb,y+r),(xa,y+r)),('a',(xa,y+r),(xa,y-r),(xa,y),True)], z1-z0)
def pad_a(c):
    h = turn((c,0,PADZ), X, [(0,0),(11.9,0),(12.4,.5),(12.4,3),(4.98,3),(4.98,13.2),(4.5,13.6),(0,13.6)]); h = cut(h, [bx(c-1, c+.8, -20, 20, PADZ+z-.6, PADZ+z+.6) for z in range(-9, 10, 3)]); h = cut(h, [turn((c+10.4,0,PADZ+q*5.0), (0,0,-q), [(0,0),(1.5,0),(.3,1.04),(0,1.04)]) for q in (1,-1)]); return cut(h, cyl((c+6,0,PADZ), X, 1.65, 10))      # M4, tap drill
def half(s):
    """turned half round about the spindle axis"""
    q = np.array([-1.0,-1.0,1.0]); return Sol(s.V*q, s.T, s.F, [(Surf(u.k, Frame(u.f.o*q, u.f.z*q, u.f.x*q), u.R, u.r, u.a), k) for u, k in s.S])
def spring(x, y, z0, z1, R=3.0, d=1.1, turns=4.5):
    m = int(turns*14); return tube_(np.array([(x+R*math.cos(TAU*turns*k/m), y+R*math.sin(TAU*turns*k/m), z0+d/2+(z1-z0-d)*k/m) for k in range(m+1)]), d, 6)
def build_g(n=0):
    """n : how many teeth in the fingers sit"""
    P.clear(); c = FC(n); put('gbody', g_body()); put('gcover', g_gcover()); put('gwin', g_window()); put('gshank', g_shank())
    for i, (y, z) in enumerate(GCOV_S): put('gcs%d' % i, screw('button', (-54.6,y,z), X, 2.5, 8, 4.5, 1.3, 1.5, .8))
    for i, (x, z) in enumerate(COV_S): put('gws%d' % i, screw('flat', (x,-32.05,z), Y, 2.5, 9, 5.0, 0, 1.5, .9))
    z0 = GX['top']+GAP_F
    for i, (sx, sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]): q = turn((sx*16.3,sy*16.3,98.6), Z, [(0,0),(2.4,0),(2.4,9.4),(3.0,9.4),(3.0,z0+5.3-98.6),(5.0,z0+5.3-98.6),(5.0,z0+9.6-98.6),(4.6,z0+10-98.6),(0,z0+10-98.6)]); put('gsh%d' % i, cut(q, hexbar((sx*16.3,sy*16.3,z0+7.5), Z, X, 3, 5)))
    for i, (x, y) in enumerate([(23,0),(0,23),(-23,0),(0,-23)]): put('gsp%d' % i, spring(x, y, GX['top']-5, z0+4))
    # CAT40 end mill holder, 3/4 bore, 2.63 long
    g = GAUGE; cat = turn((0,0,0), Z, [(9.55,g-66.7),(21.6,g-66.7),(22.25,g-66),(22.25,g-24),(27,g-19.1),(31.75,g-19.1),(31.75,g-13.2),(28,g-11),(28,g-8),(31.75,g-5.8),(31.75,g-3.2),(22.2,g-3.2),(22.225,g),(12.3,g+68.2),(8.2,g+68.2),(8.2,g-13),(9.55,g-13)]); cat = cut(cat, [bx(*sorted((s*25.5,s*40)), -8.05, 8.05, g-30, g) for s in (1,-1)]); cat = cut(cat, cyl((0,5,g-35), Y, 6, 30)); put('gcat', cat)
    put('gknob', turn((0,0,g+68.2), Z, [(0,-12),(8,-12),(8,0),(11,0),(11,4),(7,9),(7,19),(9.4,21.5),(9.4,25.5),(8,27),(0,27)])); put('gweld', setscrew((0,22,g-35), mY, 12, 14, 6, 7))
    # joint, gears, screw
    m = turn((0,0,ZM), X, [(0,XW1),(27.9,XW1),(28.5,XW1+.6),(28.5,4.7),(27.9,5.3),(0,5.3)]); m = cut(m, bx(-6.5, 2.5, -8.6, 8.6, ZM+26.6, ZM+40)); put('gmot', m); put('gout', turn((XW1-1,0,ZM), X, [(0,0),(18,0),(18,1),(0,1)]))
    put('ghub', cut(turn((XG1,0,ZM), X, [(0,0),(18,0),(18,XW1-1-XG1),(0,XW1-1-XG1)]), [cyl((XG1-1,12.15*math.cos(a),ZM+12.15*math.sin(a)), X, 1.7, 9) for a in [TAU*k/3 for k in range(3)]])); put('gg1', spur((XG0,0,ZM), X, Y, 1.0, Z1G, XG1-XG0, [(12.15*math.cos(a), 12.15*math.sin(a), 1.7) for a in [TAU*k/3 for k in range(3)]]+[(17.5*math.cos(a), 17.5*math.sin(a), 3.6) for a in [TAU*(k+.5)/6 for k in range(6)]]))
    put('gg2', spur((XG0,0,ZS), X, Y, 1.0, Z2G, XG1-XG0, [(0,0,3.0)], phase=math.radians(90-8.5*360/Z2G))); put('gscr', turn((-52.2,0,ZS), X, [(0,0),(2.98,0),(2.98,12.9),(4.0,12.9),(4.0,98.2),(2.98,98.2),(2.98,104.4),(0,104.4)]))
    put('gstop', turn((-STOPL/2,0,ZS), X, [(4.2,0),(6.4,0),(6.5,.1),(6.5,STOPL-.1),(6.4,STOPL),(4.2,STOPL)]))
    put('gbu0', turn((XW0,0,ZS), X, [(3.02,0),(4.48,0),(4.48,5.5),(3.02,5.5)])); put('gbu1', turn((47,0,ZS), X, [(3.02,0),(4.48,0),(4.48,5.5),(3.02,5.5)]))
    for i in range(6): a = math.radians(30+60*i); put('gms%d' % i, screw('flat', (XW0-.03,25*math.cos(a),ZM+25*math.sin(a)), X, 3, 10, 6, 0, 2, 1.2))
    # rails
    for s, q in ((1,'A'),(-1,'B')):
        r = slab((-45.2,0,0), X, Y, poly([(s*RTY-6,-8),(s*RTY+6,-8),(s*RTY+6,-6.6),(s*RTY+4.6,-5),(s*RTY+4.6,-3.2),(s*RTY+6,-1.6),(s*RTY+6,0),(s*RTY-6,0),(s*RTY-6,-1.6),(s*RTY-4.6,-3.2),(s*RTY-4.6,-5),(s*RTY-6,-6.6)]), 99); r = cut(r, [cyl((x,s*RTY,-9), Z, 3.1, 4.6) for x in (-33.2,-8.2,16.8,41.8)]); put('grail'+q, r)
        for i, x in enumerate((-33.2,-8.2,16.8,41.8)): put('grs%s%d' % (q, i), screw('cap', (x,s*RTY,-4.4), Z, 3, 10, 5.5, 3, 2.5, 1.5))
    # jaw A, and jaw B as its half turn
    def jaw():
        o = {}; zb = -13.0
        for i, x in enumerate((-17.5, 17.5)): b = bx(x-17.35, x+17.35, RTY-13.5, RTY+13.5, zb, -3.0, 1.0); b = cut(b, bx(x-20, x+20, RTY-6.6, RTY+6.6, -8.6, 0)); o['blk%d' % i] = cut(b, [cyl((x+dx,RTY+dy,zb-1), Z, 1.25, 4.6) for dx in (-7.5,7.5) for dy in (-10,10)])
        o['slide'] = slide_a(); n = slab((13.0,0,0), X, Y, poly([(-4.3,zb-1),(4.3,zb-1),(4.3,-1),(8.5,-1),(8.5,13.2),(7.7,14),(-7.7,14),(-8.5,13.2),(-8.5,-1),(-4.3,-1)]), 15.0); n = cut(n, cyl((0,0,ZS), X, 3.1, 60));      # Tr8 x 2, tap drill
        o['nut'] = cut(n, cyl((19.5,NSY,zb-2), Z, 1.25, 12))
        o['nsc0'] = screw('flat', (19.5,NSY,ZR+.07), Z, 3, 14, 5.8, 0, 2, 1.2)
        for i, (x, y) in enumerate(BLK_S): o['bsc%d' % i] = screw('flat', (x,y,ZR+.08), Z, 3, 10, 5.6, 0, 2, 1.3) if in_slot(x, y) else screw('cap', (x,y,ZPL[0]+7.5), Z, 3, 10, 5.5, 3, 2.5, 1.5)
        o['fing'] = finger_a(c); o['pad'] = pad_a(c); o['thr'] = turn((c+3.1,0,PADZ), X, [(5.05,0),(12.0,0),(12.0,4.0),(5.05,4.0)]); o['ret'] = turn((c+13.7,0,PADZ), X, [(2.6,0),(8.0,0),(8.0,1.6),(5.0,1.6),(2.6,0.2)]) if False else turn((c+13.7,0,PADZ), X, [(2.2,0),(8.0,0),(8.0,1.8),(4.2,1.8),(2.2,0.4)])
        o['rsc'] = screw('flat', (c+15.5,0,PADZ), mX, 4, 8, 8, 0, 2.5, 1.4); o['plg'] = setscrew((c+10.4,0,PADZ-13.4), Z, 4, 8.2, 2, 2.4)
        for i, x in enumerate([x for x in FSX if c-36.001 <= x <= c-1.999][-2:]): o['fsc%d' % i] = screw('cap', (x,FSY,ZPL[0]+3.6), Z, 5, 10, 8.5, 3.5, 3, 1.9)      # M5 x 10, low head
        return o
    for k, s in jaw().items(): put('gA'+k, s); put('gB'+k, half(s))
    # battery, protection, electronics
    put('gpack', bx(6.4, 44.8, -28.5, 28.4, 18.3, 89.3, 9, .8, .8)); put('gbms', bx(45.2, 46.8, -18, 18.5, 20, 80, .6))
    for i in range(8): put('gbf%d' % i, bx(46.8, 49.1, -15+18*(i%2), -5+18*(i%2), 24+14*(i//2), 32+14*(i//2), .4))
    put('gcanb', bx(-37.8, -13.8, -25.1, 22.9, 77, 86, 2)); put('gatom', bx(-37.8, -13.8, -1.1, 22.9, 86, 95, 2)); put('gterm', bx(-35.8, -15.8, -23.1, -7.1, 86, 93, .6))
    put('gpsw', bx(-8.9, -7.3, 3.5, 28.7, 76, 96.2, .6)); put('gpswf', bx(-11.4, -8.9, 13, 23, 81, 91, .4)); put('gbuck', bx(-6.0, -4.4, -28, -10.6, 77.5, 95.5, .6)); put('gbuckl', bx(-11.6, -6.0, -23, -15, 83, 91, 1)); put('gplug', bx(-5.6, 2.4, -8, 8, 74.2, 88.4, 1))
    put('gchg', turn((*CHG, GX['top']+.02), Z, [(0,-9.5),(3.98,-9.5),(3.98,0),(6,0),(6,12.4),(5.5,13),(0,13)])); put('gchgc', turn((*CHG, GX['top']+13.04), Z, [(0,0),(5.6,0),(6,.4),(6,5),(5.5,5.5),(0,5.5)]))
    wires_g()
def wires_g():
    WIRE.clear(); W = wire
    W('gwa', 16, 'red', [(47.4,23,81.5), (47.4,23,94.7), (-7.3,23,94.7)], 'Battery board P+', 'Switch VIN, with the 15 A fuse in the middle', 3.2); W('gwb', 16, 'black', [(47.4,14,81.5), (47.4,14,94.7), (-7.3,14,94.7)], 'Battery board P-', 'Switch GND', 3.2); put('gfuse', cyl((14,23,94.6), X, 1.8, 12))
    W('gwc', 16, 'red', [(-1.5,2.5,88.4), (-1.5,2.5,91.6), (-1.5,18.0,91.6), (-1.5,18.0,80), (-7.3,18.0,80)], 'Switch VOUT', 'Joint plug +', 2.2); W('gwd', 16, 'black', [(-1.5,-2.5,88.4), (-1.5,-2.5,91.3), (4.4,-2.5,91.3), (4.4,10.6,91.3), (4.4,10.6,79.5), (-7.3,10.6,79.5)], 'Switch GND', 'Joint plug -', 2.2)
    W('gwe', 26, 'white', [(-1.5,-6.3,88.4), (-1.5,-6.3,91.6), (-12.7,-6.3,91.6), (-12.7,-27.0,91.6), (-22,-27.0,91.6), (-22,-27.0,89.6), (-22,-23.1,89.6)], 'Joint plug, CAN H', 'CAN base, H', 1.6); W('gwf', 26, 'green', [(-1.5,6.3,88.4), (-1.5,6.3,89.3), (-4.6,6.3,89.3), (-4.6,-4.4,89.3), (-12.7,-4.4,89.3), (-12.7,-27.0,88.0), (-28,-27.0,88.0), (-28,-23.4,89.6)], 'Joint plug, CAN L', 'CAN base, L', 1.6)
    W('gwg', 26, 'yellow', [(-8.9,6.2,86), (-12.6,6.2,86), (-12.6,6.2,83), (-12.6,25.6,83), (-12.6,25.6,90.5), (-23,25.6,90.5), (-23,27.6,90.5)][:6]+[(-23,24.4,90.5)], 'Switch CTRL, through 1k', 'Grove plug, yellow', 1.2)
    W('gwh', 24, 'red', [(1.2,23,92.4), (1.2,27.2,92.4), (1.2,27.2,97)][:1]+[(1.2,26.8,92.4), (9.0,26.8,92.4), (9.0,26.8,91.4), (9.0,-27.2,91.4), (-3.5,-27.2,91.4), (-3.5,-25,91.4)], 'Switch VIN', 'Converter IN', 1.2); W('gwi', 24, 'black', [(7.2,14,92.4), (7.2,-25.0,92.4), (-3.5,-25.0,94.2)][:2]+[(-3.5,-25.0,94.2)], 'Switch GND', 'Converter GND', 1.6)
    cx, cy = CHG; W('gwj', 24, 'red', [(cx,cy+1.2,98.4), (cx,cy+1.2,92.6), (47.4,cy+1.2,92.6), (47.4,8,92.6), (47.4,8,81.5)], 'Charging socket, pin 1', 'Battery board P+', 1.4); W('gwk', 24, 'black', [(cx,cy-1.2,98.4), (cx,cy-1.2,91.0), (47.4,cy-1.2,91.0), (47.4,2,91.0), (47.4,2,81.5)], 'Charging socket, pin 3', 'Battery board P-', 1.4)

if __name__ == '__main__':
    import time, sys; sys.path.insert(0, '.'); from model2 import _ns
