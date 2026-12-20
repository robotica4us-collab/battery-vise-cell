"""The helper functions of vise_drive.py, done with my own solids instead of CadQuery. Same names, same arguments."""
import math, numpy as np
import brep_setup
from solidkit import *
import solidkit as _s
def vec(a): return np.asarray(a, float)
def _pt(q): return (float(q[0]), float(q[1]))
def offset(segs, d):
    """move an outline inwards by d (material on the left). sharp corners are mitred, tangent joins stay joined"""
    if segs[0][0] == 'c': _, cx, cy, r, ccw = segs[0]; return [('c', cx, cy, r-d if ccw else r+d, ccw)]
    L = []
    for g in segs:
        if g[0] == 'l': p, q = vec(g[1]), vec(g[2]); t = (q-p)/np.linalg.norm(q-p); n = np.array([-t[1], t[0]])*d; L.append(['l', p+n, q+n])
        else: p, q, c = vec(g[1]), vec(g[2]), vec(g[3]); r = np.linalg.norm(p-c); r2 = r-d if g[4] else r+d; L.append(['a', c+(p-c)*r2/r, c+(q-c)*r2/r, c, g[4]])
    for i in range(len(L)):
        a, b = L[i-1], L[i]
        if np.linalg.norm(a[2]-b[1]) < 1e-6: b[1] = a[2]; continue
        assert a[0] == b[0] == 'l', 'offset needs tangent arcs'
        u = a[2]-a[1]; v = b[2]-b[1]; k = (b[1]-a[1]); s = (k[0]*v[1]-k[1]*v[0])/(u[0]*v[1]-u[1]*v[0]); x = a[1]+s*u; a[2] = x; b[1] = x
    return [tuple([g[0], _pt(g[1]), _pt(g[2])]+([_pt(g[3]), g[4]] if g[0] == 'a' else [])) for g in L]
def stack(fr, levels):
    """closed outline lofted through [(segs, z), ...] ; neighbouring outlines differ by an offset, so every band is a plane, cylinder or cone"""
    b = B(fr)
    if levels[0][0][0][0] == 'c':
        P = [(0, levels[0][1])]+[(s[0][3], z) for s, z in levels]+[(0, levels[-1][1])]; b.lathe(P, (levels[0][0][0][1], levels[0][0][0][2])); return b.solid()
    n = len(levels[0][0]); up = lambda q, z: b.f.glob(np.c_[np.array(q, float), np.full(len(q), z)]); EH = []; VV = []
    for segs, z in levels:
        row = []
        for g in segs:
            if g[0] == 'l': row.append(b.E(up([g[1], g[2]], z)))
            else:
                p0, p1, c = vec(g[1]), vec(g[2]), vec(g[3]); R = np.linalg.norm(p0-c); R0 = np.linalg.norm(vec(levels[0][0][len(row)][1])-vec(levels[0][0][len(row)][3])); a0 = math.atan2(*(p0-c)[::-1]); a1 = math.atan2(*(p1-c)[::-1]); sp = ((a1-a0) % TAU) if g[4] else -((a0-a1) % TAU); m = nstep(max(R, R0), sp); a = a0+sp*np.arange(m+1)/m; q = np.c_[c[0]+R*np.cos(a), c[1]+R*np.sin(a)]; q[0] = p0; q[-1] = p1; row.append(b.E(up(q, z), 'circle', R, b.f.glob(np.array([[c[0], c[1], z]]))[0], b.f.z))
        EH.append(row)
    for k in range(len(levels)-1): VV.append([b.E(np.vstack([up([levels[k][0][i][1]], levels[k][1]), up([levels[k+1][0][i][1]], levels[k+1][1])])) for i in range(n)])
    b.F(Surf('plane', b.fr(levels[0][1])), False, [[(e, True) for e in EH[0]]]); b.F(Surf('plane', b.fr(levels[-1][1])), True, [[(e, True) for e in EH[-1]]])
    for k in range(len(levels)-1):
        z0, z1 = levels[k][1], levels[k+1][1]
        for i, g in enumerate(levels[k][0]):
            h = levels[k+1][0][i]; L = [(EH[k][i], True), (VV[k][(i+1) % n], True), (EH[k+1][i], False), (VV[k][i], False)]
            if g[0] == 'l': p, q, r = up([g[1]], z0)[0], up([g[2]], z0)[0], up([h[1]], z1)[0]; nn = np.cross(q-p, r-p); b.F(Surf('plane', Frame(p, nn, b.f.z)), True, [L])
            else:
                R0, R1 = math.dist(g[1], g[3]), math.dist(h[1], h[3]); f = b.fr(z0, g[3])
                if abs(R0-R1) < 1e-9: b.F(Surf('cyl', f, R0), g[4], [L])
                else: b.F(Surf('cone', f, R0, 0, math.atan((R1-R0)/(z1-z0))), g[4], [L])
    return b.solid()
# ---------------------------------------------------------------- the same helpers the CadQuery script has
def cyl(p, d, r, h): return _s.cyl(p, d, r, h)
def turn(p, d, prof):
    prof = [tuple(q) for q in prof]; A = sum(prof[i][0]*prof[(i+1) % len(prof)][1]-prof[(i+1) % len(prof)][0]*prof[i][1] for i in range(len(prof))); return _s.lathe(p, d, prof if A > 0 else prof[::-1])
def slab(p, d, x, outline, h, holes=(), c0=0.0, c1=0.0):
    """extrude an outline by h from plane (p, normal d, x axis x). c0/c1 : chamfer on the bottom/top outer edge"""
    f = axf(p, d, x)
    if not c0 and not c1: b = B(f); b.prism([outline]+list(holes), 0, h); return sol(b.solid())
    lv = ([(offset(outline, c0), 0.0)] if c0 else [])+[(outline, c0), (outline, h-c1)]+([(offset(outline, c1), h)] if c1 else []); s = sol(stack(f, lv))
    if holes: s = cut(s, [_hole(f, g, h) for g in holes])
    return s
def _hole(f, g, h):
    k = [tuple([q[0], q[2], q[1]]+([q[3], not q[4]] if q[0] == 'a' else [])) for q in g[::-1]] if g[0][0] != 'c' else [('c', g[0][1], g[0][2], g[0][3], True)]; b = B(Frame(f.o-f.z, f.z, f.x)); b.prism([k], 0, h+2); return sol(b.solid())
def screw(kind, p, d, dia, L, head, k, hexk, t, whole=0.0):
    """p = under the head (cap, button) or top of the head (flat). d points from the head along the shank"""
    f = Frame(p, -unit(d), (1,0,0) if abs(unit(d)[0]) < .9 else (0,1,0)); S = {'cap': lambda: shcs(f, dia, L, head, k, hexk, t), 'button': lambda: button(f, dia, L, head, k, hexk, t), 'flat': lambda: flat_(f, dia, L, head, hexk, t, whole)}[kind](); return sol(S)
flat_ = __import__('build').flat
def setscrew(p, d, dia, L, hexk, tip):
    """p = the key end, d = towards the tip. tip : diameter of the flat or soft tip"""
    f = Frame(p, -unit(d), (1,0,0) if abs(unit(d)[0]) < .9 else (0,1,0)); b = B(f); e = .1*dia; fs = b.lathe([(0,-L), (tip/2,-L), (tip/2,-L+1.0), (dia/2-e,-L+1.0), (dia/2,-L+1.0+e), (dia/2,-e), (dia/2-e,0), (0,0)]); top = [q for q in fs if q.surf.k == 'plane' and q.sense][-1]; b.pocket(top, hexa(0,0,hexk), 0, min(.45*L, .9*dia)); return sol(b.solid())
# ---------------------------------------------------------------- gears : direct meshes
class Mesh_:
    """V, N, T plus edge strips, for shapes that are not planes, cylinders or cones"""
    def __init__(s, V, N, T, strips, note): s.V = V; s.N = N; s.T = T; s.strips = strips; s.note = note; s.S = []
    def weld(s): V, T, ok = _s.weld(s.V, s.T); return Sol(V, T[ok], np.zeros(ok.sum(), np.int32), [(Surf('plane', Frame((0,0,0))), True)])
    def vol(s): return volume(s.V, s.T)
def involute(m, z, al=20.0, ha=1.0, hf=1.25, back=0.06, n=5):
    """one tooth of a spur gear : [(angle, radius)] up the flank, symmetric about 0"""
    r = m*z/2; rb = r*math.cos(math.radians(al)); ra = r+ha*m; rf = r-hf*m; inv = lambda a: math.tan(a)-a; s0 = math.pi/(2*z)-back/(2*r)+inv(math.radians(al)); r0 = max(rb, rf); out = []
    for i in range(n+1): q = r0+(ra-r0)*i/n; a = math.acos(min(1, rb/q)); out.append((s0-inv(a), q))
    if rf < rb: out.insert(0, (out[0][0], rf))
    return out, rf, ra
def extrude_profile(fr, prof, holes, w, smooth):
    """prof : closed CCW points with a per-corner sharp flag ; holes : circles (x, y, r). flat caps, smooth normals along runs of unflagged corners"""
    P = np.array([q[:2] for q in prof]); n = len(P); V = []; N = []; T = []; st = []; k = 0
    d = np.roll(P, -1, 0)-P; d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.c_[d[:,1], -d[:,0]]; loops = [P]; sharp = [bool(q[2]) for q in prof]
    na = np.array([nn[i] if sharp[i] else (nn[i-1]+nn[i])/np.linalg.norm(nn[i-1]+nn[i]) for i in range(n)]); nb = np.array([nn[i] if sharp[(i+1) % n] else (nn[i]+nn[(i+1) % n])/np.linalg.norm(nn[i]+nn[(i+1) % n]) for i in range(n)])
    def quadrow(A, Bp, NA, NB):
        nonlocal k
        for i in range(len(A)): V.extend([(*A[i], 0), (*Bp[i], 0), (*Bp[i], w), (*A[i], w)]); N.extend([(*NA[i], 0), (*NB[i], 0), (*NB[i], 0), (*NA[i], 0)]); T.extend([(k, k+1, k+2), (k, k+2, k+3)]); k += 4
    quadrow(P, np.roll(P, -1, 0), na, nb)
    for i in range(n):
        if sharp[i]: st.append((True, np.array([(*P[i], 0), (*P[i], w)])))
    for z in (0, w): st.append((True, np.c_[np.vstack([P, P[:1]]), np.full(n+1, z)]))
    for h in holes:
        if len(h) == 4:                                    # round hole with two flats : (cx, cy, r, half width)
            cx, cy, r, w2 = h; a0 = math.acos(w2/r); m = nstep(r, math.pi-2*a0); a = a0+(math.pi-2*a0)*np.arange(m+1)/m; a = np.r_[a, a+math.pi]; C = np.c_[cx+r*np.cos(a), cy+r*np.sin(a)]; m = len(C); loops.append(C); D = np.roll(C, -1, 0); rad = -np.c_[np.cos(a), np.sin(a)]; nA = rad.copy(); nB = np.roll(rad, -1, 0)
            for i, sx in ((m//2-1, 1), (m-1, -1)): nA[i] = nB[i] = (sx, 0)
            quadrow(D, C, nB, nA)
            for i in (0, m//2-1, m//2, m-1): st.append((True, np.array([(*C[i], 0), (*C[i], w)])))
        else:
            cx, cy, r = h; m = nstep(r, TAU); a = TAU*np.arange(m)/m; C = np.c_[cx+r*np.cos(a), cy+r*np.sin(a)]; nc = -np.c_[np.cos(a), np.sin(a)]; loops.append(C); D = np.roll(C, -1, 0); quadrow(D, C, np.roll(nc, -1, 0), nc)
        for z in (0, w): st.append((True, np.c_[np.vstack([C, C[:1]]), np.full(m+1, z)]))
    Q = np.vstack(loops); sg = []; o = 0
    for L in loops: sg += [(o+i, o+(i+1) % len(L)) for i in range(len(L))]; o += len(L)
    t, rm = cdt(Q, sg); ar = (Q[t[:,1],0]-Q[t[:,0],0])*(Q[t[:,2],1]-Q[t[:,0],1])-(Q[t[:,1],1]-Q[t[:,0],1])*(Q[t[:,2],0]-Q[t[:,0],0]); t = np.where(ar[:,None] > 0, t, t[:, [0,2,1]])
    for z, s in ((0, -1), (w, 1)): V.extend([(x, y, z) for x, y in Q]); N.extend([(0, 0, s)]*len(Q)); tt = t if s > 0 else t[:, [0,2,1]]; T.extend((tt+k).tolist()); k += len(Q)
    V = fr.glob(np.array(V, float)); N = fr.vec(np.array(N, float)); return V, N, np.array(T, int), [(s, fr.glob(q)) for s, q in st]
def spur(p, d, x, m, z, w, holes=(), phase=0.0, note=''):
    t, rf, ra = involute(m, z); pr = []
    for i in range(z):
        c = phase+TAU*i/z; left = [(c-a, r) for a, r in t]; right = [(c+a, r) for a, r in t[::-1]]; row = left+right
        for j, (a, r) in enumerate(row): pr.append((r*math.cos(a), r*math.sin(a), j in (0, len(t)-1, len(t), len(row)-1) or (r == rf or j in (1, len(row)-2)) and rf < m*z/2*math.cos(math.radians(20)) and j in (0, len(row)-1)))
        a0 = c+t[0][0]; a1 = c+TAU/z-t[0][0]
        for q in (1/3, 2/3): a = a0+(a1-a0)*q; pr.append((rf*math.cos(a), rf*math.sin(a), False))
    V, N, T, st = extrude_profile(axf(p, d, x), pr, holes, w, None); return Mesh_(V, N, T, st, note)
def worm_thread(p, d, x, r_out, r_root, pitch, half_deg, z0, z1, crest, hand=1, n=48, phase=0.0):
    """one-start trapezoid thread between z0 and z1 on a core of r_root. the thread runs out smoothly at both ends"""
    f = axf(p, d, x); h = r_out-r_root; t = math.tan(math.radians(half_deg)); a = crest/2; b_ = a+h*t; turns = (z1-z0-2*b_)/pitch; m = int(turns*n); V = []; N = []; T = []; st = []
    ramp = 0.22; prof = lambda s: min(1.0, s*turns/ramp, (1-s)*turns/ramp)
    rows = []                                              # across the thread : root-, crest-, crest+, root+
    for i in range(m+1):
        s = i/m; th = phase+hand*TAU*turns*s; zc = z0+b_+pitch*turns*s; k = max(0.0, prof(s)); k = math.sin(k*math.pi/2); rr = r_root+h*k; hb = a+h*t; ht = hb-h*k*t; rows.append([(th, zc-hb, r_root), (th, zc-ht, rr), (th, zc+ht, rr), (th, zc+hb, r_root)])
    P = lambda q: (q[2]*math.cos(q[0]), q[2]*math.sin(q[0]), q[1]); R = np.array([[P(q) for q in r] for r in rows]); k = 0; tl = pitch/(TAU*(r_out+r_root)/2)*hand
    for j in range(3):
        A, C = R[:, j], R[:, j+1]; nn = []
        for i in range(m+1):
            th = rows[i][0][0]; e = np.array([math.cos(th), math.sin(th), 0]); u = np.array([-math.sin(th), math.cos(th), 0])*hand
            if j == 1: q = e
            else: q = np.array([e[0]*math.sin(math.radians(half_deg)), e[1]*math.sin(math.radians(half_deg)), (-1 if j == 0 else 1)*math.cos(math.radians(half_deg))]); q = q-u*abs(tl)*q[2]
            nn.append(q/np.linalg.norm(q))
        V += [tuple(q) for q in A]+[tuple(q) for q in C]; N += [tuple(q) for q in nn]*2; M1 = m+1
        for i in range(m): q = (k+i, k+i+1, k+M1+i+1, k+M1+i); T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
        k += 2*M1
    V = np.array(V); N = np.array(N); T = np.array(T); cr = np.einsum('ij,ij->i', np.cross(V[T[:,1]]-V[T[:,0]], V[T[:,2]]-V[T[:,0]]), N[T].sum(1)); T[cr < 0] = T[cr < 0][:, [0,2,1]]
    # close the underside just inside the core so the thread is its own closed ribbon
    ins = r_root-.25; Rb = np.array([[(ins*math.cos(r[0][0]), ins*math.sin(r[0][0]), z) for z in (r[0][1], r[3][1])] for r in rows]); kk = len(V); extra = []; en = []; et = []
    def strip(A, C, nrm):
        nonlocal kk
        extra.extend(map(tuple, A)); extra.extend(map(tuple, C)); en.extend(map(tuple, nrm)); en.extend(map(tuple, nrm)); M1 = len(A)
        for i in range(M1-1): q = (kk+i, kk+i+1, kk+M1+i+1, kk+M1+i); et.extend([(q[0], q[1], q[2]), (q[0], q[2], q[3])])
        kk += 2*M1
    E = np.array([[math.cos(r[0][0]), math.sin(r[0][0]), 0] for r in rows]); Zz = np.tile([0, 0, 1.0], (m+1, 1)); strip(Rb[:, 0], Rb[:, 1], -E); strip(R[:, 0], Rb[:, 0], -Zz); strip(R[:, 3], Rb[:, 1], Zz)
    for i, s in ((0, -1), (m, 1)):
        th = rows[i][0][0]; u = np.array([-math.sin(th), math.cos(th), 0])*hand*s; pts = [R[i, 0], R[i, 3], Rb[i, 1], Rb[i, 0]]; extra.extend(map(tuple, pts)); en.extend([tuple(u)]*4); et.extend([(kk, kk+1, kk+2), (kk, kk+2, kk+3)]); kk += 4
    V = np.vstack([V, extra]); N = np.vstack([N, en]); T2 = np.array(et); cr = np.einsum('ij,ij->i', np.cross(V[T2[:,1]]-V[T2[:,0]], V[T2[:,2]]-V[T2[:,0]]), N[T2].sum(1)); T2[cr < 0] = T2[cr < 0][:, [0,2,1]]; T = np.vstack([T, T2])
    for j in range(4): st.append((True, f.glob(R[:, j])))
    return Mesh_(f.glob(V), f.vec(N), T, st, '')

def worm_wheel(c, a, r2, z2, pitch, r_hob, r_clear, r_pitch, half_deg, b, r_bore, r_max, gap_z, back=.10, ns=15, nf=10):
    """bronze wheel as a hob would leave it : in every slice across the face the tooth is whatever the worm's section misses while the two roll together.
    axis +Y through c, worm on the +X side"""
    t = math.tan(math.radians(half_deg)); ys = np.linspace(-b/2, b/2, ns); step = TAU/z2; m = 2*nf+2
    ph = np.radians(np.linspace(-30, 30, 241))[None, :]
    def flank(y, rs, sg):
        """largest half angle (signed by sg) the tooth may have at each radius"""
        r = rs[:, None]; lo = np.zeros((len(rs), ph.shape[1])); hi = np.full_like(lo, step*.75)
        def g(q):                                            # > 0 : this point of the tooth is inside the worm thread
            X_ = r*np.cos(ph+sg*q); Z_ = r*np.sin(ph+sg*q); rho = np.hypot(a-X_, y); dz = -pitch*np.arctan2(y, a-X_)/TAU; return np.where(rho < r_hob-1e-9, sg*(Z_-r2*ph-dz)-(pitch/4+(rho-r_pitch)*t-back/2), -1.0)
        lo[:] = -step*.5
        for _ in range(44): md = (lo+hi)/2; k = g(md) > 0; hi = np.where(k, md, hi); lo = np.where(k, lo, md)
        return lo.min(1)
    def sl(y):
        rr = a-math.sqrt(r_hob**2-y*y); rt = min(r_max, a-math.sqrt(max(r_clear**2-y*y, 0))); rs = np.linspace(rr, rt, nf); rs[0] += 1e-4; up = flank(y, rs, 1); dn = flank(y, rs, -1); rs[0] = rr; out = []
        for i in range(z2):
            c0 = gap_z/r2+step/2+i*step; mid = c0+(up[-1]-dn[-1])/2; e0 = c0+up[0]; e1 = c0+step-dn[0]
            out += [(c0-dn[k], rs[k]) for k in range(nf)]+[(mid, rs[-1])]+[(c0+up[k], rs[k]) for k in range(nf-1, -1, -1)]+[((e0+e1)/2, rs[0])]
        return np.array([(r*math.cos(q), y, r*math.sin(q)) for q, r in out])+vec(c)
    G = np.array([sl(y) for y in ys]); n = G.shape[1]; V = []; N = []; T = []; st = []; k = 0; sharp = {0, nf-1, nf+1, 2*nf}; nn = []
    for j in range(n):
        A, C = G[:, j], G[:, (j+1) % n]; q = np.cross(np.gradient((A+C)/2, axis=0), C-A); nn.append(q/np.linalg.norm(q, axis=1)[:, None])
    s0 = np.sign(nn[nf-1][ns//2]@(G[ns//2, nf-1]-vec(c))); nn = [q*s0 for q in nn]; av = lambda p, q: (p+q)/np.linalg.norm(p+q, axis=1)[:, None]
    for j in range(n):
        A, C = G[:, j], G[:, (j+1) % n]; V += [*A, *C]; N += [*(nn[j] if j % m in sharp else av(nn[j-1], nn[j])), *(nn[j] if (j+1) % m in sharp else av(nn[j], nn[(j+1) % n]))]
        for i in range(ns-1): q = (k+i, k+i+1, k+ns+i+1, k+ns+i); T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
        k += 2*ns
        if j % m in sharp: st.append((True, A))
    mm = nstep(r_bore, TAU); an = TAU*np.arange(mm)/mm; R0 = np.array([(r_bore*math.cos(q), -b/2, r_bore*math.sin(q)) for q in an])+vec(c); R1 = R0+np.array([0, b, 0]); nb = -np.array([(math.cos(q), 0, math.sin(q)) for q in an])
    V += [*R0, *R1]; N += [*nb, *nb]
    for i in range(mm): q = (k+i, k+(i+1) % mm, k+mm+(i+1) % mm, k+mm+i); T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    k += 2*mm
    for e, R_, sg in ((0, R0, -1), (ns-1, R1, 1)):
        Q = np.vstack([G[e], R_]); seg = [(i, (i+1) % n) for i in range(n)]+[(n+i, n+(i+1) % mm) for i in range(mm)]; tt, rm = cdt(Q[:, [0, 2]], seg); V += [*Q]; N += [(0, sg, 0)]*len(Q); T += (tt+k).tolist(); k += len(Q); st += [(True, np.vstack([G[e], G[e][:1]])), (True, np.vstack([R_, R_[:1]]))]
    V = np.array(V); N = np.array(N, float); T = np.array(T); cr = np.einsum('ij,ij->i', np.cross(V[T[:,1]]-V[T[:,0]], V[T[:,2]]-V[T[:,0]]), N[T].sum(1)); T[cr < 0] = T[cr < 0][:, [0,2,1]]
    w = Mesh_(V, N, T, st, ''); w.tooth = (ys, [(lambda y: (a-math.sqrt(r_hob**2-y*y), flank(y, np.array([a-math.sqrt(r_hob**2-y*y)+1e-4, r2, min(r_max, a-math.sqrt(max(r_clear**2-y*y, 0)))]), 1)))(y) for y in ys]); return w
def spur_stepped(p, d, x, m, z, w, r1, r2, at, deep, extra=(), phase=0.0):
    """spur gear whose holes 'at' are r1 at the bottom and r2 for the top 'deep'. made as two stacked plates"""
    f = axf(p, d, x); a = spur(p, d, x, m, z, w-deep, [(*q, r1) if not isinstance(r1, tuple) else (*q, *r1) for q in at]+list(extra), phase); b_ = spur(f.o+f.z*(w-deep), d, x, m, z, deep, [(*q, r2) for q in at]+list(extra), phase); return a, b_
