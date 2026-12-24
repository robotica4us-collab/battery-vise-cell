"""The vise drive drawn again for a 10 in FDM printer, version P2, with the clamp arms built into the housing. For trying things out, not for cutting metal parts.  Runs after vise.py, drive_b.py, wires_b.py and sensor_b.py in the same namespace.  Units mm.

Same outside size and the same bought parts in the same places as the metal drive (rev B9). What is different, and why :
  the housing prints lying on its top. arms and ledges are flush with that top, so they lie on the bed as well, and the layers run along every pull
  what would be a wide flat ceiling in the printer closes at 45 degrees, or gets a rib halfway. nothing needs support
  brass inserts instead of M4 threads in plastic. the four M6 set screws sit in long tapped holes, as in metal
  the arms' inside corners are filled in, where the metal ones are cut free for the corner of the vise bed
  the cover is open at the back and gets a cap of its own. a closed one would need support inside
  the wires to the battery side lie in an open trench, so there's no hole to drill from the end and no plug
  a hub in two halves, so the hex keeps its corners and gets thick walls. no seals and no O-rings : it stays dry
"""
WELL = (32.5, 39.2, 18.0, 30.9)                                 # corner beside the joint where the wires go up inside the cover, a little bigger than in the metal cover
RI, RC, RS = 2.8, 2.25, 4.7                                     # hole for an M4 heat-set insert 5.6 mm, M4 clearance, sunk hole for an M4 flat head
PAX = 77.2                                                      # inside faces of the arms (x), 1 mm beside the vise bed. the metal ones have 0.2, but this housing can't be filed as easily as reprinted
BZT = 50.0                                                      # top of housing, arms and covers. the metal one ends at 44. the ledges over the vise bed carry the whole torque, and 6.7 mm of plastic is too little for that
LY, GUS = -13.0, 8.0                                            # the ledge runs along the whole back from arm to arm, reaches this far over the bed (y), and is widened by this much where it meets an arm
FA = 8.0                                                        # how much the arms spread underneath, where they meet the back
GR = 3.5                                                        # round groove in the corner under the ledge. a sharp corner there is where the layers would start to pull apart
HXB, HYP = 67.0, -7.0                                           # height screw (x, y)
RT6 = 2.6                                                       # hole to tap M6, for the height screws in the ledge and the side screws in the arms. long threads, so they need no steel
CT = 4.0                                                        # the two long edges that lie on the bed are chamfered, not round
ZB, RIB = -31.0, (73.1, 75.1)                                   # battery bay : its lower side, 1 mm lower than in metal, and the rib between the 9 V cell and the pack (x)
YT0, ZT = 26.6, (17.7, 27.3)                                    # trench for the wires to the battery side : how deep, and from where to where (z)
DSP = [(x, s*37.5) for x in (54.0, 87.0, 119.5) for s in (1,-1)]   # battery cover screws, a little further in than on the metal one
YT = 110.25                                                     # open end of the cover = seat of the cap
CAPS = [(25.0,38.0), (-25.0,38.0), (32.9,-32.9), (-32.9,-32.9)]     # cap screws M3 (x, z)
HXP = HEX+.45                                                   # hex in the hub, across the flats
def rpoly(pts):
    """outline from (x, y, radius) corners, counter-clockwise"""
    n = len(pts); S = []; C = []
    for i in range(n):
        a, p, b = (np.array(pts[(i+k) % n][:2], float) for k in (-1, 0, 1)); r = pts[i][2]; u = (p-a)/np.linalg.norm(p-a); v = (b-p)/np.linalg.norm(b-p); t = u[0]*v[1]-u[1]*v[0]
        if not r: C.append((tuple(p), tuple(p), None, True)); continue
        l = r*math.tan(math.acos(max(-1, min(1, float(u@v))))/2); s = p-u*l; e = p+v*l; m = np.array([-u[1], u[0]])*(1 if t > 0 else -1); C.append((tuple(s), tuple(e), tuple(s+m*r), t > 0))
    for i in range(n):
        s, e, c, ccw = C[i]
        if c: S.append(('a', s, e, c, ccw))
        S.append(('l', e, C[(i+1) % n][0]))
    return S
def sunk(x, z, rim, wide, end, RS=RS):
    """hole for an M4 flat head along Y, all in one piece. wide : where the wide part starts, outside the plastic. rim : where it begins to close at 45 degrees. end : other side. the head ends up half a millimeter below the rim"""
    s = 1 if end > wide else -1; h = abs(rim-wide); return turn((x,wide,z), (0,s,0), [(0,0),(RS,0),(RS,h),(RC,h+RS-RC),(RC,abs(end-wide)),(0,abs(end-wide))])
HOUSEP = rpoly([(-BX,-BZ,6),(XH1,-BZ,6),(XH1,BZT-CT,0),(XH1-CT,BZT,0),(CT-BX,BZT,0),(-BX,BZT-CT,0)])      # housing and covers seen from the front
OUTP = rpoly([(-BX,-BZ,6),(XC,-BZ,2),(XC,BZT,2),(CT-BX,BZT,0),(-BX,BZT-CT,0)]); BCOVP = rpoly([(XC+.5,-BZ,2),(XH1,-BZ,6),(XH1,BZT-CT,0),(XH1-CT,BZT,0),(XC+.5,BZT,2)])
def tent(r, y0, y1, h):
    """the lower side of a round hole along Y, closed at 45 degrees with a short flat, h below the axis. it is the ceiling in the printer"""
    d = .975*r*math.sqrt(2); a = .45*d; return slab((0,y1,0), mY, X, poly([(-a,a-d),(h-d,-h),(d-h,-h),(a,a-d)]), y1-y0)      # the slopes cut a little into the round, so nothing is tangent
def pocket(x0, x1, y0, y1, z0, z1, r, c):
    """pocket from the front, round at the top, with 45 degree corners at the bottom"""
    return slab((0,y1,0), mY, X, rpoly([(x0+c,z0,0),(x1-c,z0,0),(x1,z0+c,0),(x1,z1,r),(x0,z1,r),(x0,z0+c,0)]), y1-y0)
def phouse():
    b = slab((0,BY1,0), mY, X, HOUSEP, BY1-BY0, (), 0, .8)
    lx, u = XREL, REL+CH+6; b = cut(b, slab((-lx,0,0), X, Y, poly([(-5,-BZ-6),(u,-BZ-6),(REL,CH-BZ),(REL,BZT-CH),(u,BZT+6),(-5,BZT+6)]), 2*lx))      # the back is relieved in the middle, as on the metal one
    for s in (1, -1): b = parm(b, s)
    b = pledge(b)
    # from the back : room for the hub, and the joint's screws. from the front : the joint's seat
    b = cut(b, turn((0,1,0), Y, [(0,0),(38,0),(38,23.5),(26,35.5),(26,47),(0,47)])); b = cut(b, tent(38, 1, 24.5, 40.0)); b = cut(b, cyl((0,47.5,0), Y, 30.7, 30)); b = cut(b, tent(30.7, 47.5, BY1+5, 33.5))
    b = cut(b, [cyl((x,20,z), Y, 4.7, 24.25) for x, z in J34]); b = cut(b, [cyl((x,40,z), Y, RC, 40) for x, z in J34]); b = cut(b, [cyl((x,BY1-6.4,z), Y, 2.05, 10) for x, z in D34])
    # controller bay, filled at 45 degrees at the top of its back, behind the groove under the ledge, and the wire notches into it
    b = cut(b, cut(pocket(-88, -44, 6, BY1+5, -37, 37, 6.6, 4), slab((-90,0,0), X, Y, poly([(4.0,25.0),(18.0,39.0),(4.0,39.0)]), 48))); b = cut(b, bxy(-50, -39.0, 58, BY1+5, -9, 9, 3.2), bxy(-50, -WELL[0], 54, BY1+5, WELL[2], WELL[3], 3.2))
    # battery bay with the ledge for the plug, and a rib that carries the lower side in the printer. in front of the ledge the rib starts at 45 degrees
    b = cut(b, pocket(XQ0, XQ1, YQ0, BY1+5, ZB, ZQ, RQ, 4)); b = fuse(b, bx(XQ0-3, RIB[1], YQ0-3, YL, ZL, ZQ+3)); b = fuse(b, slab((RIB[0],0,0), X, Y, poly([(YQ0-1.5,ZB-1.5),(BY1-1,ZB-1.5),(BY1-1,ZL-(BY1-.4-YL)),(YL-2.6,ZL+2),(YQ0-1.5,ZL+2)]), RIB[1]-RIB[0]))
    x0, z0 = SOCK; b = cut(b, bxy(x0-4.4, x0+4.4, YW, YL+1, z0-8.3, z0+8.3, 1.5)); b = cut(b, [cyl((x0,YL-7,z0+s*10.2), Y, 1.1, 8) for s in (1,-1)])
    # wires : up beside the joint, an open trench from there to the plug, and the last bit covered, so the plug's upper screw has something to hold on to
    b = cut(b, bxy(UP[0], x0-5.4, YT0, BY1+5, ZT[0], ZT[1], 2)); b = cut(b, bxy(x0-9, x0+1.6, YT0, 36.0, ZT[0], ZT[1], 2)); b = cut(b, cyl((UP[0],YT0,UP[1]), Y, 4.3, BY1+5-YT0)); b = cut(b, bxy(WELL[0], WELL[1], 39.8, BY1+5, WELL[2], WELL[3], 3.2))
    b = cut(b, [cyl((x,BY1-10.5,z), Y, RI, 12) for x, z in CS_B+DSP])                # inserts for the covers
    gx, gy = GLD; return clean(cut(b, turn((gx,gy,34), Z, [(0,0),(5.3,0),(5.3,BZT-34.8),(6.2,BZT-33.9),(0,BZT-33.9)])))      # M12 gland of the sensor cable. tap it, or turn the gland in
def pledge(b):
    """the ledge over the vise bed, along the whole back. it carries the torque, so its ends run round into the arms, and the corner under it is a round groove, not a sharp one"""
    lz, y = LIP[2], BY0; w = PAX+3; a = slab((0,4.0,0), mY, X, rpoly([(-w,lz-4,0),(-PAX,lz-4,0),(-PAX,lz,2.5),(PAX,lz,2.5),(PAX,lz-4,0),(w,lz-4,0),(w,BZT,0),(-w,BZT,0)]), 4.0-LY+GUS)
    a = cut(a, slab((0,0,lz-5), Z, X, poly([(-w,LY-GUS-3),(w,LY-GUS-3),(PAX-GUS,LY),(GUS-PAX,LY)]), BZT-lz+7)); b = cut(fuse(b, a), cyl((2-PAX,y,lz+1.0-GR), X, GR, 2*PAX-4))
    return cut(b, [cyl((s*HXB,HYP,lz-1), Z, RT6, 30) for s in (1, -1)])      # height screws
def parm(b, s):
    """one clamp arm on the back of the housing b. s : +1 battery side, -1 controller side. same place as on the metal housing, with filled corners, because plastic layers don't like sharp ones"""
    q = lambda x0, x1: tuple(sorted((s*x0, s*x1))); lz = LIP[2]; o = lambda L: L if s > 0 else L[::-1]; f = lambda L: rpoly(o([(s*x,z,r) for x, z, r in L])); y = BY0
    pl = lambda L, z0, z1: slab((0,0,z0), Z, X, poly(o([(s*x,y) for x, y in L])), z1-z0)
    a = slab((min(s*PAX,s*AX1),0,0), X, Y, poly([(4.0,AZ0-FA-4.0+y),(4.0,BZT),(AY,BZT),(AY,AZ0+CH),(AY+CH,AZ0),(y-FA,AZ0)]), AX1-PAX)      # arm, seen from the side. underneath it runs into the back at 45 degrees
    if s < 0: a = cut(a, slab((0,6.0,0), mY, X, poly([(-AX1-3,BZT-CT-3),(CT-AX1+3,BZT+3),(-AX1-3,BZT+3)]), 8.0-AY))
    b = fuse(b, a)
    b = fuse(b, pl([(PAX-1.1,y),(PAX,y-1.1),(PAX+1,y-1.1),(PAX+1,y+1),(PAX-1.1,y+1)], AZ0-FA+3, lz-6))      # corners filled in at 45 degrees : arm and back on the inside, and on the outside
    if s > 0: b = fuse(b, pl([(AX1-1,y-4),(AX1,y-4),(AX1+4,y),(AX1+4,y+1),(AX1-1,y+1)], AZ0+1.6, BZT))
    b = cut(b, bxy(*q(70, 80.4), AY-1, -13.7, ZPAD-8.4, ZPAD+8.4, 1)); return cut(b, cyl((s*79,-22,ZPAD), (s,0,0), RT6, 30))      # slot for the pad, and the side screw behind it
def _can(y0, y1, both=False):
    """outline of the cover behind the flange, from y0 to y1 : the round can, the bump for the joint's plug, the two wire corners and four screw posts. drawn too long, each a bit different, then cut off flat"""
    x0, x1, z0, z1 = WELL; e = iter((.31, .62, .93, 1.27, 1.58, 1.83, 2.14, 2.45)); B_ = 200.0
    def k(f): d = next(e); return f(y0-d, y1+d)
    c = k(lambda a, b: cyl((0,a,0), Y, R_CAN, b-a)); c = fuse(c, k(lambda a, b: bxy(-48.5, -20, a, b, -13, 13, 5)))
    c = fuse(c, k(lambda a, b: slab((0,b,0), mY, X, rr4(16, -14, x1+4.7, z1+3.9, 0, 0, 10, 0), b-a))); c = fuse(c, k(lambda a, b: slab((0,b,0), mY, X, rr4(-x1-4.7, 5, -16, z1+3.9, 0, 0, 0, 10), b-a)))
    for x, z in CAPS: c = fuse(c, k(lambda a, b: cyl((x,a,z), Y, 4.5, b-a)))
    c = cut(c, bx(-B_, B_, y1, y1+9, -B_, B_)); return cut(c, bx(-B_, B_, y0-9, y0, -B_, B_)) if both else c
def _bore(y0, y1):
    x0, x1, z0, z1 = WELL; return [[cyl((0,y0,0), Y, 38.9, y1-y0)], [bxy(-45, -18, y0, y1, -9.5, 9.5, 4)], [bxy(18, x1, y0, y1, z0, z1, 3.2), bxy(-x1, -18, y0, y1, z0, z1, 3.2)]]
def pcover():
    c = slab((0,YF,0), mY, X, OUTP, FL, (), .3, .5); c = fuse(c, _can(BY1+3, YT))
    for k in _bore(BY1-3, YT+3): c = cut(c, k)
    c = cut(c, cyl((PXB,BY1-5,PZB), Y, 14.2, 30), [cyl((x,BY1-5,z), Y, 6.15, 30) for x, z in (BTNB, VENTB)]); c = cut(c, [sunk(x, z, YF-.2, YF+1, BY1-2) for x, z in CS_B]); return cut(c, [cyl((x,YT-12,z), Y, 1.3, 13) for x, z in CAPS])
def pcap():
    """flat, prints with its outside down. holes let the joint's heat out"""
    c = _can(YT, YE, True); c = fuse(c, ringy(0, YT-1.8, YT+1, 0, 38.5, 36.3)); x0, x1, z0, z1 = WELL; c = cut(c, bxy(-45.5, -18, YT-3, YT-.001, -10, 10, 4), bxy(17.5, x1+.5, YT-3, YT-.001, z0-.5, z1+.5, 3.2), bxy(-x1-.5, -17.5, YT-3, YT-.001, z0-.5, z1+.5, 3.2))
    c = cut(c, [turn((x,YE+.01,z), mY, [(0,0),(3.2,0),(1.7,1.5),(1.7,6),(0,6)]) for x, z in CAPS]); return cut(c, [cyl((*pol(r, a)[:1],YT-3,pol(r, a)[1]), Y, 2.6, 10) for r, n in ((0,1),(11,6),(22,12)) for a in [360*k/n+(0 if n != 12 else 15) for k in range(n)]])
def pbat():
    """battery cover : a plain box lid, prints on its front face"""
    c = slab((0,YCF,0), mY, X, BCOVP, YCF-BY1, (), 1.0, .5); c = cut(c, pocket(XQ0, XQ1, BY1-1, YC0, ZB, ZQ, RQ, 4)); return cut(c, [sunk(x, z, BY1+8.6, YCF+1, BY1-1) for x, z in DSP])
YH, HUBS = 38.3, [pol(19.5,30+60*k) for k in range(6)]            # where the hub's two halves meet, and the six screws that hold them together
def phub():
    """hub, the half with the hex. whole flats and thick walls : the joint's own screws sit in the other half, not in the corners of the hex. stands on its flat side"""
    h = turn((0,HY0,0), Y, [(0,0),(25,0),(26.5,1.5),(26.5,32-HY0),(23.5,35-HY0),(23.5,YH-HY0-.5),(23,YH-HY0),(0,YH-HY0)]); h = cut(h, hexbar((0,0,0), Y, X, HXP, 45)); h = cut(h, cone((0,HY0-.1,0), Y, 13.2, 11.0, 2.2)); return cut(h, [sunk(x, z, 29.5, HY0-1, YH+1) for x, z in HUBS])
def pplate():
    """hub, the half on the joint. the joint's six screws and three pins, and inserts further out for the hex half"""
    p = turn((0,YH,0), Y, [(0,0),(23,0),(23.5,.5),(23.5,JY-YH-.5),(23,JY-YH),(0,JY-YH)]); p = cut(p, [cyl((x,YH-1,z), Y, 3.8, 5.0) for x, z in H25]); p = cut(p, [cyl((x,40,z), Y, RC, 10) for x, z in H25]); return cut(p, [cyl((x,41.8,z), Y, 2.05, 8) for x, z in H24], [cyl((x,YH-1,z), Y, RI, 12) for x, z in HUBS])
def ppad(s): return cut(turn((s*76.2,-22,ZPAD), (s,0,0), [(0,0),(7.2,0),(7.8,.6),(7.8,3.4),(0,3.4)]), cone((s*79.7,-22,ZPAD), (-s,0,0), 2.4, .8, 1.6))
def ptest():
    """small plate to print first : hex, M12 gland, hole to tap M6, M4 insert, sunk screw. everything has to go in by hand, the insert with a soldering iron"""
    t = slab((0,0,0), Z, X, rrect(0,0,78,30,3), 8.0, (), .5, 0); t = cut(t, hexbar((14.5,15,-1), Z, X, HXP, 10)); t = cut(t, cyl((33.5,15,-1), Z, 5.3, 10)); t = cut(t, cyl((47,15,-1), Z, RT6, 10))
    t = cut(t, cyl((59.5,15,-1), Z, RI, 10)); return cut(t, turn((70,15,8.01), mZ, [(0,0),(RS,0),(RC,RS-RC),(RC,9),(0,9)]))
def pslice():
    """the top 18 mm of the back of the housing, with both arms and the ledge. prints in a few hours, and shows whether the arms go over the vise bed before the whole housing is printed"""
    return clean(common(P['p_house'], bx(-BX-5, BX+4.5, AY-5, 9.0, BZT-18, BZT+5)))
def insert_(p, d): return cut(cyl(p, d, 2.75, 8.0), cyl(np.asarray(p, float)-np.asarray(d, float), d, 1.99, 10))
PRINT = {}                                                       # name -> (solid, how many for one drive, name for people, side that goes up in the printer)
def build_p():
    """swaps the metal parts of make_b() for the printed ones, and the screws that change with them"""
    for k in [k for k in P if k in ('body','cover','bdoor','hub','seal','oring','bdring','bplug','padL','padR','clampL','clampR','heightL','heightR','holder','clip','cable','hseta','hsetb') or k[:2] in ('ls','ds','jw')]: P.pop(k)
    put('p_house', phouse()); put('p_cover', pcover()); put('p_cap', pcap()); put('p_bat', pbat()); put('p_hub', phub()); put('p_plate', pplate()); put('p_padL', ppad(1)); put('p_padR', ppad(-1))
    fl = lambda n, x, y, z, d, L=16: put(n, screw('flat', (x,y,z), d, 4, L, 8.4, 0, 2.5, 1.5))
    for i, (x, z) in enumerate(CS_B): fl('ls%d' % i, x, YF-.65, z, mY); put('il%d' % i, insert_((x,BY1-.2,z), mY))
    for i, (x, z) in enumerate(DSP): fl('ds%d' % i, x, BY1+8.15, z, mY); put('id%d' % i, insert_((x,BY1-.2,z), mY))
    for i, (x, z) in enumerate(HUBS): fl('hp%d' % i, x, 29.95, z, Y); put('ih%d' % i, insert_((x,YH+.1,z), Y))
    for s, q in ((1,'L'),(-1,'R')):
        put('clamp'+q, setscrew((s*90.8,-22,ZPAD), (-s,0,0), 6, 12, 3, 2.5)); put('height'+q, setscrew((s*HXB,HYP,BED+12.02), mZ, 6, 12, 3, 4))
    P['sgl'] = P['sgl'].moved((0,0,BZT-BZ))                            # the gland sits on the higher top
    for i, (x, z) in enumerate(J34): put('jw%d' % i, ringy(x, 43.25, 44.25, z, 4.5, 2.15))
    for i, (x, z) in enumerate(CAPS): put('pc%d' % i, screw('flat', (x,YE-.05,z), mY, 3, 12, 5.8, 0, 2, 1.1))
    PRINT.update(P1=(P['p_house'],1,'Housing with clamp arms',(2,-1)), P2=(P['p_cover'],1,'Cover',(1,1)), P3=(P['p_cap'],1,'Cover cap',(1,-1)), P4=(P['p_bat'],1,'Battery cover',(1,-1)),
                 P5=(P['p_hub'],1,'Hub, hex half',(1,-1)), P6=(P['p_plate'],1,'Hub, joint half',(1,-1)), P7=(P['p_padL'],2,'Side pad',(0,1)), P0=(ptest(),1,'Fit test, print it first',(2,1)), P0b=(pslice(),1,'Arm fit test, print it second',(2,-1)))
