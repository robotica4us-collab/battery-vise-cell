"""Robot joint version of the DX6 clamp drive, rev B.  Units mm.   Runs after vise.py in the same namespace and reuses its helpers and the vise.

Origin : vise screw axis, at the front end of the vise.  +X = your left as you face the vise, +Y = toward you, +Z = up.
Drive  : DAMIAO DM-J6248P-2EC joint (48:1 planetary, motor, driver, encoders) bolted on the screw axis -> hub with a 3/4 hex socket.  No gears to cut.
Joint sizes are from the maker's installation drawing.  a = distance back from its front-most output face.
"""
BX, BZ, BY0, BY1 = 102.0, 44.0, 0.5, 68.25                     # housing half width, half height, back face, front face = joint mounting plane
REL, XREL, CH = 2.5, 50.0, 1.0                                  # the back is relieved to here in the middle, this far to both sides, short of the battery bay, and the chamfer along its edges
JY = BY1-21.75; HY0 = 5.5                                                  # joint output face, a = 0
FL = 8.0; YF = BY1+FL; YE = BY1+46.0                            # cover flange thickness, flange front face, end of the can
R_CAN, R_BORE = 43.6, 38.6
PXB, PZB = -69.5, 0.0                                           # magnetic port
HLD = 33.5                                                      # length of the robot's clip holder
BTNB, VENTB = (PXB, 27.5), (PXB, -27.5)
AY, AX0, AX1, AZ0, AZ1 = -31.5, 76.4, BX, 9.0, BZ               # the two clamp arms, part of the housing : how far back they reach, inside and outside faces (x), bottom and top (z). flush with the top of the housing, and with its end on the controller side
LIP = (60.0, -12.0, 37.3); HX = 67.0                            # ledge over the vise bed for the height screw (x, y, underside), and that screw
ZPAD = 14+DZ                                                    # height of the side clamps
pol = lambda r, a: (r*math.cos(math.radians(a)), r*math.sin(math.radians(a)))
J34 = [pol(34,22.5+45*k) for k in range(8)]                     # 8 x M4 on 68
D34 = [(34,0),(-34,0)]                                          # two of the joint's four dowel holes
H25 = [pol(12.5,60*k) for k in range(6)]; H24 = [pol(12,30+120*k) for k in range(3)]   # output : 6 x M4 on 25, 3 dowels on 24. screws sit at the hex corners, so their holes are also the corner relief
def oring_path(d): return rr4(-91-d, -40.5-d, 42+d, 40.5+d, 10+d, 15+d, 15+d, 10+d)   # wide corners beside the battery leave room for two screws
XC = 46.5                                                       # battery end of the main cover, just past the joint
CS_B = [(-96.5, z) for z in (-38.0,0.0,38.0)]+[(41.0, z) for z in (-38.6,38.6)]
# ---- battery bay right beside the joint (rev B6). Pack, plug and 9 V cell all face the front, behind their own cover
XQ0, XP0, XQ1, XH1 = 53.5, 72.5, 120.1, 126.6                   # bay left edge, side of the plug's ledge, bay right edge, end of the housing
WALL = .125*IN                                                  # wall behind the pack, and the front wall of the battery cover
YQ0, ZQ, RQ, GO = BY0+WALL, 30.0, 6.6, 3.0                      # bay floor, half height, corner radius (the same everywhere, and the same as the controller bay), groove center outside the bay
YL, ZL, YC0 = 44.0, -.5, 77.4; YCF = YC0+WALL                   # ledge the plug stands on, its lower side, inside and outside of the battery cover's front wall
YP, LP = YQ0+.5, 69.0                                           # back of the pack, on a thin sheet of insulation, and its length
SOCK = (63.6, 14.95)                                            # XT60E-M on the ledge (x, z), long side up and down, screws 20.4 apart
PASS, RW = (31.5, 22.5), 4.7625                                 # wire hole to the controller's side (y, z), drilled 3/8 in from the battery end
XW, UP, YW = 35.3, (35.5, 25.5, 3.97), 25.3                     # where it ends (x). the 5/16 hole that takes the wires up beside the joint (x, z, radius), drilled from the front past the hub's cavity. how deep that and the plug's pocket go, a little past the wire hole
UPS = ((37.1, 23.9), (34.6, 27.6), (38.0, 26.9))                # where the three wires stand in that hole : red, black, 9 V (x, z)
LEAD = (56.4, 22.3)                                             # hole for the 9 V leads (x, z)
WELL = (32.8, 39.2, 17.5, 30.9)                                 # corner beside the joint where the wires go up inside the cover : x, x, z, z
NOTCH = [(39.0, -9.0, 9.0), (WELL[0], 17.5, 27.4)]              # two notches from the cover's other corner into the controller bay (x, z, z), one depth
DS = [(x, s*38.5) for x in (52.5, 87.0, 121.0) for s in (1,-1)]  # 6 x M4, battery cover (x, z)
def rr4(x0, y0, x1, y1, ra, rb, rc, rd):
    """rounded rectangle with its own radius at each corner, counter-clockwise from (x0, y0). 0 = sharp"""
    S = [('l', (x0+ra, y0), (x1-rb, y0))]
    if rb: S.append(('a', (x1-rb, y0), (x1, y0+rb), (x1-rb, y0+rb), True))
    S.append(('l', (x1, y0+rb), (x1, y1-rc)))
    if rc: S.append(('a', (x1, y1-rc), (x1-rc, y1), (x1-rc, y1-rc), True))
    S.append(('l', (x1-rc, y1), (x0+rd, y1)))
    if rd: S.append(('a', (x0+rd, y1), (x0, y1-rd), (x0+rd, y1-rd), True))
    S.append(('l', (x0, y1-rd), (x0, y0+ra)))
    if ra: S.append(('a', (x0, y0+ra), (x0+ra, y0), (x0+ra, y0+ra), True))
    return S
OUTLINE = rr4(-BX, -BZ, XC, BZ, 6, 2, 2, 6)                      # main cover seen from the front
HOUSE = rr4(-BX, -BZ, XH1, BZ, 6, 6, 6, 6)                      # housing
BCOV = rr4(XC+.5, -BZ, XH1, BZ, 2, 6, 6, 2)                     # battery cover, 0.5 mm beside the main one
def bay_path(d): return rrect(XQ0-GO-d, -ZQ-GO-d, XQ1+GO+d, ZQ+GO+d, RQ+GO+d)
def housing_b():
    """one 6061 block : front (three bays, joint seat, both O-ring grooves), back (hub cavity, seal bore, screws), one hole from the battery end, one from the top"""
    b = slab((0,BY1,0), mY, X, HOUSE, BY1-BY0, (), 0, 1.0)
    # back : one flat face, with a shallow relief in the middle. the chamfer follows it
    lx, u, v = XREL, REL+CH+6, BZ+6; b = cut(b, slab((-lx,0,0), X, Y, poly([(-5,-v),(u,-v),(REL,CH-BZ),(REL,BZ-CH),(u,v),(-5,v)]), 2*lx))
    b = cut(b, cyl((0,-5,0), Y, 38.0, 41.5)); b = cut(b, bx(-7, 7, -5, 14, -60, -30))
    b = cut(b, turn((0,36,0), Y, [(0,0),(26,0),(26,9.0),(22,9.0),(22,12),(0,12)]))
    b = cut(b, [cyl((x,36,z), Y, 3.9, 8.25) for x, z in J34])
    for s in (1, -1): b = arm_b(b, s)
    # front
    b = cut(b, cyl((0,47.5,0), Y, 30.65, 30)); b = cut(b, [cyl((x,40,z), Y, 2.2, 40) for x, z in J34]); b = cut(b, [cyl((x,BY1-6.2,z), Y, 2.0, 10) for x, z in D34])
    b = cut(b, bxy(-88, -44, 6, BY1+5, -37, 37, 6.6)); b = cut(b, [bxy(-50, -x, 54, BY1+5, z0, z1, 3.2) for x, z0, z1 in NOTCH])      # controller bay, and two notches into it for the wires
    b = cut(b, cut(slab((0,BY1+3,0), mY, X, oring_path(1.4), 4.5), slab((0,BY1+4,0), mY, X, oring_path(-1.4), 6.5)))
    b = cut(b, [cyl((x,BY1-11,z), Y, 1.65, 15) for x, z in CS_B])
    # battery bay : one pocket with one corner radius, and a ledge left standing in a corner for the plug
    r = RQ; L = [('l',(XQ0+r,-ZQ),(XQ1-r,-ZQ)),('a',(XQ1-r,-ZQ),(XQ1,-ZQ+r),(XQ1-r,-ZQ+r),True),('l',(XQ1,-ZQ+r),(XQ1,ZQ-r)),('a',(XQ1,ZQ-r),(XQ1-r,ZQ),(XQ1-r,ZQ-r),True),('l',(XQ1-r,ZQ),(XP0+r,ZQ)),('a',(XP0+r,ZQ),(XP0,ZQ-r),(XP0+r,ZQ-r),True),
        ('l',(XP0,ZQ-r),(XP0,ZL)),('l',(XP0,ZL),(XQ0+r,ZL)),('a',(XQ0+r,ZL),(XQ0,ZL-r),(XQ0+r,ZL-r),True),('l',(XQ0,ZL-r),(XQ0,-ZQ+r)),('a',(XQ0,-ZQ+r),(XQ0+r,-ZQ),(XQ0+r,-ZQ+r),True)]
    b = cut(b, bxy(XQ0, XQ1, YL, BY1+5, -ZQ, ZQ, RQ)); b = cut(b, slab((0,YL+1,0), mY, X, L, YL+1-YQ0))
    x0, z0 = SOCK; b = cut(b, bxy(x0-4.3, x0+4.3, YW, YL+1, z0-8.2, z0+8.2, 2.4))   # the plug sits in the top of it, its wires go down into the wire hole
    b = cut(b, [cyl((x0,YL-6.5,z0+s*10.2), Y, 1.025, 7.5) for s in (1,-1)]); b = cut(b, cyl((LEAD[0],PASS[0],LEAD[1]), Y, 1.75, YL+1-PASS[0]))   # M2.5 for the plug, hole for the 9 V leads
    b = cut(b, cyl((UP[0],PASS[0]-RW+.4,UP[1]), Y, UP[2], BY1+5-PASS[0]+RW)); b = cut(b, cyl((XW,*PASS), X, RW, 60.0)); b = cut(b, cyl((112.0,*PASS), X, 7.34, XH1+1-112.0))      # up beside the joint, wire hole, 3/8 NPT where it leaves the housing
    b = cut(b, cut(slab((0,BY1+3,0), mY, X, bay_path(1.4), 4.5), slab((0,BY1+4,0), mY, X, bay_path(-1.4), 6.5)))
    return clean(cut(b, [cyl((x,BY1-10,z), Y, 1.65, 11) for x, z in DS]))
def cover_b():
    c = slab((0,YF,0), mY, X, OUTLINE, FL, (), 1.0, 0); c = fuse(c, turn((0,BY1+2,0), Y, [(0,0),(R_CAN,0),(R_CAN,42),(R_CAN-2,44),(0,44)])); x1, z0, z1 = WELL[1], 18.0, WELL[3]; c = fuse(c, bxy(-48.5, -20, BY1+3, YE-2.2, -13, 13, 5)); lug = lambda o: slab((0,YE-3.2,0), mY, X, o, YE-3.2-BY1-3); c = fuse(c, lug(rr4(16, -14, x1+4.7, z1+3.9, 0, 0, 10, 0)), lug(rr4(-x1-4.7, 5, -16, z1+3.9, 0, 0, 0, 10)))      # room for the joint's plug, and for the wires on both sides
    c = cut(c, cyl((0,BY1-2,0), Y, R_BORE, 44.0)); c = cut(c, bxy(-45, -18, BY1-3, YE-5.6, -9.5, 9.5, 4)); c = cut(c, bxy(18, x1, BY1-3, YE-6.1, z0, z1, 3.2), bxy(-x1, -18, BY1-3, YE-6.1, z0, z1, 3.2))
    c = cut(c, cyl((PXB,BY1-5,PZB), Y, 14.1, 30), [cyl((x,BY1-5,z), Y, 6.0, 30) for x, z in (BTNB, VENTB)])
    c = cut(c, [cyl((x,BY1-5,z), Y, 2.2, 30) for x, z in CS_B]); return cut(c, [turn((x,YF+.01,z), mY, [(0,0),(4.4,0),(2.19,2.21),(0,2.21)]) for x, z in CS_B])
def bcover_b():
    """battery cover, 6061. a flat plate with one pocket, no step outside"""
    c = slab((0,YCF,0), mY, X, BCOV, YCF-BY1, (), 1.0, 0); c = cut(c, bxy(XQ0, XQ1, BY1-1, YC0, -ZQ, ZQ, RQ))
    return cut(c, [cyl((x,BY1-1,z), Y, 2.25, YCF-BY1+2) for x, z in DS], [cyl((x,YCF-4.4,z), Y, 3.75, 6) for x, z in DS])   # M4 clearance, heads sunk 4.4
def pack_b():
    """the swap pack : 6S 18650 block with its protection board taped on, as one piece. a pull tab on the pack, and a strap round its plug, which sits level with the front of the housing"""
    y0 = YP; put('pack', bxy(80.0, 119.0, y0, y0+LP, -28, 28, 4)); put('bms', bx(78.3, 79.9, y0+3.5, y0+63.5, -18.25, 18.25, .5))
    for i, (y, z) in enumerate([(17.5,-9), (17.5,9), (35.5,-9), (35.5,9)]): put('bf%d' % i, bx(76.5, 78.3, y0+y-5, y0+y+5, z-4, z+4, .4))
    xs, zs = SOCK; put('ptab', join([bxy(93, 109, y0+LP, y0+LP+1.2, -12, 12, 2), fuse(cut(bxy(xs-5.3, xs+5.3, YL+19.7, YL+22.2, zs-9.0, zs+9.0, 1.9), bxy(xs-4.32, xs+4.32, YL+19, YL+23, zs-8.02, zs+8.02, 1.0)), bx(xs-6.2, xs-5.2, YL+19.7, YC0-1.0, zs-5, zs+5, .3))]))
def hub_b():
    """17-4. drill the six 7.2 mm screw holes first : they take out the hex corners, so the flats between them can be milled"""
    h = turn((0,HY0,0), Y, [(0,0),(18.6,0),(20,2.4),(20,JY-HY0-.8),(19.2,JY-HY0),(0,JY-HY0)]); h = cut(h, hexbar((0,0,0), Y, X, HEX+.20, 38.1)); h = cut(h, cone((0,HY0-.1,0), Y, 12.6, 10.6, 2.0))
    h = cut(h, [cyl((x,0,z), Y, 3.6, 42.3) for x, z in H25]); h = cut(h, [cyl((x,30,z), Y, 2.25, 30) for x, z in H25]); return cut(h, [cyl((x,42.3,z), Y, 2.0, 10) for x, z in H24])
def arm_b(b, s, room=0.0):
    """one clamp arm on the back of the housing b. s : +1 battery side, -1 controller side. its top, and on the controller side its outside, are the housing's own faces carried on. room : inside face further out, for the fit gauge"""
    x0 = AX0+room; q = lambda x0, x1: tuple(sorted((s*x0, s*x1))); lx, ly, lz = LIP; r = 6
    O = poly([(x0,AZ0),(AX1,AZ0),(AX1,AZ1),(x0,AZ1)]) if s > 0 else [('l',(-x0,AZ1),(r-AX1,AZ1)),('a',(r-AX1,AZ1),(-AX1,AZ1-r),(r-AX1,AZ1-r),True),('l',(-AX1,AZ1-r),(-AX1,AZ0)),('l',(-AX1,AZ0),(-x0,AZ0)),('l',(-x0,AZ0),(-x0,AZ1))]
    b = fuse(b, slab((0,4.0,0), mY, X, O, 4.0-AY, (), 0, CH)); x1, x2 = q(lx, x0+3); b = fuse(b, slab((0,4.0,0), mY, X, poly([(x1,lz),(x2,lz),(x2,AZ1),(x1,AZ1)]), 4.0-ly, (), 0, CH))      # the arm, and the ledge
    b = cut(b, cyl((s*(x0-1.8),AY-1,lz-1.3), Y, 3.2, BY0+1-AY))                     # room for the corner of the vise bed, one pass with a 1/4 in end mill down to the back face
    b = cut(b, bxy(*q(70, 83), AY-1, -13.7, ZPAD-8.3, ZPAD+8.3, 3.2))                # slot for the brass pad, open at the back
    return cut(b, cyl((s*80,-22,ZPAD), (s,0,0), 3.4, 30), cyl((s*HX,-5.75,lz-5), Z, 2.5, 20))      # M8 for the side clamp, M6 for the height screw
def joint():
    """DM-J6248P-2EC from the maker's drawing. the inside is not known, so it is drawn solid"""
    b = turn((0,JY,0), Y, [(19.6,1.75),(30,1.75),(30.5,2.25),(30.5,21.75),(37.5,21.75),(38,22.25),(38,52),(37.5,52.5),(28.5,52.5),(28.5,62),(28,62.5),(0,62.5),(0,9),(19.6,9)])
    b = cut(b, [bx(*sorted((s*27,s*45)), JY+52.8, JY+80, -45, 45) for s in (1,-1)]); b = cut(b, bx(-45, 45, JY+52.8, JY+80, 28, 45)); b = cut(b, [bx(*sorted((s*20,s*35)), JY+53.9, JY+61.2, -8, 8) for s in (1,-1)])
    b = cut(b, [cyl((x,JY+15,z), Y, 1.65, 12.75) for x, z in J34], [cyl((*pol(34,90*k)[:1],JY+15.5,pol(34,90*k)[1]), Y, 2.015, 12.25) for k in range(4)])
    n = [pol(27.5,45*k) for k in range(8)]; b = cut(b, [cyl((x,JY-2,z), Y, 2.9, 7.0) for x, z in n]); b = cut(b, [cyl((x,JY+3,z), Y, 1.56, 12) for x, z in n]); r = [pol(34.6,22.5+45*k) for k in range(8)]; b = cut(b, [cyl((x,JY+56,z), mY, 2.5, 6.2) for x, z in r]); b = cut(b, [cyl((x,JY+53,z), mY, 1.31, 11) for x, z in r])
    st = turn((0,JY,0), Y, [(5.15,0),(14.9,0),(15.4,.5),(15.4,8.6),(5.15,8.6)]); st = cut(st, [cyl((x,JY-1,z), Y, 1.65, 8) for x, z in H25], [cyl((x,JY-1.5,z), Y, 2.015, 8.5) for x, z in H24]); return b, st, turn((0,JY,0), Y, [(15.7,.25),(19.3,.25),(19.3,8.6),(15.7,8.6)]), n, r
def build_b():
    P.clear(); put('body', housing_b()); put('cover', cover_b()); put('oring', cut(slab((0,BY1-.02,0), mY, X, oring_path(1.0), 1.46), slab((0,BY1+1,0), mY, X, oring_path(-1.0), 4)))
    for i, (x, z) in enumerate(CS_B): put('ls%d' % i, screw('flat', (x,YF-.1,z), mY, 4, 16, 8.4, 0, 2.5, 1.5))
    # joint, hub, seal
    b, st, rg, n, r = joint(); put('jbody', b); put('jstar', st); put('jring', rg)
    for i, (x, z) in enumerate(n): put('jn%d' % i, screw('cap', (x,JY+5,z), Y, 3, 9, 5.5, 3, 2.5, 1.5))
    for i, (x, z) in enumerate(r): put('jr%d' % i, screw('cap', (x,JY+49.8,z), mY, 2.5, 7, 4.5, 2.5, 2, 1.2))
    for s, q in ((1,'a'),(-1,'b')): put('jsock'+q, bx(*sorted((s*20.2,s*26.4)), JY+54.2, JY+60.9, -7.6, 7.6, .8))
    put('jplug', bx(-41.5, -27.2, JY+54.0, JY+61.6, -8.0, 8.0, 1.0))
    for i, (x, z) in enumerate(J34): put('js%d' % i, screw('cap', (x,43.25,z), Y, 4, 30, 7, 4, 3, 2)); put('jw%d' % i, ringy(x, 43.25, 44.25, z, 3.5, 2.25))
    for i, (x, z) in enumerate(D34): put('jd%d' % i, cyl((x,BY1-6.0,z), Y, 1.99, 11.8))
    put('hub', hub_b()); put('seal', turn((0,37.8,0), Y, [(20.02,5.8),(20.02,3.4),(20.6,2),(21.4,4.6),(24,5.4),(24,0),(25.95,0),(25.95,7)]))
    for i, (x, z) in enumerate(H25): put('hs%d' % i, screw('cap', (x,42.3,z), Y, 4, 10, 7, 4, 3, 2))
    for i, (x, z) in enumerate(H24): put('hd%d' % i, cyl((x,42.5,z), Y, 1.99, 10))
    # arms
    for s, q in ((1,'L'),(-1,'R')):
        d = (-s,0,0); put('pad'+q, turn((s*76.2,-22,14+DZ), (s,0,0), [(0,0),(7.2,0),(8,.8),(8,5.2),(0,5.2)])); put('clamp'+q, setscrew((s*95.4,-22,ZPAD), d, 8, 14, 4, 5)); put('height'+q, setscrew((s*HX,-5.75,BED+8.02), mZ, 6, 8.0, 3, 4))
    # battery side : its cover, the plug, the swap pack and the 9 V backup
    put('bdoor', bcover_b()); pack_b(); put('bdring', cut(slab((0,BY1-.02,0), mY, X, bay_path(1.2), 1.46), slab((0,BY1+1,0), mY, X, bay_path(-1.2), 4)))
    for i, (x, z) in enumerate(DS): put('ds%d' % i, screw('cap', (x,YCF-4.4,z), mY, 4, 16, 7, 4, 3, 2))
    put('bfoam', bxy(77, 117, max(YP+LP+1.25, YC0-3.5), YC0-.02, -25, 25, 5)); put('b9foam', bxy(56, 71.5, YQ0+57.5, YC0-.02, -26.5, -4, 3)); put('bplug', fuse(turn((XQ1+.4,*PASS), X, [(0,0),(7.3,0),(7.3,12.0),(0,12.0)]), hexbar((XQ1+12.0,*PASS), X, Z, 21/32*IN, 13/16*IN-11.6)))      # McMaster 3736K233, nylon, 3/8 NPT, 13/16 in long. drawn at the drill size, the split between thread and hex is a guess
    x0, z0 = SOCK; k = fuse(bxy(x0-4.55, x0+4.55, YL+.02, YL+2, z0-13.55, z0+13.55, 1.5), bxy(x0-4.05, x0+4.05, YL+2, YL+10.7, z0-7.75, z0+7.75, 1.0), bxy(x0-4.05, x0+4.05, YL-5.8, YL, z0-7.75, z0+7.75, 1.6))
    put('sock', fuse(k, cyl((x0,YL-10,z0+3.6), Y, 2.25, 4.21), cyl((x0,YL-10,z0-3.6), Y, 2.25, 4.21))); put('sockp', bxy(x0-4.3, x0+4.3, YL+10.7, YL+25.7, z0-8.0, z0+8.0, 1.0))
    for s, q in ((1,'0'),(-1,'1')): put('ks'+q, screw('cap', (x0,YL+2,z0+s*10.2), mY, 2.5, 6, 4.5, 2.5, 2, 1.2))
    y9 = YQ0+.1; put('b9v', bxy(55.1, 72.6, y9, y9+48.5, -28.5, -2.0, 1.5)); put('b9t', fuse(cyl((63.85,y9+48.5,-21.6), Y, 2.9, 2.4), cyl((63.85,y9+48.5,-8.9), Y, 3.6, 2.4)))
    put('b9snap', bxy(56.1, 71.6, y9+50.9, y9+56.2, -26.5, -4.0, 2.0))
    # control side
    put('canb', bxy(-82, -58, 6.6, 15.6, -24, 24, 2)); put('atom', bxy(-82, -58, 15.6, 24.6, -24, 0, 2)); put('term', bxy(-80, -60, 15.6, 22.6, 6, 22, .6)); put('buck', bx(-87.6, -86.0, 28, 46, 7, 25, .7)); put('buckl', bx(-86.0, -82.6, 33, 41, 12, 20, 1.0))
    put('psw', bx(-46.0, -44.4, 27.0, 52.4, -10.15, 10.15, .7)); put('pswf', bx(-48.5, -46.0, 34.7, 44.7, -5, 5, .5))            # power switch board, 25.4 x 20.3 x 4.1, on the inner wall of the controller bay
    # port, button, vent
    put('port', cut(turn((PXB,YF-25,PZB), Y, [(0,0),(13.4,0),(13.9,.5),(13.9,25),(18,25),(18,27.7),(17.2,28.5),(0,28.5)]), [cyl((PXB+s*7.5,YF+2.3,PZB), Y, 4.6, 5) for s in (1,-1)]))
    put('portnut', ringy(PXB, BY1-5.2, BY1-.1, PZB, 17.6, 14.0, .5))
    for s, q in ((1,'a'),(-1,'b')): put('pad_'+q, cyl((PXB+s*7.5,YF+2.3,PZB), Y, 4.5, .9)); put('tab'+q, bx(PXB+s*7.5-3.15, PXB+s*7.5+3.15, YF-31, YF-25, PZB-.4, PZB+.4))
    put('button', turn((BTNB[0],YF-18.5,BTNB[1]), Y, [(0,0),(5.95,0),(5.95,18.5),(7.8,18.5),(7.8,20),(6.8,20.6),(5.2,20.6),(5.2,20),(0,20)])); put('vent', turn((VENTB[0],YF-10.5,VENTB[1]), Y, [(0,0),(5.95,0),(5.95,10.5),(7.8,10.5),(7.8,13),(7.2,13.6),(0,13.6)]))
    # robot side, drawn 62 mm off the port
    y = YF+3.5+62; put('clip', turn((PXB,y,PZB), Y, [(0,.6),(5,.6),(5,0),(17.7,0),(18.5,.8),(18.5,17),(17,18.5),(0,18.5)])); put('cable', cyl((PXB,y+9.5,PZB-18.5), mZ, 3.4, 26))
    h = turn((PXB,y+5,PZB), Y, [(0,0),(30.7,0),(31.5,.8),(31.5,HLD-.8),(30.7,HLD),(0,HLD)]); h = cut(h, cyl((PXB,y,PZB), Y, 18.8, 18.7)); h = cut(h, bx(PXB-4.5, PXB+4.5, y, y+14.5, PZB-50, PZB-5)); h = cut(h, [cyl((PXB+a,y,PZB+c), Y, 3.3, 40) for a, c in [pol(25,45+90*k) for k in range(4)]]); h = cut(h, cyl((PXB-40,y+11,PZB), X, 1.65, 30), cyl((PXB,y+11,PZB+10), Z, 1.65, 30))
    h = cut(h, bx(PXB+24, 0, y, y+60, -50, 50)); h = cut(h, bx(PXB+19.2, 0, y, y+60, -15, 15)); h = cut(h, bx(PXB+10, 0, y, y+19.6, -6, 6)); put('holder', h)
    put('hseta', setscrew((PXB,y+11,PZB+30.6), (0,0,-1), 4, 12, 2, 2.5)); put('hsetb', setscrew((PXB-30.6,y+11,PZB), (1,0,0), 4, 12, 2, 2.5))
    vise()
