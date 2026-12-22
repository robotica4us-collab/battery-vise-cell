"""Camera box, rev A.  Sits on top of the Haas's control, reads its screen and the light on top of it, and presses CYCLE START with a finger.
Runs after vise.py and wires_b.py in the same namespace.  Units mm.

Origin : top edge of the control's front panel, halfway between its two middle screws.  X = to the right, Z = up, -Y = toward the operator.
The control is measured off a photo, with its 15 in screen as the ruler. The sizes in PANEL have to be checked on the machine before anything is cut.
"""
px = lambda u: (u-9.0)*25.4; pz = lambda v: -7.62-v*25.4          # PANEL : inches right of and below the top left panel screw
SCREW_U, SCREW_V = (0.0, 6.0, 12.0, 18.0), (0.0, 6.5, 13.0, 19.6)
CSU, FHU, BTV = 1.2, 3.4, 18.1                                  # CYCLE START, FEED HOLD
STICK = 12.0                                                    # how far CYCLE START stands out of the panel. Not measured
LAMP = (px(16.2), 52.0, 26.7)                                   # light on top of the control : x, y (a guess), radius
XL, XR, ZT = -115.0, 95.0, 113.0; YF, YB, YC = -8.0, 35.0, 40.0 # housing : left, right, top ; front face, back rim, outside of the back cover
DX, DZ = -20.3, 57.0                                            # middle of the touchscreen
AX = 72.0; TH = math.radians(43.5); L0 = np.array([AX, -112.0, 6.0]); NV = np.array([0, math.cos(TH), -math.sin(TH)]); UV = np.array([0, math.sin(TH), math.cos(TH)])      # camera : middle of its board, the way it looks, up on its board
STOPB = (73.0, 74.0)
USB_, SD_, JACK, GLAND = (20.0, 86.0), (20.0, 52.0), (28.0, 22.0), (9.0, 22.0)      # in the left wall : y, z
CS = np.array([px(CSU), 0, pz(BTV)]); PIV = np.array([px(CSU)-25.9, -52.5, 0]); SWING = math.radians(7.73)      # CYCLE START, the servo's shaft (along Z), and how far the lever leans out at rest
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
def front(y0, y1, outline): return slab((0,y1,0), mY, X, outline, y1-y0)                                     # an outline (x, z) seen from the operator's side
def slotx(x, z, w, L, y0, y1): r = w/2; a, b = x-L/2+r, x+L/2-r; return front(y0, y1, [('l',(a,z-r),(b,z-r)),('a',(b,z-r),(b,z+r),(b,z),True),('l',(b,z+r),(a,z+r)),('a',(a,z+r),(a,z-r),(a,z),True)])
def slotz(x, z0, z1, w, y0, y1): r = w/2; a, b = z0+r, z1-r; return front(y0, y1, [('l',(x+r,a),(x+r,b)),('a',(x+r,b),(x-r,b),(x,b),True),('l',(x-r,b),(x-r,a)),('a',(x-r,a),(x+r,a),(x,a),True)])
def cam(x0, x1, u0, u1, n0, n1, r=0.0): return slab(L0+NV*n0, NV, X, rrect(x0,-u1,x1,-u0,r) if r else poly([(x0,-u1),(x1,-u1),(x1,-u0),(x0,-u0)]), n1-n0)        # a block square to the camera. x from the middle, u up on its board, n the way it looks
def camc(x, u, n0, n1, r): return cyl(L0+np.array([x,0,0])+UV*u+NV*n0, NV, r, n1-n0)
COV = [(-107.5,105.5), (-10,106), (87.5,105.5), (-107.5,8.5), (-10,8), (87.5,8.5)]                                           # screws of the back cover
BARX = (-80.0, 43.0); BARZ = (7.2, 106.8)
ARMS = [(AX+s*17.5, z) for s in (-1,1) for z in (6.5,19.5)]
LIDS = [(AX+s*12, y) for s in (-1,1) for y in (-22,-96)]
CAPS = [(s*15.3, u) for s in (-1,1) for u in (-11.5,14.1)]
SDS = [(6,38), (34,66)]
def e_housing():
    b = front(YF, YB, polyr([(-95,-23),(95,-23),(95,ZT),(XL,ZT),(XL,1.4),(-95,1.4)], {0: 5, 1: 5, 2: 8, 3: 8, 4: 5, 5: 3})); b = cut(b, bx(-100, 130, 0, 60, -40, 1))
    b = cut(b, bxy(XL+3, XR-3, -5, YB+1, 4, ZT-3, 5))
    b = fuse(b, [bx(x-4.6, x+4.6, 14, YB-.4, z-4.6, z+4.6) for x, z in COV]); b = fuse(b, [bx(x-5, x+5, -5.5, 12, *((3,10.3) if z < 50 else (103.7,ZT-2))) for x in BARX for z in BARZ])
    b = fuse(b, bx(AX-19.6, AX+21, -5.5, -1, 3, 23.5))
    b = cut(b, [cyl((x,YB-12,z), Y, 1.25, 20) for x, z in COV], [cyl((x,0,z), Y, 1.25, 20) for x in BARX for z in BARZ])
    b = cut(b, bxy(DX-56.5, DX+56.5, -9, -4, DZ-32.5, DZ+32.5, 3)); b = cut(b, cyl((STOPB[0],-9,STOPB[1]), Y, 8.05, 6))
    b = cut(b, bxy(AX-9.5, AX+9.5, -9, 1, 9.6, 14.6, 1.6)); b = cut(b, [cyl((x,-9,z), Y, 1.25, 9.5) for x, z in ARMS]); b = cut(b, [slotx(x, pz(0), 5.6, 12, -9, 1) for x in (px(6), px(12))])
    b = cut(b, cyl((XL-1,USB_[0],USB_[1]), X, 11.1, 6), cyl((XL-1,SD_[0],SD_[1]), X, 8.1, 6), cyl((XL-1,JACK[0],JACK[1]), X, 5.6, 6), cyl((XL-1,GLAND[0],GLAND[1]), X, 6.3, 6)); b = cut(b, [cyl((XL-1,y,z), X, 1.25, 6) for y, z in SDS])
    return cut(b, cyl((XR-4,20,LAMPZ), X, 4.0, 6), [cyl((XR-4,20+q,LAMPZ-12), X, 1.65, 6) for q in (-8,8)])
LAMPZ = 63.0
def e_cover():
    c = bxy(XL, XR, YB+1, YC, 1.4, ZT, 8); return cut(c, [cyl((x,YB,z), Y, 1.7, 10) for x, z in COV])
def e_gasket(): return cut(bxy(XL+.3, XR-.3, YB+.02, YB+.98, 1.7, ZT-.3, 7.7), bxy(XL+2.9, XR-2.9, YB-1, YB+2, 4.1, ZT-2.9, 5.1))
def e_arm():
    a = bxy(AX-21, AX+20.9, -14, YF, 2, 24, 2.5); a = fuse(a, bx(AX-14, AX+14, -106, -11, 4.6, 19)); a = fuse(a, cam(-18.2, 18.2, -14.4, 17, -9, 12.5, 3))
    a = cut(a, bxy(AX-9.5, AX+9.5, -15, -7, 9.6, 14.6, 1.6)); a = cut(a, bx(AX-10, AX+10, -101, -13.6, 8, 21.6, 2)); a = cut(a, [cyl((x,-15,z), Y, 1.65, 9) for x, z in ARMS])
    a = cut(a, cam(-12.9, 12.9, -10, 12.4, -10, .5, 1)); a = cut(a, cam(-9, 9, -9, 9, 0, 5.5, 1)); a = cut(a, camc(0, 0, 5, 14, 7.0)); a = cut(a, camc(0, 0, 11.3, 14, 9.1))
    a = cut(a, bx(AX-9, AX+9, -112, -100, 13, 17.2)); a = cut(a, [cyl((x,y,10), Z, 1.05, 12) for x, y in LIDS])
    return cut(a, [camc(x, u, -10, -2, 1.05) for x, u in CAPS], [camc(sx*10.5, u, .4, 4.5, .8) for sx in (-1,1) for u in (9.3,-3.2)])
def e_armlid(): p = bx(AX-14, AX+14, -100.8, -14.3, 19.05, 21); return cut(p, [cyl((x,y,18), Z, 1.35, 5) for x, y in LIDS], [turn((x,y,21.01), mZ, [(0,0),(2.6,0),(1.34,1.26),(0,1.26)]) for x, y in LIDS])
def e_camlid(): p = cam(-18.2, 18.2, -14.4, 17, -11.05, -9.05, 3); return cut(p, [camc(x, u, -12, -8, 1.35) for x, u in CAPS], [turn(L0+np.array([x,0,0])+UV*u-NV*11.4, NV, [(0,0),(2.9,0),(1.0,1.9),(0,1.9)]) for x, u in CAPS])
def flat_(f):
    """a part of the camera's head drawn flat, for its own file"""
    global L0, NV, UV; k = (L0, NV, UV); L0, NV, UV = np.zeros(3), np.array([0,0,1.0]), np.array([0,-1.0,0])
    try: return f()
    finally: L0, NV, UV = k
def e_sdcover():
    p = slab((XL-8,0,0), X, Y, rrect(1,33,39,71,4), 8); p = cut(p, cyl((XL-6,20,SD_[1]), X, 14.0, 8)); return cut(p, [cyl((XL-9,y,z), X, 1.7, 10) for y, z in SDS])
def e_bar(x): p = bxy(x-6, x+6, 12, 15, 4.6, 109.4, 2); return cut(p, [cyl((x,11,z), Y, 1.7, 6) for z in BARZ], slotz(x, 18, 50, 2.9, 11, 16), slotz(x, 64, 96, 2.9, 11, 16))
def e_block():
    sx, sz = px(0), pz(19.6); L, R_, B_ = sx-7.4, px(6)+10, sz-9.9; cx, cz = CS[0], CS[2]; vx, vy = PIV[0], PIV[1]; zf = cz+9.2                                 # zf : shaft end of the servo
    b = front(-6, 0, polyr([(L,B_),(R_,B_),(R_,B_+21),(cx-17.4,B_+21),(cx-17.4,zf+29),(L,zf+29)], {0: 3, 1: 3, 2: 3, 3: 4, 4: 3, 5: 3}))
    b = fuse(b, bx(vx-13.4, vx+13.4, vy-11.5, vy+27.6, zf-2.4, zf+29.3, 2.5)); b = fuse(b, bx(L+1, cx-18.4, vy+20, -3, zf-1.4, zf+28))
    b = fuse(b, bx(cx-8, cx+8, -36, -3, B_+1.5, B_+19.5, 2)); b = fuse(b, bx(cx-7.4, cx+7.4, -35.4, -20.6, B_+14, cz-4)); b = fuse(b, cyl((cx,-36,cz), Y, 10.5, 16))
    b = cut(b, bx(vx-10.2, vx+10.2, vy-15, vy+24.8, zf-.1, zf+26.3, 1)); b = cut(b, bx(vx-9.1, vx+9.1, vy-15, vy+9.1, zf-5, zf+3, 5))
    b = cut(b, cyl((vx,vy+17,zf+24), Z, 4.2, 10)); b = cut(b, cyl((cx,-40,cz), Y, 5.1, 24)); b = cut(b, [cyl((vx+s*11.9,vy-12,z), Y, 1.05, 9) for s in (-1,1) for z in (zf+2.2,zf+24.8)])
    return cut(b, slotx(sx, sz, 5.6, 8, -8, 1), slotx(px(6), sz, 5.6, 14, -8, 1))
def e_servolid():
    vx, vy = PIV[0], PIV[1]; zf = CS[2]+9.2; p = bxy(vx-13.4, vx+13.4, vy-13.6, vy-11.6, zf-2.4, zf+29.3, 2.5); p = cut(p, bx(vx-9.1, vx+9.1, vy-20, vy, zf-9, zf-.3)); return cut(p, [cyl((vx+s*11.9,vy-16,z), Y, 1.35, 9) for s in (-1,1) for z in (zf+2.2,zf+24.8)])
def e_plunger():
    p = turn((CS[0],-16,CS[2]), mY, [(0,0),(4.5,0),(5,.5),(5,32),(10,32),(10,36),(5,36),(5,57.5),(4.5,58),(0,58)]); return cut(p, cyl((CS[0],-15,CS[2]), mY, 2.1, 14))
def e_cap(): p = turn((CS[0],-69,CS[2]), mY, [(0,0),(12,0),(13,1),(13,6),(11,8),(0,8)]); p = cut(p, cyl((CS[0],-68,CS[2]), mY, 5.02, 6.2)); return cut(p, cyl((CS[0],-72.5,CS[2]-14), Z, 1.25, 12))
def lv(x0, x1, y0, y1, z0, z1, r=0.0):
    """a block that turns with the lever. x along it from the shaft"""
    a = -SWING; return slab((PIV[0],PIV[1],z0), Z, (math.cos(a),math.sin(a),0), rrect(x0,y0,x1,y1,r) if r else poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]), z1-z0)
def e_lever():
    zf = CS[2]+9.2; z1 = zf-3.1; z0 = z1-5; cz = CS[2]; l = cyl((PIV[0],PIV[1],z0), Z, 9.5, 5); l = fuse(l, lv(1, 13, -4.6, 4.1, z0+.02, z1-.02)); l = fuse(l, lv(11, 18, -4.55, 1.15, z0+.04, z1-.04)); l = fuse(l, lv(16, 36.5, -4.6, 1.2, cz-10, zf+.6, 1.5)); l = fuse(l, cyl((PIV[0]+25.9*math.cos(-SWING),PIV[1]+25.9*math.sin(-SWING),cz-9.4), Z, 4, zf+9.4-cz))
    l = cut(l, lv(18.6, 40, -9, 9, cz-5.4, cz+5.4)); q = [(PIV[0]+6*math.cos(k), PIV[1]+6*math.sin(k)) for k in (.6, 2.17, 3.74, 5.31)]; return cut(l, cyl((PIV[0],PIV[1],z0-1), Z, 1.6, 9), [cyl((x,y,z0-1), Z, 1.1, 9) for x, y in q])
def coil(p, d, R, w, L, turns):
    n = int(turns*14); a = np.array([1.0,0,0]); b = np.cross(d, a); return tube_(np.array([np.array(p)+R*math.cos(TAU*turns*k/n)*a+R*math.sin(TAU*turns*k/n)*b+np.array(d, float)*(w/2+(L-w)*k/n) for k in range(n+1)]), w, 6)
def build_c():
    P.clear(); mX_ = np.array([-1.0,0,0])
    put('ebox', e_housing()); put('ecov', e_cover()); put('egas', e_gasket()); put('earm', e_arm()); put('elid', e_armlid()); put('eclid', e_camlid()); put('esdc', e_sdcover()); put('ebarA', e_bar(BARX[0])); put('ebarB', e_bar(BARX[1]))
    put('fblk', e_block()); put('flid', e_servolid()); put('fplu', e_plunger()); put('fcap', e_cap()); put('flev', e_lever())
    # screws
    for i, (x, z) in enumerate(COV): put('ecs%d' % i, screw('button', (x,YC,z), mY, 3, 14, 5.5, 1.65, 2, 1.0))
    for i, (x, z) in enumerate(ARMS): put('eas%d' % i, screw('button', (x,-14,z), Y, 3, 12, 5.5, 1.65, 2, 1.0))
    for i, (x, y) in enumerate(LIDS): put('els%d' % i, screw('flat', (x,y,20.95), mZ, 2.5, 8, 5.0, 0, 1.5, .9))
    for i, (x, u) in enumerate(CAPS): put('eks%d' % i, screw('flat', L0+np.array([x,0,0])+UV*u-NV*11.0, NV, 2.5, 8, 5.0, 0, 1.5, .9))
    for i, (y, z) in enumerate(SDS): put('eds%d' % i, screw('button', (XL-8,y,z), X, 3, 10, 5.5, 1.65, 2, 1.0))
    for i, (x, z) in enumerate([(x, z) for x in BARX for z in BARZ]): put('ebs%d' % i, screw('button', (x,15,z), mY, 3, 12, 5.5, 1.65, 2, 1.0))
    for i, u in enumerate((6, 12)): put('ehs%d' % i, screw('button', (px(u),YF,pz(0)), Y, 5, 20, 9.5, 2.75, 3, 2.0))
    for i, u in enumerate((0, 6)): put('ehs%d' % (i+2), screw('button', (px(u),-6,pz(19.6)), Y, 5, 18, 9.5, 2.75, 3, 2.0))
    vx, vy = PIV[0], PIV[1]; zf = CS[2]+9.2
    for i, (s, z) in enumerate([(s, z) for s in (-1,1) for z in (zf+2.2,zf+24.8)]): put('fls%d' % i, screw('button', (vx+s*11.9,vy-13.6,z), Y, 2.5, 8, 4.5, 1.3, 1.5, .8))
    # bought : touchscreen, computer, radio board, sensor, button, ports
    put('dglass', bxy(DX-71.7, DX+71.7, -4.9, -3.2, DZ-45.7, DZ+45.7, 4)); put('dlcd', bxy(DX-55.2, DX+55.2, -4.95, -4.88, DZ-31, DZ+31, .5) if False else bxy(DX-55.2, DX+55.2, -5.02, -4.92, DZ-31, DZ+31, .5)); put('dback', bxy(DX-68, DX+68, -3.2, 5, DZ-43, DZ+43, 3))
    hx = [DX-29, DX+29]; hz = [DZ-24.5, DZ+24.5]; put('dpost', join([cyl((x,5,z), Y, 3, 6) for x in hx for z in hz]))
    pb = bxy(DX-32.5, DX+52.5, 11, 12.5, DZ-28, DZ+28, 3); put('rpi', cut(pb, [cyl((x,10,z), Y, 1.4, 4) for x in hx for z in hz])); put('rps', join([screw('button', (x,12.5,z), mY, 2.5, 7, 4.5, 1.3, 1.5, .8) for x in hx for z in hz]))
    put('rusb', join([bx(DX+37, DX+55, 12.5, 28.5, DZ+z-6.6, DZ+z+6.6) for z in (-1.2,16.8)]+[bx(DX+34, DX+55, 12.5, 26, DZ-25.5, DZ-9.5)])); put('rhead', bx(DX-25.5, DX+25.5, 12.5, 21, DZ+22, DZ+27)); put('rsink', cut(bx(DX-11, DX+3, 14.9, 26, DZ-9, DZ+5), [bx(DX-9.6+k*2.8, DX-8.2+k*2.8, 17.5, 27, DZ-10, DZ+6) for k in range(4)])); put('rsoc', bx(DX-11.5, DX+3.5, 12.5, 14.9, DZ-9.5, DZ+5.5))
    put('rcsi', bx(DX+10, DX+13, 12.5, 18, DZ-24, DZ-4)); put('rcon', join([bx(DX-24, DX-15, 12.5, 15.7, DZ-29, DZ-21.6), bx(DX-9, DX-2, 12.5, 15.6, DZ-29, DZ-21.6), bx(DX+1, DX+8, 12.5, 15.6, DZ-29, DZ-21.6)]))
    put('atom', bxy(57, 81, YB-10, YB, 23, 47, 2)); put('abtn', cyl((69,YB-10,35), mY, 4.2, .8)); put('shift', bxy(60, 73.5, 24, 25.6, 90, 107, .5)); put('shiftc', join([bx(61.5, 72, 22.6, 24, 92+k*4, 94+k*4) for k in range(4)]))
    put('sens', cut(bx(XR-11.3, XR-3.1, 7.9, 32.1, 46.9, 79.1, 2), [cyl((XR-20,20+q,LAMPZ-12), X, 2.4, 30) for q in (-8,8)])); put('senss', join([screw('button', (XR-11.3,20+q,LAMPZ-12), X, 4, 11, 7.6, 2.2, 2.5, 1.4) for q in (-8,8)]))
    put('stop', turn((STOPB[0],-10.6,STOPB[1]), Y, [(0,0),(6.4,0),(6.4,.6),(7.0,.6),(9.0,1.1),(9.0,2.55),(7.95,2.55),(7.95,20),(6.5,20),(6.5,31),(0,31)])); put('stopn', cut(turn((STOPB[0],-4.95,STOPB[1]), Y, [(8.0,0),(9.6,0),(9.6,2.5),(8.0,2.5)]), bx(STOPB[0]-30, STOPB[0]-8.9, -6, 0, 50, 100)))
    put('usbp', turn((XL-6.5,*USB_), X, [(8.0,0),(13.5,0),(13.5,6.45),(11.0,6.45),(11.0,20),(8.0,20)])); put('usbi', join([bx(XL-3, XL+34, USB_[0]-2.3, USB_[0]+2.3, USB_[1]-6.1, USB_[1]+6.1)])); put('usbn', turn((XL+3.05,*USB_), X, [(11.05,0),(14.5,0),(14.5,4),(11.05,4)])); put('usbc', turn((XL-13.5,*USB_), X, [(0,0),(13,0),(13.8,.8),(13.8,6.9),(0,6.9)]))
    put('sdx', turn((XL-3.5,*SD_), X, [(0,0),(11.5,0),(11.5,3.45),(8.0,3.45),(8.0,16),(0,16)])); put('sdn', turn((XL+3.05,*SD_), X, [(8.05,0),(11.5,0),(11.5,3),(8.05,3)])); put('jack', turn((XL-3.5,*JACK), X, [(1.2,0),(7,0),(7,3.45),(5.5,3.45),(5.5,16),(1.2,16)])); put('jackn', turn((XL+3.05,*JACK), X, [(5.55,0),(7.6,0),(7.6,2.5),(5.55,2.5)]))
    put('gland', turn((XL-16,*GLAND), X, [(2.2,0),(6,0),(8.2,2.5),(8.2,11),(9.3,11),(9.3,15.9),(6.2,15.9),(6.2,24),(2.2,24)])); put('glandn', turn((XL+3.05,*GLAND), X, [(6.25,0),(8.6,0),(8.6,4),(6.25,4)]))
    put('buck', bxy(-99.5, -79, 25.0, 26.6, 24, 42, .5)); put('buckc', join([bx(-97.5, -85, 18, 25, 28, 39)])); put('sdr', bx(-98, -60, 24, 31, 46, 58, 1))
    # camera
    put('cam', cam(-12.5, 12.5, -9.6, 12.0, -1.0, 0, .8)); put('camb', cam(-4.4, 4.4, -4.4, 4.4, 0.02, 5)); put('caml', camc(0, 0, 5, 9.8, 4.2)); put('camw', camc(0, 0, 11.35, 12.45, 9.0)); put('camk', cam(-10, 10, 7.0, 11.6, -3.8, -1.02))
    # finger : servo, horn, spring, tip
    s = bx(vx-10, vx+10, vy-9.5, vy+24.5, zf, zf+26, 1.2); put('serv', s); put('shorn', turn((vx,vy,zf-.02), mZ, [(0,0),(8,0),(8,3.0),(0,3.0)])); put('shs', join([screw('button', (PIV[0]+6*math.cos(k), PIV[1]+6*math.sin(k), zf-8.1), Z, 2, 6.5, 3.8, 1.2, 1.3, .7) for k in (.6, 2.17, 3.74, 5.31)])); put('fspr', coil((CS[0],-48.0,CS[2]), (0,1,0), 7.0, .8, 12.0, 5)); put('ftip', turn((CS[0],-STICK-1.5,CS[2]), mY, [(0,0),(3.2,0),(3.6,.4),(3.6,2),(2.45,2),(2.45,13),(0,13)])); put('fset', setscrew((CS[0],-72.5,CS[2]-12.9), Z, 3, 7.6, 1.5, 2))
    put('epad', join([bx(-90, 90, 4, 14, 0, 1), bx(-90, 90, 24, 34, 0, 1)]))
    ui_(); haas_(); cables_c()
def ui_():
    """what the touchscreen shows, as plain fields : one for each unit, a line on top, two keys below"""
    f = lambda x, z, w, h, r=1.6, y=-5.10: bxy(DX-55.2+x, DX-55.2+x+w, y, -5.03, DZ+31-z-h, DZ+31-z, r)
    put('ubar', f(3, 3, 104.4, 8)); put('ukeys', join([f(3+35.3*k, 45.5, 33.8, 13.4) for k in range(3)]))
    for k, nm in enumerate(('uv1', 'uv2', 'ugr')): put(nm+'a', f(3+35.3*k, 14, 33.8, 28.5))
    put('uv1b', f(3, 14, 33.8, 28.5)); put('uv1c', f(3, 14, 33.8, 28.5))
def cables_c():
    WIRE.clear(); B = lambda nm, P_, r, w, h: ribbon_(nm, P_, w, h)
    y = np.array([0,0,0]); w0 = L0+UV*11.8-NV*2.6; ribbon_('crib', [tuple(w0), (AX,-101,15.2), (AX,-94,12.2), (AX,-16,12.1), (AX,6,12.1), (AX-8,19,13.5), (46,21,19), (8,24,25), (DX+11.5,28,DZ-20), (DX+11.5,19,DZ-13)], 16.0, .4)
    vx, vy = PIV[0], PIV[1]; zf = CS[2]+9.2; wire_c('fcab', 4.4, [(vx,vy+17,zf+26.3), (vx,vy+17,zf+60), (PANX[0]-5,2,zf+90), (PANX[0]-6,30,zf+140), (PANX[0]-6,40,-40), (PANX[0]-6,40,9), (PANX[0]+30,36,9), (XL-60,18,18), (XL-30,*GLAND), (XL+10,*GLAND)], 14)
    wire_c('pcab', 5.0, [(XL-3.6,*JACK), (XL-26,JACK[0],JACK[1]), (XL-50,70,8), (XL-60,120,6), (XL-60,158,6), (XL-60,158,-70)], 14)
    wire_c('wusb', 4.4, [(DX+55,20.5,DZ+16.8), (DX+72,20.5,DZ+16.8), (DX+74,30.5,DZ+30), (DX+40,31,DZ+37), (-60,31,DZ+38), (-74,24,USB_[1]), (XL+34,*USB_)], 9); wire_c('wsd', 4.0, [(DX+55,20.5,DZ-1.2), (DX+74,22,DZ-1.2), (DX+74,32,DZ-1.2), (0,33,DZ-4), (-60,27.5,52)], 8); wire_c('watm', 3.6, [(69,30,47), (69,30,53), (66,22,60), (55,20.5,60), (DX+55,20.5,60)], 6)
    wire_c('wgrv', 3.0, [(69,30,23), (69,28,15), (84,26,26), (88,20,46.9)], 6); wire_c('wstp', 2.2, [(STOPB[0],20.4,STOPB[1]), (STOPB[0],30,STOPB[1]), (76,31,58), (76,30.5,47)], 5); wire_c('wpwr', 2.6, [(XL+13,*JACK), (-96,28,20), (-90,30,30), (-90,26.6,33)], 5); wire_c('wpi', 2.6, [(-79,27,30), (-57,21,34), (-57,21,DZ+20), (DX-28,25,DZ+27), (DX-24,21,DZ+24.5)], 7); wire_c('wdsp', 2.2, [(DX-20,21,DZ+24.5), (DX-16,24,DZ+36), (DX-6,16,DZ+38), (DX-6,5,DZ+36)], 5); wire_c('wdat', 1.8, [(XL+10,*GLAND), (-99,10,30), (-96,22,62), (-88,32,99.4), (0,32,99.4), (50,31,99.4), (60.5,24.8,98)], 8)
def wire_c(nm, od, pts, r): put(nm, tube_(route([np.array(p, float) for p in pts], r), od, 8))
def ribbon_(nm, pts, w, h):
    """flat cable along a path, its width along X"""
    C = route([np.array(p, float) for p in pts], 5); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:,None]; W_ = np.tile([1.0,0,0], (len(C),1)); W_ -= T*(W_*T).sum(1)[:,None]; W_ /= np.linalg.norm(W_, axis=1)[:,None]; H = np.cross(T, W_); q = [C+W_*sx*w/2+H*sy*h/2 for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))]; V = []; N = []; F = []; m = len(C)
    for k in range(4):
        a, b = q[k], q[(k+1) % 4]; n = np.cross(b-a, T); n /= np.linalg.norm(n, axis=1)[:,None]; o = len(V)//1; V += [x for pr in zip(a, b) for x in pr]; N += [x for x in n for _ in (0,1)]
        for i in range(m-1): F += [(o+2*i,o+2*i+1,o+2*i+3), (o+2*i,o+2*i+3,o+2*i+2)]
    for e, s in ((0,-1),(m-1,1)): o = len(V); V += [q[k][e] for k in range(4)]; N += [T[e]*s]*4; F += [(o,o+1,o+2),(o,o+2,o+3)] if s > 0 else [(o,o+2,o+1),(o,o+3,o+2)]
    put(nm, Mesh_(np.array(V), np.array(N), np.array(F, np.int32), [], ''))
PANX = (px(-.3), px(18.4)); PANZ = (pz(20.0), 0.0)
def key(u, v, w=.74, h=.50): return bxy(px(u-w/2), px(u+w/2), -2.4, -.02, pz(v+h/2), pz(v-h/2), 2)
def haas_():
    """the control, only so there is something to sit on"""
    p = bxy(*PANX, 0, 3, *PANZ, 4); p = cut(p, bxy(px(4.98), px(17.26), -1, 4, pz(10.0), pz(.75), 1)); put('hpan', p); put('hbody', bx(PANX[0]+3, PANX[1]-3, 3.02, 150, PANZ[0]+3, 0, 6)); put('hlcd', bxy(px(4.98)+.3, px(17.26)-.3, 1.4, 2.9, pz(10.0)+.3, pz(.75)-.3, 1))
    used = {(6,0), (12,0), (0,19.6), (6,19.6)}; put('hscw', join([screw('button', (px(u),0,pz(v)), Y, 4.2, 2.6, 7.6, 2.4, 2.5, 1.4) for u, v in [(u, 0) for u in SCREW_U]+[(u, 19.6) for u in SCREW_U]+[(u, v) for u in (0, 18) for v in (6.5, 13)] if (u, v) not in used]))
    bz = lambda u, v: turn((px(u),0,pz(v)), mY, [(11.5,0),(14.9,0),(14.9,2.2),(12.6,4.2),(11.5,4.2)]); bt = lambda u, v, L=STICK: turn((px(u),-.02,pz(v)), mY, [(0,0),(11.0,0),(11.0,L-1),(10,L),(0,L)])
    put('hbez', join([bz(u, v) for u, v in ((1.2,5.3),(3.4,5.3),(1.2,BTV),(3.4,BTV))])); put('hgrn', bt(1.2, 5.3, 9)); put('hred', join([bt(3.4, 5.3, 9), bt(3.4, BTV)])); put('hcs', bt(1.2, BTV))
    put('hesy', turn((px(2.4),0,pz(9.15)), mY, [(0,0),(30,0),(30,2),(0,2)])); put('hesr', turn((px(2.4),-2.02,pz(9.15)), mY, [(0,0),(12,0),(12,14),(20,18),(20,28),(16,33),(0,34)])); put('hjog', turn((px(2.35),0,pz(13.8)), mY, [(0,0),(40.5,0),(40.5,5),(36,14),(33,18),(0,18)])); put('hjogk', join([cyl((px(2.75),-18.02,pz(13.2)), mY, 6, 12)]))
    blue, navy, grey, org = [], [], [], []; K_ = lambda L, us, vs, **k: L.extend(key(u, v, **k) for u in us for v in vs)
    org.append(key(5.97, 11.4, 1.55)); K_(blue, (7.33, 8.21), (11.4,)); K_(navy, (5.55, 6.45, 7.33, 8.21), (12.3, 12.9)); K_(blue, (5.5, 8.25), (13.75, 14.45, 15.1), w=.55); K_(grey, (6.17, 6.87, 7.56), (13.75, 14.45, 15.1), w=.55); K_(navy, (5.5, 6.4, 7.3, 8.2), (16.3, 17.0, 17.7, 18.4))
    K_(navy, (9.3, 10.2, 11.1, 12.0), (11.7, 12.4)); K_(blue, (9.8, 11.5), (13.3, 14.7), w=.55); grey.append(key(10.65, 13.3, .55)); grey.append(key(10.65, 14.7, .55)); K_(grey, (9.8, 11.5), (14.0,), w=.55); K_(navy, (12.87,), (11.4, 12.1, 12.8, 13.4, 14.1, 14.8), w=.6); K_(navy, (13.9, 14.8, 15.75, 16.65), (11.4, 12.1, 12.8, 13.4, 14.1, 14.8)); K_(grey, (9.3, 10.2, 11.1, 12.0, 12.87, 13.75), (15.65, 16.35, 17.05, 17.75, 18.4)); K_(grey, (14.85, 15.75, 16.65), (15.65, 16.35, 17.05, 17.75, 18.4))
    put('hkb', join(blue)); put('hkn', join(navy)); put('hkg', join(grey)); put('hko', join(org))
    x, y, r = LAMP; put('hlb', turn((x,y,.02), Z, [(0,0),(r-3,0),(r-3,26),(r,27),(r,49),(0,49)])); dome = lambda q: turn((x,y,49.05), Z, [(0,0),(r-q,0),(r-q,24),(r-3-q,27),(0,27)]); put('hloff', dome(0)); put('hlgrn', dome(0)); put('hlred', dome(0))
    # what the screen shows in the media window : an order, and READY
    import qr_small as Q; x0, x1, z0, z1 = px(9.55), px(16.9), pz(6.0), pz(1.1); w = z1-z0
    put('qwin', bxy(x0, x1, 1.0, 1.3, z0, z1, 1))
    for nm, M in (('qord', Q.ORDER), ('qrdy', Q.READY)):
        n = len(M); s = w/(n+8); L = []
        for r_ in range(n):
            k = 0
            while k < n:
                if M[r_][k] == '1':
                    e = k
                    while e < n and M[r_][e] == '1': e += 1
                    L.append(bx(x0+(4+k)*s, x0+(4+e)*s, .75, .98, z1-(5+r_)*s, z1-(4+r_)*s)); k = e
                else: k += 1
        put(nm, join(L))
# the parts to make : name of the file, what it is made of
MADE_C = {'ebox': ('E1_box_housing_6061', '6061'), 'ecov': ('E2_box_back_cover_plastic', 'acetal'), 'earm': ('E3_camera_arm', 'print_or_6061'), 'elid': ('E4_arm_lid', 'print_or_6061'), 'eclid': ('E5_camera_cover', 'print_or_6061'), 'esdc': ('E6_sd_card_cover', 'print_or_6061'), 'ebarA': ('E7_display_bar_make_2', 'print_or_6061'), 'fblk': ('E8_finger_block', 'print_or_6061'), 'flid': ('E9_servo_cover', 'print_or_6061'), 'fplu': ('E10_plunger_acetal', 'acetal'), 'fcap': ('E11_button_cap', 'print'), 'flev': ('E12_lever', 'print_or_6061')}
