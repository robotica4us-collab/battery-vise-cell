"""Small solid builder (lathe / extrude / pockets / tubes) that emits the same B-rep records as the STEP reader."""
import math, numpy as np
from brep import *
Z = np.array([0,0,1.0])
def circle_pts(fr, r, z, n, a0=0.0, c=(0,0)):
    a = a0+TAU*np.arange(n+1)/n; L = np.stack([c[0]+r*np.cos(a), c[1]+r*np.sin(a), np.full(n+1, z)], -1); P = fr.glob(L); P[-1] = P[0]; return P
class B:
    """solid under construction"""
    def __init__(s, fr=None): s.f = fr or Frame((0,0,0)); s.faces = []; s.edges = []
    def E(s, p, kind='line', R=0, c=None, ax=None):
        e = Edge(p, kind, R, c, ax); s.edges.append(e); return e
    def F(s, surf, sense, loops):
        F_ = Face(surf, sense, loops); s.faces.append(F_)
        for L in loops:
            for e, _ in L: e.faces.append(F_)
        return F_
    def solid(s): return Solid(s.faces, s.edges)
    def fr(s, z=0.0, c=(0,0)): return Frame(s.f.glob(np.array([[c[0], c[1], z]]))[0], s.f.z, s.f.x)
    # ---- lathe : profile = [(r,z), ...] CCW in (r,z) ; a vertex may be ('a', r, z, rc, zc, ccw) = arc from previous vertex to (r,z)
    def lathe(s, prof, c=(0,0), n=None):
        P = []; seg = []
        for q in prof: P.append((q[1], q[2]) if q[0] == 'a' else (q[0], q[1]))
        N = len(P); Rm = max(p[0] for p in P); n = n or nstep(Rm, TAU); circ = []
        for r, z in P: circ.append(s.E(circle_pts(s.f, r, z, n, 0, c), 'circle', r, s.f.glob(np.array([[c[0], c[1], z]]))[0], s.f.z) if r > 1e-9 else None)
        out = []
        for i in range(N):
            j = (i+1) % N; (r0, z0), (r1, z1) = P[i], P[j]; q = prof[j]
            if r0 < 1e-9 and r1 < 1e-9: continue
            if q[0] == 'a':
                rc, zc, ccw = q[3], q[4], q[5]; rho = math.hypot(r0-rc, z0-zc)
                if abs(rc) < 1e-9:
                    L = [[(e, True)] for e in (circ[i], circ[j]) if e is not None]; out.append(s.F(Surf('sph', s.fr(zc, c), rho), ccw, L)); continue
                a0 = math.atan2(z0-zc, r0-rc); a1 = math.atan2(z1-zc, r1-rc); sp = ((a1-a0) % TAU) if ccw else -((a0-a1) % TAU); m = nstep(rho, sp)
                a = a0+sp*np.arange(m+1)/m; L = np.stack([c[0]+rc+rho*np.cos(a), np.full(m+1, c[1]), zc+rho*np.sin(a)], -1); L[0] = (c[0]+r0, c[1], z0); L[-1] = (c[0]+r1, c[1], z1)
                se = s.E(s.f.glob(L), 'circle', rho); sf = Surf('tor', s.fr(zc, c), rc, rho); sense = ccw
            else:
                if abs(z1-z0) < 1e-9:
                    L = [[(e, True)] for e in (circ[i], circ[j]) if e is not None]; out.append(s.F(Surf('plane', s.fr(z0, c)), r1 < r0, L)); continue
                se = s.E(s.f.glob(np.array([[c[0]+r0, c[1], z0], [c[0]+r1, c[1], z1]])))
                if abs(r1-r0) < 1e-9: sf = Surf('cyl', s.fr(z0, c), r0)
                else: sf = Surf('cone', s.fr(z0, c), r0, 0, math.atan((r1-r0)/(z1-z0)))
                sense = z1 > z0
            se.seam = True; L = []
            if circ[i] is not None: L.append((circ[i], True))
            L.append((se, True))
            if circ[j] is not None: L.append((circ[j], False))
            L.append((se, False)); out.append(s.F(sf, sense, [L]))
        return out
    # ---- prism : loops of segments, outer CCW, holes CW ; returns (bottom, top, sides)
    def walls(s, segs, z0, z1):
        """side faces of one closed loop ; returns (faces, bottom-loop, top-loop). material on the left of the travel direction"""
        fs = []; lb = []; lt = []
        if len(segs) == 1 and segs[0][0] == 'c':
            _, cx, cy, r, ccw = segs[0]; n = nstep(r, TAU); b = circle_pts(s.f, r, z0, n, 0, (cx, cy)); t = circle_pts(s.f, r, z1, n, 0, (cx, cy))
            eb = s.E(b, 'circle', r, s.f.glob(np.array([[cx, cy, z0]]))[0], s.f.z); et = s.E(t, 'circle', r, s.f.glob(np.array([[cx, cy, z1]]))[0], s.f.z); sm = s.E([b[0], t[0]]); sm.seam = True
            fs.append(s.F(Surf('cyl', s.fr(z0, (cx, cy)), r), ccw, [[(eb, True), (sm, True), (et, False), (sm, False)]])); return fs, [(eb, True)], [(et, True)]
        pts = []; info = []
        for g in segs:
            if g[0] == 'l': pts.append([np.array(g[1], float), np.array(g[2], float)])
            else:
                _, p0, p1, ce, ccw = g; p0 = np.array(p0, float); p1 = np.array(p1, float); ce = np.array(ce, float); R = np.linalg.norm(p0-ce)
                a0 = math.atan2(*(p0-ce)[::-1]); a1 = math.atan2(*(p1-ce)[::-1]); sp = ((a1-a0) % TAU) if ccw else -((a0-a1) % TAU); m = nstep(R, sp); a = a0+sp*np.arange(m+1)/m
                q = np.c_[ce[0]+R*np.cos(a), ce[1]+R*np.sin(a)]; q[0] = p0; q[-1] = p1; pts.append(list(q))
        N = len(segs); up = lambda q, z: s.f.glob(np.c_[np.array(q), np.full(len(q), z)])
        vert = [s.E(np.vstack([up([pts[i][0]], z0), up([pts[i][0]], z1)])) for i in range(N)]
        for i, g in enumerate(segs):
            k = 'line' if g[0] == 'l' else 'circle'; R = 0 if g[0] == 'l' else float(np.linalg.norm(np.array(g[1])-np.array(g[3])))
            c0 = c1 = None
            if g[0] == 'a': c0 = s.f.glob(np.array([[g[3][0], g[3][1], z0]]))[0]; c1 = s.f.glob(np.array([[g[3][0], g[3][1], z1]]))[0]
            eb = s.E(up(pts[i], z0), k, R, c0, s.f.z); et = s.E(up(pts[i], z1), k, R, c1, s.f.z); lb.append((eb, True)); lt.append((et, True))
            L = [(eb, True), (vert[(i+1) % N], True), (et, False), (vert[i], False)]
            if g[0] == 'l':
                d = pts[i][1]-pts[i][0]; d = d/np.linalg.norm(d); nrm = d[1]*s.f.x - d[0]*s.f.y; fs.append(s.F(Surf('plane', Frame(eb.p[0], nrm, s.f.z)), True, [L]))
            else: fs.append(s.F(Surf('cyl', s.fr(z0, tuple(g[3])), R), g[4], [L]))
        return fs, lb, lt
    def prism(s, loops, z0, z1):
        sides = []; LB = []; LT = []
        for g in loops: f, b, t = s.walls(g, z0, z1); sides += f; LB.append(b); LT.append(t)
        bot = s.F(Surf('plane', s.fr(z0)), False, LB); top = s.F(Surf('plane', s.fr(z1)), True, LT); return bot, top, sides
    def pocket(s, face, segs, z_open, depth, tip=0.0):
        """blind pocket from planar face at z_open going to z_open-depth (depth<0 goes up). segs CW (material outside). tip : cone depth"""
        z1 = z_open-depth; lo, hi = (z1, z_open) if depth > 0 else (z_open, z1)
        fs, lb, lt = s.walls(segs, lo, hi); op, cl = (lt, lb) if depth > 0 else (lb, lt)
        face.loops.append(op)
        for e, _ in op: e.faces.append(face)
        if tip and segs[0][0] == 'c':
            _, cx, cy, r, _ = segs[0]; e0 = cl[0][0]; zt = z1-tip if depth > 0 else z1+tip; ap = s.f.glob(np.array([[cx, cy, zt]]))[0]; se = s.E([e0.p[0], ap]); se.seam = True
            al = math.atan((0-r)/(zt-z1)); s.F(Surf('cone', s.fr(z1, (cx, cy)), r, 0, al), False, [[(e0, True), (se, True), (se, False)]])
        else: s.F(Surf('plane', s.fr(z1)), depth > 0, [cl])
def circ(cx, cy, r, ccw=True): return [('c', cx, cy, r, ccw)]
def poly(pts, ccw=True):
    P = [tuple(p) for p in pts]; A = sum(P[i][0]*P[(i+1) % len(P)][1]-P[(i+1) % len(P)][0]*P[i][1] for i in range(len(P)))
    if (A > 0) != ccw: P = P[::-1]
    return [('l', P[i], P[(i+1) % len(P)]) for i in range(len(P))]
def hexa(cx, cy, af, ccw=False, rot=0.0):
    r = af/math.sqrt(3); return poly([(cx+r*math.cos(rot+k*math.pi/3), cy+r*math.sin(rot+k*math.pi/3)) for k in range(6)], ccw)
def rrect(x0, y0, x1, y1, r):
    return [('l',(x0+r,y0),(x1-r,y0)),('a',(x1-r,y0),(x1,y0+r),(x1-r,y0+r),True),('l',(x1,y0+r),(x1,y1-r)),('a',(x1,y1-r),(x1-r,y1),(x1-r,y1-r),True),
            ('l',(x1-r,y1),(x0+r,y1)),('a',(x0+r,y1),(x0,y1-r),(x0+r,y1-r),True),('l',(x0,y1-r),(x0,y0+r)),('a',(x0,y0+r),(x0+r,y0),(x0+r,y0+r),True)]

# ------------- hardware. local frame : z = 0 under the head, shank towards -z
def shcs(fr, d, L, dk, k, s_, t):                 # ISO 4762
    b = B(fr); c = 0.06*dk; e = 0.12*d
    fs = b.lathe([(0,-L), (d/2-e,-L), (d/2,-L+e), (d/2,0), (dk/2,0), (dk/2,k-c), ('a',dk/2-c,k,dk/2-c,k-c,True), (0,k)])
    top = [f for f in fs if f.surf.k == 'plane'][-1]; b.pocket(top, hexa(0,0,s_), k, t); return b.solid()
def button(fr, d, L, dk, k, s_, t):               # ISO 7380
    b = B(fr); e = 0.12*d; rt = 0.62*dk/2; h0 = 0.12*k; R = ((dk/2)**2-rt**2+(k-h0)**2)/(2*(k-h0)) if False else None
    # dome : circle through (dk/2,h0) and (rt,k) centered on the axis
    zc = ((dk/2)**2+h0**2-rt**2-k**2)/(2*(h0-k)); 
    fs = b.lathe([(0,-L), (d/2-e,-L), (d/2,-L+e), (d/2,0), (dk/2,0), (dk/2,h0), ('a',rt,k,0,zc,True), (0,k)])
    top = [f for f in fs if f.surf.k == 'plane'][-1]; b.pocket(top, hexa(0,0,s_), k, t); return b.solid()
def flat(fr, d, L, dk, s_, t, cyl=0.0):            # ISO 10642, z = 0 at the top of the head
    b = B(fr); k = (dk-d)/2; e = 0.12*d
    p = [(0,-L), (d/2-e,-L), (d/2,-L+e), (d/2,-cyl-k), (dk/2,-cyl)]+([(dk/2,0)] if cyl else [])+[(0,0)]
    fs = b.lathe(p); top = [f for f in fs if f.surf.k == 'plane'][-1]; b.pocket(top, hexa(0,0,s_), 0, t); return b.solid()
def ring(fr, ro, ri, z0, z1, c=0.0):
    b = B(fr)
    if c: b.lathe([(ri+c,z0), (ro-c,z0), (ro,z0+c), (ro,z1-c), (ro-c,z1), (ri+c,z1), (ri,z1-c), (ri,z0+c)])
    else: b.lathe([(ri,z0), (ro,z0), (ro,z1), (ri,z1)])
    return b.solid()
def box(x0, y0, z0, x1, y1, z1, r=0.0):
    b = B(); b.prism([rrect(x0,y0,x1,y1,r) if r else poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])], z0, z1); return b.solid()

# ------------- wires : swept tube with rounded corners -> mesh directly
def round_path(P, rad):
    P = [np.array(p, float) for p in P]; out = [P[0]]
    for i in range(1, len(P)-1):
        a, b, c = P[i-1], P[i], P[i+1]; u = a-b; v = c-b; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if lu < 1e-6 or lv < 1e-6: continue
        u /= lu; v /= lv; ang = math.acos(max(-1, min(1, float(-(u@v)))))
        if ang < 0.02: out.append(b); continue
        t = min(rad*math.tan(ang/2), 0.48*lu, 0.48*lv); p0 = b+u*t; p1 = b+v*t; n = max(3, int(ang/0.16))
        for k in range(n+1):
            s = k/n; out.append((1-s)**2*p0+2*s*(1-s)*b+s*s*p1)
    out.append(P[-1]); q = [out[0]]
    for p in out[1:]:
        if np.linalg.norm(p-q[-1]) > 1e-4: q.append(p)
    return np.array(q)
def tube(P, r, rad=6.0, n=12):
    P = round_path(P, rad); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    a = np.array([0,0,1.0]) if abs(T[0][2]) < .9 else np.array([1.0,0,0]); u = np.cross(T[0], a); u /= np.linalg.norm(u); V = []; N = []; m = len(P)
    for i in range(m):
        if i:                                              # parallel transport
            ax = np.cross(T[i-1], T[i]); s = np.linalg.norm(ax); c = float(T[i-1]@T[i])
            if s > 1e-9: ax /= s; th = math.atan2(s, c); u = u*math.cos(th)+np.cross(ax, u)*math.sin(th)+ax*(ax@u)*(1-math.cos(th))
            u -= T[i]*(u@T[i]); u /= np.linalg.norm(u)
        w = np.cross(T[i], u)
        for k in range(n): d = u*math.cos(TAU*k/n)+w*math.sin(TAU*k/n); V.append(P[i]+r*d); N.append(d)
    F = []
    for i in range(m-1):
        for k in range(n): a, b, c, d = i*n+k, i*n+(k+1) % n, (i+1)*n+k, (i+1)*n+(k+1) % n; F += [(a, b, d), (a, d, c)]
    V = list(V); N = list(N)
    for end, sgn in ((0,-1), (m-1,1)):
        b0 = len(V); V += [P[end]+(V[end*n+k]-P[end]) for k in range(n)]; N += [T[end]*sgn]*n
        for k in range(1, n-1): F.append((b0, b0+k, b0+k+1) if sgn > 0 else (b0, b0+k+1, b0+k))
    V = np.array(V); N = np.array(N); F = np.array(F)
    cr = np.einsum('ij,ij->i', np.cross(V[F[:,1]]-V[F[:,0]], V[F[:,2]]-V[F[:,0]]), N[F].sum(1)); F[cr < 0] = F[cr < 0][:, [0,2,1]]
    L = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()); return V, N, F, L
if __name__ == '__main__':
    f0 = Frame((0,0,0))
    for nm, S in dict(m5=shcs(f0,5,14,8.5,5,4,2.5), m3b=button(f0,3,6,5.7,1.65,2,1.04), m4f=flat(f0,4,16,8.4,2.5,1.5,0.15), ins=ring(f0,2,1.5,0,5.5,0.3), bx=box(0,0,0,10,20,5,1)).items():
        V, N, T = mesh_solid(S); print(nm, len(V), len(T), 'vol', round(volume(V, T), 3), 'open', check_watertight(V, T), V.min(0).round(3), V.max(0).round(3))
    V, N, T, L = tube([(0,0,0),(10,0,0),(10,10,0),(10,10,10)], 1.0); print('tube', len(V), len(T), volume(V, T), check_watertight(V, T), L)
