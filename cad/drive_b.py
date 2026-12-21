"""Robot joint version of the DX6 clamp drive, rev B.  Units mm.   Runs after vise.py in the same namespace and reuses its helpers and the vise.

Origin : vise screw axis, at the front end of the vise.  +X = your left as you face the vise, +Y = toward you, +Z = up.
Drive  : DAMIAO DM-J6248P-2EC joint (48:1 planetary, motor, driver, encoders) bolted on the screw axis -> hub with a 3/4 hex socket.  No gears to cut.
Joint sizes are from the maker's installation drawing.  a = distance back from its front-most output face.
"""
BX, BZ, BY0, BY1 = 102.0, 44.0, 0.5, 68.25                     # housing half width, half height, back face, front face = joint mounting plane
REL = 2.5                                                       # back is relieved to here between the arms
JY = BY1-21.75; HY0 = 5.5                                                  # joint output face, a = 0
FL = 8.0; YF = BY1+FL; YE = BY1+46.0                            # cover flange thickness, flange front face, end of the can
R_CAN, R_BORE = 43.6, 38.6
PXB, PZB = -69.5, 0.0                                           # magnetic port
HLD = 33.5                                                      # length of the robot's clip holder
BTNB, VENTB = (PXB, 27.5), (PXB, -27.5)
ARM_B = [(94.5,-5.5),(94.5,5.5),(94.5,34.5)]
CS_B = [(sx*96.5, z) for sx in (1,-1) for z in (-38.0,0.0,38.0)]
pol = lambda r, a: (r*math.cos(math.radians(a)), r*math.sin(math.radians(a)))
J34 = [pol(34,22.5+45*k) for k in range(8)]                     # 8 x M4 on 68
D34 = [(34,0),(-34,0)]                                          # two of the joint's four dowel holes
H25 = [pol(12.5,60*k) for k in range(6)]; H24 = [pol(12,30+120*k) for k in range(3)]   # output : 6 x M4 on 25, 3 dowels on 24. screws sit at the hex corners, so their holes are also the corner relief
def oring_path(d): return rrect(-91-d, -40.5-d, 91+d, 40.5+d, 10+d)
# ---- battery box on the +X end (rev B4). The pack, its plug and the 9 V backup sit in a sealed bay behind a side door
XB0, XQ0, XB1, DT = BX, BX+6.0, BX+56.0, 6.35                    # box inner face (on the housing), bay floor, door face, door thickness (1/4 in plate)
YB0, YB1, YQ0, YQ1, YP = BY0, 114.0, 6.5, 108.0, 36.0           # box back and front, bay back and front, where the pack's room starts
ZQ, RQ, GO = 30.0, 6.0, 3.0                                     # bay half height, bay corners seen from the door, door groove centre outside the bay
SOCK = (31.3, 0.0)                                              # XT60E-M on the bay floor (y, z), long side up and down, screws 20.4 apart
SLOT = (SOCK[0]-7.0, SOCK[0]+7.0, -16.0, 21.0)                  # pass-through in the housing end wall : y0, y1, z0, z1
DS = [(y, s*38.5) for y in (12.0, 57.0, 102.0) for s in (1,-1)] # 6 x M4 door screws (y, z)
XS = [(y, s*22.0) for y in (50.0, 64.0) for s in (1,-1)]        # 4 x M4 flat head, box to housing, from inside the bay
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
OUTLINE = rr4(-BX, -BZ, BX, BZ, 6, 0, 0, 6)                     # housing and cover seen from the front : square on the battery side, where the box sits
def housing_b():
    """one 6061 block, two setups : front (bays, joint seat, O-ring) and back (hub cavity, seal bore, screws)"""
    b = slab((0,BY1,0), mY, X, OUTLINE, BY1-BY0, (), 0, 1.0)
    # back
    b = cut(b, bx(-74, 74, BY0-5, REL, -60, 60)); b = cut(b, cyl((0,-5,0), Y, 38.0, 41.5)); b = cut(b, bx(-7, 7, -5, 14, -60, -30))
    b = cut(b, turn((0,36,0), Y, [(0,0),(26,0),(26,9.0),(22,9.0),(22,12),(0,12)]))
    b = cut(b, [cyl((x,36,z), Y, 3.9, 8.25) for x, z in J34]); b = cut(b, [cyl((s*x,BY0-3,z), Y, 2.5, 15) for s in (1,-1) for x, z in ARM_B])
    # front
    b = cut(b, cyl((0,47.5,0), Y, 30.65, 30)); b = cut(b, [cyl((x,40,z), Y, 2.2, 40) for x, z in J34]); b = cut(b, [cyl((x,BY1-6.2,z), Y, 2.0, 10) for x, z in D34])
    b = cut(b, bxy(44, 88, 6, BY1+5, -37, 37, 6.6), bxy(-88, -44, 6, BY1+5, -37, 37, 6.6)); b = cut(b, bxy(39.0, 48, 58, BY1+5, -8, 8, 3.2), bxy(-48, -39.0, 58, BY1+5, -7, 5, 3.2))
    b = cut(b, cut(slab((0,BY1+3,0), mY, X, oring_path(1.4), 4.5), slab((0,BY1+4,0), mY, X, oring_path(-1.4), 6.5)))
    b = cut(b, [cyl((x,BY1-11,z), Y, 1.65, 15) for x, z in CS_B])
    # battery side : one slot through the end wall for the plug and the 9 V leads, four M4 for the box
    b = cut(b, bxx(BX-16, BX+1, SLOT[0], SLOT[1], SLOT[2], SLOT[3], 6.9)); return cut(b, [cyl((BX-10,y,z), X, 1.65, 11) for y, z in XS])
def cover_b():
    c = slab((0,YF,0), mY, X, OUTLINE, FL, (), 1.0, 0); c = fuse(c, turn((0,BY1+2,0), Y, [(0,0),(R_CAN,0),(R_CAN,42),(R_CAN-2,44),(0,44)])); c = fuse(c, bxy(20, 58.5, BY1+3, YE-2.2, -16.5, 16.5, 5), bxy(-48.5, -20, BY1+3, YE-2.2, -9, 9, 4))
    c = cut(c, cyl((0,BY1-2,0), Y, R_BORE, 44.0)); c = cut(c, bxy(18, 55, BY1-3, YE-5.5, -13, 13, 4), bxy(-45, -18, BY1-3, YE-5.5, -7.2, 5.5, 4)); c = cut(c, bxy(46, 87, BY1-4, BY1+4, -33, 33, 6))
    c = cut(c, cyl((PXB,BY1-5,PZB), Y, 14.1, 30), [cyl((x,BY1-5,z), Y, 6.0, 30) for x, z in (BTNB, VENTB)])
    c = cut(c, [cyl((x,BY1-5,z), Y, 2.2, 30) for x, z in CS_B]); return cut(c, [turn((x,YF+.01,z), mY, [(0,0),(4.4,0),(2.19,2.21),(0,2.21)]) for x, z in CS_B])
def box_b():
    """6061 block. Bay, door groove and door screws from the door side ; plug cut-out, its screws, the lead hole, the seal groove and the box screws from the inside face"""
    b = slab((XB0,0,0), X, Y, rr4(YB0, -BZ, YB1, BZ, 1, 6, 6, 1), XB1-XB0, (), 0, .8)
    b = cut(b, bxx(XQ0, XB1+1, YQ0, YQ1, -ZQ, ZQ, RQ))                                                     # the bay
    o, i = GO+1.4, GO-1.4; b = cut(b, cut(bxx(XB1-1.5, XB1+1, YQ0-o, YQ1+o, -ZQ-o, ZQ+o, RQ+o), bxx(XB1-2, XB1+2, YQ0-i, YQ1+i, -ZQ-i, ZQ+i, RQ+i)))   # door O-ring, 2 mm
    b = cut(b, [cyl((XB1-10,y,z), X, 1.65, 11) for y, z in DS])                                             # M4, 10 deep
    y0, z0 = SOCK; b = cut(b, bxx(XB0-1, XQ0+1, y0-4.3, y0+4.3, z0-8.2, z0+8.2, 1.5))                    # plug body
    b = cut(b, [cyl((XB0-1,y0,z0+s*10.2), X, 1.025, 8) for s in (1,-1)], cyl((XB0-1,y0,17.5), X, 1.75, 8))  # M2.5 for the plug, hole for the 9 V leads
    o, i = 5.9, 3.1; y1, y2, z1, z2 = SLOT; b = cut(b, cut(bxx(XB0-1, XB0+1.5, y1-o, y2+o, z1-o, z2+o, 6.9+o), bxx(XB0-2, XB0+2, y1-i, y2+i, z1-i, z2+i, 6.9+i)))   # seal round the slot
    b = cut(b, [cyl((XB0-1,y,z), X, 2.25, 8) for y, z in XS], [cone((XQ0+.01,y,z), mX, 4.1, 2.0, 2.1) for y, z in XS])   # M4 flat heads, flush with the floor
    return cut(b, cyl((122.75,YB0-1,-2.5), Y, 1.25, YQ0-YB0+2))                                              # M3 for the 9 V clip, through the back wall from outside
def door_b():
    d = slab((XB1,0,0), X, Y, rr4(YB0, -BZ, YB1, BZ, 1, 6, 6, 1), DT, (), 0, 1.0)
    return cut(d, [cyl((XB1-1,y,z), X, 2.25, DT+2) for y, z in DS], [cyl((XB1+DT-4.4,y,z), X, 3.75, 5) for y, z in DS])   # M4 clearance, heads sunk 4.4
def pack_b():
    """the swap pack : 6S 18650 block with its protection board taped on, as one piece, and a pull tab"""
    put('pack', bxx(114.5, 153.5, 37.5, 106.5, -28, 28, 4)); put('bms', bxx(112.8, 114.4, 42, 102, -18.25, 18.25, 1))
    for i, (y, z) in enumerate([(56,-9), (56,9), (74,-9), (74,9)]): put('bf%d' % i, bxx(111.0, 112.8, y-5, y+5, z-4, z+4, .4))
    put('ptab', bxx(153.5, 154.7, 88, 104, -12, 12, 2))
def hub_b():
    """17-4. drill the six 7.2 mm screw holes first : they take out the hex corners, so the flats between them can be milled"""
    h = turn((0,HY0,0), Y, [(0,0),(18.6,0),(20,2.4),(20,JY-HY0-.8),(19.2,JY-HY0),(0,JY-HY0)]); h = cut(h, hexbar((0,0,0), Y, X, HEX+.20, 38.1)); h = cut(h, cone((0,HY0-.1,0), Y, 12.6, 10.6, 2.0))
    h = cut(h, [cyl((x,0,z), Y, 3.6, 42.3) for x, z in H25]); h = cut(h, [cyl((x,30,z), Y, 2.25, 30) for x, z in H25]); return cut(h, [cyl((x,42.3,z), Y, 2.0, 10) for x, z in H24])
def arm_b(s):
    q = lambda a, b: (a, b) if s > 0 else (-b, -a); a = bx(*q(64,BX), -34, BY0, -11.5, 38+DZ)
    a = cut(a, slab((s*50,0,0), (s,0,0), Y, poly([(y,-s*-z) for y, z in [(-50,-30),(10,-30),(10,30+DZ),(-12,30+DZ),(-12,60),(-50,60)]]), 26.4)); a = cut(a, bx(*q(50,115), -50, -11.5, -30, 11.5))
    a = cut(a, [cyl((s*x,-60,z), Y, 3.3, 70) for x, z in ARM_B]); a = cut(a, cyl((s*94.5,-60,34.5), Y, 5.5, 48.5)); a = cut(a, cyl((s*60,-22,14+DZ), (s,0,0), 3.4, 60)); a = cut(a, cyl((s*60,-22,14+DZ), (s,0,0), 8.3, 23.0)); return cut(a, cyl((s*70,-5.75,20), Z, 2.5, 40))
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
    put('jplug', bx(27.2, 41.5, JY+54.0, JY+61.6, -8.0, 8.0, 1.0))
    for i, (x, z) in enumerate(J34): put('js%d' % i, screw('cap', (x,43.25,z), Y, 4, 30, 7, 4, 3, 2)); put('jw%d' % i, ringy(x, 43.25, 44.25, z, 3.5, 2.25))
    for i, (x, z) in enumerate(D34): put('jd%d' % i, cyl((x,BY1-6.0,z), Y, 1.99, 11.8))
    put('hub', hub_b()); put('seal', turn((0,37.8,0), Y, [(20.02,5.8),(20.02,3.4),(20.6,2),(21.4,4.6),(24,5.4),(24,0),(25.95,0),(25.95,7)]))
    for i, (x, z) in enumerate(H25): put('hs%d' % i, screw('cap', (x,42.3,z), Y, 4, 10, 7, 4, 3, 2))
    for i, (x, z) in enumerate(H24): put('hd%d' % i, cyl((x,42.5,z), Y, 1.99, 10))
    # arms
    for s, q in ((1,'L'),(-1,'R')):
        put('arm'+q, arm_b(s)); d = (-s,0,0); put('pad'+q, turn((s*76.2,-22,14+DZ), (s,0,0), [(0,0),(7.2,0),(8,.8),(8,5.2),(0,5.2)])); put('clamp'+q, setscrew((s*95.4,-22,14+DZ), d, 8, 14, 4, 5)); put('height'+q, setscrew((s*70,-5.75,37.4+DZ), mZ, 6, 8.8, 3, 4))
        for i, (x, z) in enumerate(ARM_B): put('as%s%d' % (q, i), screw('cap', (s*x,-11.5,z), Y, 6, 20, 10, 6, 5, 3))
    # battery side : the box, its door, the plug, the swap pack and the 9 V backup
    put('bbox', box_b()); put('bdoor', door_b()); pack_b()
    o, i = GO+1.2, GO-1.2; put('bdring', cut(bxx(XB1-1.45, XB1-.02, YQ0-o, YQ1+o, -ZQ-o, ZQ+o, RQ+o), bxx(XB1-2, XB1+1, YQ0-i, YQ1+i, -ZQ-i, ZQ+i, RQ+i)))   # door O-ring, squeezed
    o, i = 5.7, 3.3; y1, y2, z1, z2 = SLOT; put('bxring', cut(bxx(XB0+.02, XB0+1.45, y1-o, y2+o, z1-o, z2+o, 6.9+o), bxx(XB0-1, XB0+2, y1-i, y2+i, z1-i, z2+i, 6.9+i)))
    for i, (y, z) in enumerate(DS): put('ds%d' % i, screw('cap', (XB1+DT-4.4,y,z), mX, 4, 10, 7, 4, 3, 2))
    for i, (y, z) in enumerate(XS): put('xs%d' % i, screw('flat', (XQ0,y,z), mX, 4, 12, 8.0, 0, 2.5, 1.5))
    put('bfoam', bxx(155.2, XB1-.02, 40, 104, -25, 25, 3))
    y0, z0 = SOCK; k = fuse(bxx(XQ0+.02, XQ0+2, y0-4.55, y0+4.55, z0-13.55, z0+13.55, 1.5), bxx(XQ0+2, XQ0+10.7, y0-4.05, y0+4.05, z0-7.75, z0+7.75, 1.0), bxx(XB0+.2, XQ0, y0-4.05, y0+4.05, z0-7.75, z0+7.75, 1.0))
    put('sock', fuse(k, cyl((XB0-4,y0,z0+3.6), X, 2.25, 4.21), cyl((XB0-4,y0,z0-3.6), X, 2.25, 4.21))); put('sockp', bxx(XQ0+10.7, XQ0+25.7, y0-4.3, y0+4.3, z0-8.0, z0+8.0, 1.0))
    for s, q in ((1,'0'),(-1,'1')): put('ks'+q, screw('cap', (XQ0+2,y0,z0+s*10.2), mX, 2.5, 6, 4.5, 2.5, 2, 1.2))
    put('b9v', bxx(109.5, 136.0, 9.05, 26.55, -27.3, 21.2, 1.0)); put('b9t', fuse(cyl((116.1,17.8,21.2), Z, 2.9, 2.4), cyl((128.8,17.8,21.2), Z, 3.6, 2.4)))
    put('b9snap', bxx(111.0, 133.5, 10.0, 25.5, 23.6, 28.9, 2.0))
    u = poly([(108.6,YQ0), (136.9,YQ0), (136.9,25.9), (136.1,25.9), (136.1,YQ0+.8), (109.4,YQ0+.8), (109.4,25.9), (108.6,25.9)]); put('b9clip', cut(slab((0,0,-10.5), Z, X, u, 16), cyl((122.75,YQ0+1.8,-2.5), mY, 1.6, 2.6)))   # Keystone 79, spring steel
    put('cs9', screw('button', (122.75,YQ0+.8,-2.5), mY, 3, 5, 5.7, 1.65, 2, 1.0))
    # control side
    put('canb', bxy(-82, -58, 6.6, 15.6, -24, 24, 2)); put('atom', bxy(-82, -58, 15.6, 24.6, -24, 0, 2)); put('term', bxy(-80, -60, 15.6, 22.6, 6, 22, .6)); put('buck', bx(-87.6, -86.0, 28, 46, 7, 25, .7)); put('buckl', bx(-86.0, -82.6, 33, 41, 12, 20, 1.0))
    put('psw', bx(53.1, 54.7, 73.0, 98.4, -10.15, 10.15, .7)); put('pswf', bx(50.6, 53.1, 80.5, 90.5, -5, 5, .5))            # power switch board, 25.4 x 20.3 x 4.1, on the wall of the pod
    # port, button, vent
    put('port', cut(turn((PXB,YF-25,PZB), Y, [(0,0),(13.4,0),(13.9,.5),(13.9,25),(18,25),(18,27.7),(17.2,28.5),(0,28.5)]), [cyl((PXB+s*7.5,YF+2.3,PZB), Y, 4.6, 5) for s in (1,-1)]))
    put('portnut', ringy(PXB, BY1-5.2, BY1-.1, PZB, 17.6, 14.0, .5))
    for s, q in ((1,'a'),(-1,'b')): put('pad_'+q, cyl((PXB+s*7.5,YF+2.3,PZB), Y, 4.5, .9)); put('tab'+q, bx(PXB+s*7.5-3.15, PXB+s*7.5+3.15, YF-31, YF-25, PZB-.4, PZB+.4))
    put('button', turn((BTNB[0],YF-18.5,BTNB[1]), Y, [(0,0),(5.95,0),(5.95,18.5),(7.8,18.5),(7.8,20),(6.8,20.6),(5.2,20.6),(5.2,20),(0,20)])); put('vent', turn((VENTB[0],YF-10.5,VENTB[1]), Y, [(0,0),(5.95,0),(5.95,10.5),(7.8,10.5),(7.8,13),(7.2,13.6),(0,13.6)]))
    # robot side, drawn 62 mm off the port
    y = YF+3.5+62; put('clip', turn((PXB,y,PZB), Y, [(0,.6),(5,.6),(5,0),(17.7,0),(18.5,.8),(18.5,17),(17,18.5),(0,18.5)])); put('cable', cyl((PXB,y+9.5,PZB-18.5), mZ, 3.4, 26))
    h = turn((PXB,y+5,PZB), Y, [(0,0),(30.7,0),(31.5,.8),(31.5,HLD-.8),(30.7,HLD),(0,HLD)]); h = cut(h, cyl((PXB,y,PZB), Y, 18.8, 18.7)); h = cut(h, bx(PXB-4.5, PXB+4.5, y, y+14.5, PZB-50, PZB-5)); h = cut(h, [cyl((PXB+a,y,PZB+c), Y, 3.3, 40) for a, c in [pol(25,45+90*k) for k in range(4)]]); h = cut(h, cyl((PXB-40,y+11,PZB), X, 1.65, 30), cyl((PXB,y+11,PZB+10), Z, 1.65, 30))
    h = cut(h, bx(PXB+24, 0, y, y+60, -50, 50)); h = cut(h, bx(PXB+19.2, 0, y, y+60, -11, 11)); h = cut(h, bx(PXB+10, 0, y, y+19.6, -6, 6)); put('holder', h)
    put('hseta', setscrew((PXB,y+11,PZB+30.6), (0,0,-1), 4, 12, 2, 2.5)); put('hsetb', setscrew((PXB-30.6,y+11,PZB), (1,0,0), 4, 12, 2, 2.5))
    vise()
