"""The vise drive drawn again for a 10 in FDM printer, version P1. For trying things out, not for cutting metal parts.  Runs after vise.py, drive_b.py, wires_b.py and sensor_b.py in the same namespace.  Units mm.

Same outside size and the same bought parts in the same places as the metal drive (rev B8). What is different, and why :
  the clamp arms are parts of their own, so the housing lies flat on the bed, and an arm that doesn't fit is a short reprint
  every hole and pocket runs straight up in the printer, or closes at 45 degrees. nothing needs support
  brass inserts and steel nuts instead of threads in plastic
  the cover is open at the back and gets a cap of its own. a closed one would need support inside
  the wires to the battery side lie in an open trench, so there's no hole to drill from the end and no plug
  a hub in two halves, so the hex keeps its corners and gets thick walls. no seals and no O-rings : it stays dry
"""
YB = 2.0                                                        # flat back of the housing. the arms are bolted on here
WELL, PASS = (32.5, 39.2, 18.0, 30.9), (45.0, 21.5)             # corner where the wires go up, and their way there, as in the first prints. the metal housing has drilled holes instead
YQ0, YL, YC0, YCF, YP = 14.5, 57.5, 91.0, 95.0, 15.5            # battery bay as in the first prints : floor, ledge, inside and outside of the cover, back of the pack. in metal the wall behind the pack is thin. here the arms' screws need it
SOCK, LEAD, UPS = (63.6, 14.95), (56.4, 22.3), ((36.8, 21.2), (35.1, 25.0), (37.8, 25.2))     # the plug, the 9 V leads, and the three wires where they go up (x, z)
RI, RC, RS = 2.8, 2.25, 4.7                                     # hole for an M4 heat-set insert 5.6 mm, M4 clearance, sunk hole for an M4 flat head
PAX, PZ0, PZ1, PLY = 76.8, 0.0, 56.0, -14.5                     # arms : inside face, bottom, top, how far the ledge reaches back
ARM = [(87.5, 11.0), (87.5, 33.3), (95.9, 5.6), (95.9, 38.5)]     # M4 x 30 from the back of the arms into the housing (x, z). an arm comes off without opening anything. the longest screw of the drive, so that none that comes with it can reach the battery
AXO = 101.9                                                     # outside face of the arms
HXB, HYP = 68.5, -5.5                                           # height screw (x, y), close to the root of the ledge
DSP = [(x, s*37.5) for x in (54.0, 87.0, 119.5) for s in (1,-1)]   # battery cover screws, a little further in than on the metal one
YT = 110.25                                                     # open end of the cover = seat of the cap
CAPS = [(25.0,38.0), (-25.0,38.0), (32.9,-32.9), (-32.9,-32.9)]     # cap screws M3 (x, z)
HXP = HEX+.45                                                   # hex in the hub, across the flats
SKIN = 0.4                                                      # thin skins that close the joint's screw holes, so their seats print without support. drill them out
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
def phouse():
    b = slab((0,BY1,0), mY, X, HOUSE, BY1-YB, (), 0, .8)
    # from the back : room for the hub, closing at 45 degrees up to the joint's seat
    b = cut(b, turn((0,YB-1,0), Y, [(0,0),(38,0),(38,24.5-YB+1),(26,36.5-YB+1),(26,48-YB+1),(0,48-YB+1)])); b = cut(b, cyl((0,47.5,0), Y, 30.7, 30))
    b = cut(b, [cyl((x,20,z), Y, 4.7, 24.25) for x, z in J34]); b = cut(b, [cyl((x,44.25+SKIN,z), Y, RC, 40) for x, z in J34]); b = cut(b, [cyl((x,BY1-6.4,z), Y, 2.05, 10) for x, z in D34])
    # controller bay and the wire notches into it, as in the metal housing
    b = cut(b, bxy(-88, -44, 6, BY1+5, -37, 37, 6.6)); b = fuse(b, slab((0,0,-39), Z, X, poly([(-91,4),(-82.4,4),(-82.4,18),(-89.4,25),(-91,25)]), 78)); b = cut(b, bxy(-50, -39.0, 58, BY1+5, -9, 9, 3.2), bxy(-50, -WELL[0], 54, BY1+5, WELL[2], WELL[3], 3.2))
    # battery bay with the ledge for the plug
    b = cut(b, bxy(XQ0, XQ1, YQ0, BY1+5, -ZQ, ZQ, RQ)); b = fuse(b, bx(XQ0-3, XP0, YQ0-3, YL, ZL, ZQ+3))
    x0, z0 = SOCK; b = cut(b, bxy(x0-4.4, x0+4.4, 39.5, YL+1, z0-8.3, z0+8.3, 1.5)); b = cut(b, [cyl((x0,YL-7,z0+s*10.2), Y, 1.1, 8) for s in (1,-1)])
    # wires : up beside the joint, and an open trench from there to the plug
    W = rpoly([(WELL[0],WELL[2],3.2),(36.5,WELL[2],2),(38.5,16.4,2),(x0-1,16.4,3.2),(x0-1,27.0,3.2),(WELL[1],27.0,2),(WELL[1],WELL[3],3.2),(WELL[0],WELL[3],3.2)]); b = cut(b, slab((0,BY1+5,0), mY, X, W, BY1+5-39.8))
    # inserts : covers from the front, arms from the back
    b = cut(b, [cyl((x,BY1-10.5,z), Y, RI, 12) for x, z in CS_B+DSP]); b = cut(b, [cyl((s*x,YB-1,z), Y, RI, 11.5) for x, z in ARM for s in (1,-1)])
    gx, gy = GLD; return cut(b, turn((gx,gy,34), Z, [(0,0),(5.3,0),(5.3,9.2),(6.2,10.1),(0,10.1)]))      # M12 gland of the sensor cable. tap it, or turn the gland in
def parm(s):
    """one clamp arm. s : +1 battery side, -1 controller side. prints on its outer side, so the layers run along the pull of the side screw. every pocket on that side opens upward"""
    q = lambda x0, x1: tuple(sorted((s*x0, s*x1))); lx, ly, lz = LIP; lx = 59.0; O = [(lx,lz,2),(PAX,lz,2),(PAX,PZ0,2),(AXO-3,PZ0,0),(AXO,PZ0+3,0),(AXO,PZ1-3,0),(AXO-3,PZ1,0),(lx,PZ1,3)]
    a = slab((0,YB,0), mY, X, rpoly([(s*x,z,r) for x, z, r in (O if s > 0 else O[::-1])]), YB-AY, (), .6, 0); a = cut(a, bx(*q(lx-5, PAX+.4), AY-5, PLY, lz-2.4, PZ1+5))
    a = cut(a, bxy(*q(70, 80), AY-1, -13.7, ZPAD-8.4, ZPAD+8.4, 1)); a = cut(a, hexbar((s*79.5,-22,ZPAD), (s,0,0), Y, 10.35, 5.9)); a = cut(a, cyl((s*79,-22,ZPAD), (s,0,0), 3.3, 30))      # pad, behind it a pocket for the M6 nut of the side screw
    a = cut(a, hexbar((s*HXB,HYP,lz-1), Z, Y, 10.35, 6.3)); a = cut(a, cyl((s*HXB,HYP,lz-1), Z, 3.3, 30))      # M6 for the height with its nut underneath
    return cut(a, [sunk(s*x, z, -19.5, AY-1, YB+1, 4.5) for x, z in ARM])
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
    c = slab((0,YF,0), mY, X, OUTLINE, FL, (), .3, .5); c = fuse(c, _can(BY1+3, YT))
    for k in _bore(BY1-3, YT+3): c = cut(c, k)
    c = cut(c, cyl((PXB,BY1-5,PZB), Y, 14.2, 30), [cyl((x,BY1-5,z), Y, 6.15, 30) for x, z in (BTNB, VENTB)]); c = cut(c, [sunk(x, z, YF-.2, YF+1, BY1-2) for x, z in CS_B]); return cut(c, [cyl((x,YT-12,z), Y, 1.3, 13) for x, z in CAPS])
def pcap():
    """flat, prints with its outside down. holes let the joint's heat out"""
    c = _can(YT, YE, True); c = fuse(c, ringy(0, YT-1.8, YT+1, 0, 38.5, 36.3)); x0, x1, z0, z1 = WELL; c = cut(c, bxy(-45.5, -18, YT-3, YT-.001, -10, 10, 4), bxy(17.5, x1+.5, YT-3, YT-.001, z0-.5, z1+.5, 3.2), bxy(-x1-.5, -17.5, YT-3, YT-.001, z0-.5, z1+.5, 3.2))
    c = cut(c, [turn((x,YE+.01,z), mY, [(0,0),(3.2,0),(1.7,1.5),(1.7,6),(0,6)]) for x, z in CAPS]); return cut(c, [cyl((*pol(r, a)[:1],YT-3,pol(r, a)[1]), Y, 2.6, 10) for r, n in ((0,1),(11,6),(22,12)) for a in [360*k/n+(0 if n != 12 else 15) for k in range(n)]])
def pbat():
    """battery cover : a plain box lid, prints on its front face"""
    c = slab((0,YCF,0), mY, X, BCOV, YCF-BY1, (), 1.0, .5); c = cut(c, bxy(XQ0, XQ1, BY1-1, YC0, -ZQ, ZQ, RQ)); return cut(c, [sunk(x, z, 75.25, YCF+1, BY1-1) for x, z in DSP])
YH, HUBS = 38.3, [pol(19.5,30+60*k) for k in range(6)]            # where the hub's two halves meet, and the six screws that hold them together
def phub():
    """hub, the half with the hex. whole flats and thick walls : the joint's own screws sit in the other half, not in the corners of the hex. stands on its flat side"""
    h = turn((0,HY0,0), Y, [(0,0),(25,0),(26.5,1.5),(26.5,32-HY0),(23.5,35-HY0),(23.5,YH-HY0-.5),(23,YH-HY0),(0,YH-HY0)]); h = cut(h, hexbar((0,0,0), Y, X, HXP, 45)); h = cut(h, cone((0,HY0-.1,0), Y, 13.2, 11.0, 2.2)); return cut(h, [sunk(x, z, 29.5, HY0-1, YH+1) for x, z in HUBS])
def pplate():
    """hub, the half on the joint. the joint's six screws and three pins, and inserts further out for the hex half"""
    p = turn((0,YH,0), Y, [(0,0),(23,0),(23.5,.5),(23.5,JY-YH-.5),(23,JY-YH),(0,JY-YH)]); p = cut(p, [cyl((x,YH-1,z), Y, 3.8, 5.0) for x, z in H25]); p = cut(p, [cyl((x,40,z), Y, RC, 10) for x, z in H25]); return cut(p, [cyl((x,41.8,z), Y, 2.05, 8) for x, z in H24], [cyl((x,YH-1,z), Y, RI, 12) for x, z in HUBS])
def ppad(s): return cut(turn((s*76.2,-22,ZPAD), (s,0,0), [(0,0),(7.2,0),(7.8,.6),(7.8,3.4),(0,3.4)]), cone((s*79.7,-22,ZPAD), (-s,0,0), 2.4, .8, 1.6))
def ptest():
    """small plate to print first : hex, M12 gland, M6 nut, insert, sunk screw. everything has to go in by hand, the insert with a soldering iron"""
    t = slab((0,0,0), Z, X, rrect(0,0,78,30,3), 8.0, (), .5, 0); t = cut(t, hexbar((14.5,15,-1), Z, X, HXP, 10)); t = cut(t, cyl((33.5,15,-1), Z, 5.3, 10)); t = cut(t, hexbar((47,15,2.8), Z, X, 10.35, 6)); t = cut(t, cyl((47,15,-1), Z, 3.3, 6))
    t = cut(t, cyl((59.5,15,-1), Z, RI, 10)); return cut(t, turn((70,15,8.01), mZ, [(0,0),(RS,0),(RC,RS-RC),(RC,9),(0,9)]))
def insert_(p, d): return cut(cyl(p, d, 2.75, 8.0), cyl(np.asarray(p, float)-np.asarray(d, float), d, 1.99, 10))
PRINT = {}                                                       # name -> (solid, how many for one drive, name for people, side that goes up in the printer)
def build_p():
    """swaps the metal parts of make_b() for the printed ones, and the screws that change with them"""
    for k in [k for k in P if k in ('body','cover','bdoor','hub','seal','oring','bdring','bplug','padL','padR','clampL','clampR','heightL','heightR','holder','clip','cable','hseta','hsetb') or k[:2] in ('ls','ds','jw')]: P.pop(k)
    put('p_house', phouse()); put('p_armL', parm(1)); put('p_armR', parm(-1)); put('p_cover', pcover()); put('p_cap', pcap()); put('p_bat', pbat()); put('p_hub', phub()); put('p_plate', pplate()); put('p_padL', ppad(1)); put('p_padR', ppad(-1))
    fl = lambda n, x, y, z, d, L=16: put(n, screw('flat', (x,y,z), d, 4, L, 8.4, 0, 2.5, 1.5))
    for i, (x, z) in enumerate(CS_B): fl('ls%d' % i, x, YF-.65, z, mY); put('il%d' % i, insert_((x,BY1-.2,z), mY))
    for i, (x, z) in enumerate(DSP): fl('ds%d' % i, x, 74.8, z, mY); put('id%d' % i, insert_((x,BY1-.2,z), mY))
    for i, (x, z) in enumerate(HUBS): fl('hp%d' % i, x, 29.95, z, Y); put('ih%d' % i, insert_((x,YH+.1,z), Y))
    for s, q in ((1,'L'),(-1,'R')):
        for i, (x, z) in enumerate(ARM): fl('ao%s%d' % (q, i), s*x, -19.25, z, Y, 30); put('io%s%d' % (q, i), insert_((s*x,YB+.2,z), Y))
        put('clamp'+q, setscrew((s*94.8,-22,ZPAD), (-s,0,0), 6, 16, 3, 2.5)); put('n6s'+q, cut(hexbar((s*80.3,-22,ZPAD), (s,0,0), Y, 10.0, 5.0), cyl((s*79,-22,ZPAD), (s,0,0), 2.99, 9)))
        put('height'+q, setscrew((s*HXB,HYP,BED+16.02), mZ, 6, 16, 3, 4)); put('n6'+q, cut(hexbar((s*HXB,HYP,LIP[2]+.1), Z, Y, 10.0, 5.0), cyl((s*HXB,HYP,LIP[2]-1), Z, 2.99, 8)))
    for i, (x, z) in enumerate(J34): put('jw%d' % i, ringy(x, 43.25, 44.25, z, 4.5, 2.15))
    for i, (x, z) in enumerate(CAPS): put('pc%d' % i, screw('flat', (x,YE-.05,z), mY, 3, 12, 5.8, 0, 2, 1.1))
    PRINT.update(P1=(P['p_house'],1,'Housing',(1,1)), P2=(P['p_armL'],1,'Clamp arm, battery side',(0,-1)), P3=(P['p_armR'],1,'Clamp arm, controller side',(0,1)), P4=(P['p_cover'],1,'Cover',(1,1)), P5=(P['p_cap'],1,'Cover cap',(1,-1)),
                 P6=(P['p_bat'],1,'Battery cover',(1,-1)), P7=(P['p_hub'],1,'Hub, hex half',(1,-1)), P8=(P['p_plate'],1,'Hub, joint half',(1,-1)), P9=(P['p_padL'],2,'Side pad',(0,1)), P0=(ptest(),1,'Fit test, print it first',(2,1)))
