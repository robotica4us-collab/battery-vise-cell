"""Clamp sensor in the moving jaw, and the step jaws that replace loose parallels.  Runs after wires_b.py in the same namespace.  Units mm, vise coordinates.
A pin stands 1.2 mm out of the jaw face. The part pushes it flush against a light spring (about 10 lb) and a sealed switch behind it closes. Drawn with the part clamped, so the pin is flush."""
GF = -VISE_L+FIX_L+JAW_T; GM = GF+6.0*IN                             # fixed and moving jaw faces
PZ, SWX = 69.5, -18.0; PROUD = 1.2                              # pin height, switch place, how far the pin stands out when free
JB = [(sx*1.9375*25.4, BED+.94*25.4) for sx in (1,-1)]          # jaw bolts, 1/2-13
GLD = (-66.0, 40.0)                                             # cable gland in the top of the housing
def yd(d): return GM+d                                          # depth into the moving jaw
def obr(x0, x1, z0, z1, d0, d1, r): return bxy(x0, x1, yd(d0), yd(d1), z0, z1, r)
def step_jaw_b(moving):
    g, s = (GM, -1) if moving else (GF, 1); back = g-s*JAW_T; j = fuse(bx(-WAY, WAY, *sorted((back, g)), BED, BED+JAW_H), bx(-36, 36, *sorted((g-s*1, g+s*5)), BED+.5, 61.6))
    D = (0,-s,0); j = cut(j, [cyl((x, g+s*10, z), D, 6.9, 40) for x, z in JB], [cyl((x, g+s*10, z), D, 10.2, 22.7) for x, z in JB])
    if moving:
        j = cut(j, bx(-WAY-2, -21.3, yd(11.45), yd(20.3), 71.5, 76.3)); j = cut(j, obr(-27, 9, PZ-7.2, PZ+7.2, 5.2, 19, 7.1)); j = cut(j, cyl((0,yd(-3),PZ), Y, 4.03, 12))
        j = cut(j, obr(-31, 12, 55.3, 78.3, 16.2, 19.4, 4.0)); j = cut(j, [cyl((x,yd(9.5),59.6), Y, 1.25, 8) for x in (-24, 6)])
    return j
def sensor_b():
    for k in ('vpar0', 'vpar1'): P.pop(k, None)
    P['vjawF'] = step_jaw_b(0); P['vjawM'] = step_jaw_b(1); P['vmov'] = cut(P['vmov'], [cyl((x,yd(18.42)-1,z), Y, 5.5, 24) for x, z in JB]); P['vfix'] = cut(P['vfix'], [cyl((x,GF-18.42+1,z), mY, 5.5, 24) for x, z in JB])
    for i, (x, z) in enumerate(JB): put('vjb%d' % i, screw('cap', (x, yd(12.6), z), Y, 12.7, 25.4, 19, 12.5, 9.5, 5)); put('vjb%d' % (i+2), screw('cap', (x, GF-12.6, z), mY, 12.7, 25.4, 19, 12.5, 9.5, 5))
    p = turn((0,yd(0),PZ), Y, [(0,0),(3.6,0),(3.98,.4),(3.98,2.4),(3.1,2.4),(3.1,3.7),(3.98,3.7),(3.98,6.6),(0,6.6)]); put('spin', fuse(p, obr(-25.4, 7.4, PZ-6.4, PZ+6.4, 6.4, 8.4, 6.3)))
    put('soring', turn((0,yd(2.55),PZ), Y, [(3.12,.2),(3.32,0),(3.8,0),(4.0,.2),(4.0,.8),(3.8,1),(3.32,1),(3.12,.8)]))
    m = 60; put('sspr', tube_(np.array([(4.0*math.cos(TAU*4.5*k/m), yd(8.4+.65+(16.2-8.4-1.3)*k/m), PZ+4.0*math.sin(TAU*4.5*k/m)) for k in range(m+1)]), 1.3, 6))
    put('ssw', obr(SWX-6.65, SWX+6.65, PZ-2.65, PZ+2.65, 9.2, 16.1, .6)); put('sswp', cyl((SWX-1.5,yd(8.42),PZ), Y, 1.1, .75)); c = obr(-30.8, 11.8, 55.5, 78.1, 16.2, 18.4, 3.8); ps = [(-24,59.6), (6,59.6)]
    put('scov', cut(c, [turn((x,yd(18.42),z), mY, [(0,0),(2.9,0),(1.6,1.3),(1.6,4),(0,4)]) for x, z in ps]))
    for i, (x, z) in enumerate(ps): put('scs%d' % i, screw('flat', (x,yd(18.38),z), mY, 3, 6, 5.5, 0, 2, 1.1))
    gx, gy = GLD; P['body'] = cut(P['body'], turn((gx,gy,34), Z, [(0,0),(5.25,0),(5.25,9.2),(6.2,10.1),(0,10.1)]))
    g = turn((gx,gy,36.6), Z, [(2.3,0),(5.2,0),(5.2,7.45),(8.4,7.45),(8.4,12.4),(7.9,12.9),(7.9,21.4),(6.2,24.4),(2.3,24.4)]); put('sgl', cut(g, [cut(cyl((gx,gy,43.4), Z, 12, 7.1), hexbar((gx,gy,43), Z, X, 15, 9))]))
    cab = route([(-27,yd(13.8),73.8), (-81.5,yd(13.8),73.8), (-81.5,-150,73.8), (-81.5,-40,64), (-81.5,0,70), (gx,34,84), (gx,gy,78), (gx,gy,37.5)], 9); put('scab', tube_(cab, 4.4, 8)); WIRE['scab'] = ('2 x 24', 'grey cable', 'Clamp sensor switch', 'Through the gland into the housing', float(np.linalg.norm(np.diff(cab, axis=0), axis=1).sum()))
    wire('wsa', 28, 'brown', [(gx-1.0,gy,37.2), (gx-1.0,gy,31.5), (gx-1.0,32.5,24), (-56.6,32.5,12), (-56.6,14,-3), (-56.6,12.5,-8), (-57.8,12.5,-8)], 'Clamp sensor', 'Controller pin G33, with 3.3k to 3V3', 1.6); wire('wsb', 28, 'blue', [(gx+1.0,gy,37.2), (gx+1.0,gy,31.5), (gx+1.0,35.5,24), (-54.8,35.5,12), (-54.8,14,-1), (-54.8,10.5,-14), (-57.8,10.5,-14)], 'Clamp sensor', 'Controller ground', 1.6)
