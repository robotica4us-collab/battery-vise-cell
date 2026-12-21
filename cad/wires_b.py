"""Every wire inside the robot joint version, as a round tube along a path with real bend radii.  Runs after drive_b.py in the same namespace.  Units mm."""
OD = {14: 3.6, 16: 3.0, 18: 2.3, 24: 1.6, 26: 1.3, 28: 1.1}                          # over the insulation, silicone wire
WIRE = {}                                                                    # name -> (gauge, color, from, to, length of the path)
def route(pts, r):
    """corners rounded to r. a point given as (x, y, z, 0) stays a plain point of a curve"""
    P_ = [np.array(q[:3], float) for q in pts]; R_ = [q[3] if len(q) > 3 else r for q in pts]; out = [P_[0]]
    for i in range(1, len(P_)-1):
        a, b, c = P_[i-1], P_[i], P_[i+1]; u, v = b-a, c-b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u/lu, v/lv; cs = float(np.clip(u@v, -1, 1)); th = math.acos(cs)
        if R_[i] == 0 or th < .12: out.append(b); continue
        t = min(R_[i]*math.tan(th/2), .48*lu, .48*lv); rr = t/math.tan(th/2); n = v-u*cs; n /= np.linalg.norm(n); c0 = b-u*t+n*rr; m = max(2, math.ceil(th/math.radians(18)))
        for k in range(m+1): q = th*k/m; out.append(c0-n*rr*math.cos(q)+u*rr*math.sin(q))
    out.append(P_[-1]); D = [out[0]]
    for q in out[1:]:
        if np.linalg.norm(q-D[-1]) > 1e-3: D.append(q)
    return np.array(D)
def tube_(C, od, n=8):
    T_ = np.gradient(C, axis=0); T_[0] = C[1]-C[0]; T_[-1] = C[-1]-C[-2]; T_ /= np.linalg.norm(T_, axis=1)[:, None]; e = np.array([1.0,0,0]) if abs(T_[0][0]) < .8 else np.array([0,0,1.0]); x = e-T_[0]*(e@T_[0]); x /= np.linalg.norm(x); V = []; N = []
    for i in range(len(C)):
        if i: ax = np.cross(T_[i-1], T_[i]); s_ = np.linalg.norm(ax); x = x if s_ < 1e-9 else x*(T_[i-1]@T_[i])+np.cross(ax/s_, x)*s_+ax/s_*((ax/s_)@x)*(1-T_[i-1]@T_[i]); x = x-T_[i]*(x@T_[i]); x /= np.linalg.norm(x)
        y = np.cross(T_[i], x)
        for k in range(n): a = TAU*k/n; d = x*math.cos(a)+y*math.sin(a); V.append(C[i]+d*od/2); N.append(d)
    T = []; m = len(C)
    for i in range(m-1):
        for k in range(n): a, b = i*n+k, i*n+(k+1) % n; T += [(a, b, b+n), (a, b+n, a+n)]
    for i, s_ in ((0, -1), (m-1, 1)):
        k0 = len(V); V += [V[i*n+k] for k in range(n)]; N += [T_[i]*s_]*n
        for k in range(1, n-1): T.append((k0, k0+k+1, k0+k) if s_ < 0 else (k0, k0+k, k0+k+1))
    return Mesh_(np.array(V), np.array(N), np.array(T), [], '')
def wire(nm, awg, color, pts, a, b, r=None, n=8):
    C = route(pts, r if r else OD[awg]*1.35); P[nm] = tube_(C, OD[awg], n); WIRE[nm] = (awg, color, a, b, float(np.linalg.norm(np.diff(C, axis=0), axis=1).sum()))
def over(y, R, z0, z1):
    """around the back of the joint, over the top, from height z0 on the battery side to z1 on the control side"""
    a0, a1 = math.asin(z0/R), math.pi-math.asin(z1/R); m = math.ceil((a1-a0)/math.radians(9)); return [(R*math.cos(a0+(a1-a0)*k/m), y, R*math.sin(a0+(a1-a0)*k/m), 0) for k in range(m+1)]
def wires_b():
    xc = -42.4; zt = -27.5+5.5
    # ---- the swap pack : 14 AWG from its protection board to the XT60 plug in the bay
    x0, z0 = SOCK
    wire('wp1', 14, 'red', [(x0,YL+25.7,z0+3.6), (x0,76.6,z0+3.6), (131.4,76.6,z0+3.6), (131.4,62.0,z0+3.6)], 'Pack board P+', 'XT60 plug +', 5.0)
    wire('wp2', 14, 'black', [(x0,YL+25.7,z0-3.6), (x0,76.6,z0-3.6), (131.4,76.6,z0-3.6), (131.4,62.0,z0-3.6)], 'Pack board P-', 'XT60 plug -', 5.0)
    # ---- the 9 V backup : snap leads down beside the plug, into the wire hole
    wire('w9a', 26, 'red', [(114.0,78.5,-4.2), (114.0,78.5,-1.5), (110.6,78.5,2.0), (110.6,78.5,z0), (110.6,25.5,z0), (100.0,25.5,z0)], '9 V snap +', 'Backup wire, in the wire hole', 1.6)
    wire('w9b', 26, 'black', [(116.5,78.5,-4.2), (116.5,78.5,-.5), (112.0,78.5,3.5), (112.0,78.5,z0), (112.0,27.2,z0), (117.0,27.2,z0), (117.0,34.5,z0-1.0)], '9 V snap -', 'Plug socket -', 1.6)
    # ---- 16 AWG : plug socket -> wire hole -> fuse -> switch -> joint
    wire('wb1', 16, 'red', [(x0,YL-9.5,z0+3.6), (x0,30.0,z0+2.5), (79.0,30.0,z0+2.5), (79.0,30.0,7.4), (79.0,70.35,7.4), (50.6,70.35,7.4), (49.0,73.6,7.4), (49.0,78.5,7.4)], 'Plug socket +', 'Switch VIN, with the 15 A fuse in the middle')
    wire('wb2', 16, 'black', [(x0,YL-9.5,z0-3.6), (x0,30.0,z0-2.5), (83.5,30.0,z0-2.5), (83.5,30.0,-7.4), (83.5,70.35,-7.4), (50.6,70.35,-7.4), (49.0,73.6,-7.4), (49.0,78.5,-7.4)], 'Plug socket -', 'Switch GND')
    wire('wb3', 16, 'red', [(49.0,92.5,7.4), (49.0,104.3,7.4), (49.0,104.3,2.5), (41.5,104.3,2.5)], 'Switch VOUT', 'Joint plug +', 3.2)
    wire('wb4', 16, 'black', [(49.0,92.5,-7.4), (49.0,104.3,-7.4), (49.0,104.3,-2.5), (41.5,104.3,-2.5)], 'Switch GND', 'Joint plug -', 3.2)
    put('fuse', cyl((79.0,44.0,7.4), Y, 1.85, 12.5))
    # ---- the five thin ones that cross over behind the joint
    def cross(y, R, z1, start): return start+over(y, R, start[-1][2], z1)+[(xc, y, z1), (xc, 60.1, z1)]
    wire('wc1', 18, 'red', cross(100.9, 36.0, 3.7, [(49.2,84.0,3.4), (43.0,84.0,3.4), (43.0,84.0,11.3), (43.0,100.9,11.3)])+[(-50.6,60.1,3.7), (-50.6,31.5,3.7), (-62,31.5,0), (-62,38.2,0)], 'Switch VIN', 'Port +')
    wire('wc2', 18, 'black', cross(103.5, 36.0, 1.1, [(49.2,79.0,-3.4), (45.6,79.0,-3.4), (45.6,79.0,11.3), (45.6,103.5,11.3)])+[(-50.6,60.1,1.1), (-50.6,28.0,1.1), (-77,28.0,0), (-77,38.2,0)], 'Switch GND', 'Port -')
    wire('wc3', 26, 'white', cross(103.6, 33.2, -.9, [(41.5,105.9,6.3), (44.3,105.9,6.3), (44.3,103.6,8.85), (40.0,103.6,8.85)])+[(-46.0,60.1,-.9), (-46.0,19.2,-.9), (-46.0,19.2,29.0), (-67.5,19.2,29.0), (-67.5,19.2,22)], 'Joint plug, CAN H', 'CAN base, H', 1.9)
    wire('wc4', 26, 'green', cross(101.8, 33.2, -2.4, [(41.5,102.7,6.3), (43.2,102.7,6.3), (43.2,101.8,8.85), (40.0,101.8,8.85)])+[(-47.6,60.1,-2.4), (-47.6,17.6,-2.4), (-47.6,17.6,30.5), (-72.5,17.6,30.5), (-72.5,19.2,22)], 'Joint plug, CAN L', 'CAN base, L', 1.9)
    wire('wc5', 26, 'yellow', cross(105.9, 36.0, -3.9, [(52.6,91.6,8.0), (47.7,91.6,8.0), (47.7,91.6,11.7), (47.7,105.9,11.3)])+[(-49.2,60.1,-3.9), (-49.2,30,-3.9), (-49.2,30,-32.9), (-69,30,-32.9), (-69,20,-32.9), (-69,20,-31)], 'Switch CTRL, through 1k', 'Grove plug, yellow', 1.9)
    put('r1k', cyl((-49.2,30,-24), Z, 1.2, 7))
    # ---- the 9 V backup's plus, over behind the joint like the others, to the converter through a 1N4001
    wire('wf1', 26, 'red', [(100.0,25.5,z0), (85.5,25.5,z0), (85.5,25.5,22.0), (85.5,66.0,22.0), (49.8,66.0,22.0), (49.8,70.0,11.5), (49.8,107.6,11.5)]+over(107.6, 36.0, 11.5, -5.6)+[(xc,107.6,-5.6), (xc,60.1,-5.6), (-53.5,60.1,-5.6), (-53.5,47.6,-5.6), (-53.5,47.6,25.0), (-84.4,47.6,25.0), (-84.4,45.6,23.6), (-86.0,45.6,23.6)], 'Backup wire, in the wire hole', 'Converter IN, through the 1N4001', 1.9)
    put('d2', cyl((-80.0,47.6,25.0), X, 1.35, 5.2)); put('d1', cyl((-83.8,37.5,22.0), Y, 1.35, 5.2))
    # ---- on the control side
    for s, q in ((1,'a'),(-1,'b')): put('sleeve'+q, bx(PXB+s*7.5-3.8, PXB+s*7.5+3.8, 38, 47.8, PZB-1.6, PZB+1.6, .6))
    wire('wd1', 24, 'red', [(-64.2,38.2,0), (-64.2,35.2,0), (-64.2,35.2,22), (-83.8,35.2,22), (-83.8,44.2,22), (-86,44.2,22)], 'Port +', 'Converter IN, through the 1N5819', 1.9)
    wire('wd2', 24, 'black', [(-79.2,38.2,0), (-79.2,34.0,0), (-79.2,32.2,10), (-84.0,32.2,10), (-84.0,44.2,10), (-86,44.2,10)], 'Port -', 'Converter GND', 1.9)
    wire('wd3', 26, 'red', [(-86,30,18), (-84.6,30,18), (-84.6,26.4,18), (-84.6,26.4,-34.4), (-73,26.4,-34.4), (-73,20,-34.4), (-73,20,-31)], 'Converter 5 V', 'Grove plug, red', 1.6)
    wire('wd4', 26, 'black', [(-86,30,14), (-84.6,30,14), (-84.6,28.1,14), (-84.6,28.1,-32.8), (-75,28.1,-32.8), (-75,20,-32.8), (-75,20,-31)], 'Converter GND', 'Grove plug, black', 1.6)
    put('gplug', bx(-76.2, -65.8, 17.5, 22.5, -31, -24, .5))
    put('sens', bx(-87.6, -86.0, 30, 44, -26, -12, .6)); put('sensr', bx(-86.0, -84.2, 33, 35.4, -24, -17, .4)); put('sensc', bx(-86.0, -84.2, 38, 40.4, -24, -17, .4))
    wire('wd5', 26, 'white', [(-67,20,-31), (-67,20,-35.2), (-67,42,-35.2), (-83.6,42,-35.2), (-83.6,42,-24), (-86,42,-24)], 'Sense board', 'Grove plug, white', 1.6)
    wire('wd6', 28, 'red', [(-86.0,45.4,19.5), (-84.4,46.4,19.5), (-84.4,46.4,-13.6), (-84.4,36.6,-13.6), (-86,36.6,-13.6)], 'Converter IN', 'Sense board, through 100k', 1.4)
    wire('wd7', 28, 'black', [(-74.8,38.2,0), (-74.8,33.4,0), (-74.8,31.4,-14), (-84,31.4,-14), (-86,31.4,-14)], 'Port -', 'Sense board, ground', 1.6)
    wire('we1', 28, 'blue', [(-67.4,57.75,27.5), (-67.4,54.4,27.5), (-84.2,54.4,27.5), (-84.2,50.0,27.5), (-84.2,50.0,-15.4), (-84.2,43,-15.4), (-86,43,-15.4)], 'Push button', 'Sense board', 1.6)
    wire('we2', 28, 'blue', [(-71.6,57.75,27.5), (-71.6,55.9,27.5), (-85.4,55.9,27.5), (-85.4,51.6,27.5), (-85.4,51.6,-20.4), (-85.4,43,-20.4), (-86,43,-20.4)], 'Push button', 'Sense board, ground', 1.6)
    put('rterm', cyl((-73.3,19.2,23.8), X, 1.15, 6.6))
