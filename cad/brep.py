"""B-rep (from STEP or built here) -> watertight mesh with analytic normals, true CAD edges and a face table."""
import math, numpy as np
from cdt import cdt
from stepread import parse
TAU = 2*math.pi
CHORD = 0.012      # mm, max chord error
ANG = math.radians(7.5)   # max angular step
def unit(v):
    v = np.asarray(v, float); return v/np.linalg.norm(v)
def nstep(R, span, chord=None, ang=None):
    chord = CHORD if chord is None else chord; ang = ANG if ang is None else ang
    if R < 1e-9: return 1
    a = 2*math.acos(max(-1.0, 1-min(chord/R, 1))) if chord < R else ang
    a = min(max(a, 1e-3), ang)
    return max(1, int(math.ceil(abs(span)/a-1e-9)))
def stepang(R): return TAU/nstep(R, TAU)

class Frame:
    def __init__(s, o, z=(0,0,1), x=(1,0,0)):
        s.o = np.asarray(o, float); s.z = unit(z)
        x = np.asarray(x, float); x = x - s.z*np.dot(x, s.z)
        if np.linalg.norm(x) < 1e-9:
            x = np.array([1.0,0,0]) if abs(s.z[0]) < .9 else np.array([0,1.0,0]); x = x - s.z*np.dot(x, s.z)
        s.x = unit(x); s.y = np.cross(s.z, s.x)
    def loc(s, P):
        d = np.asarray(P, float)-s.o; return np.stack([d@s.x, d@s.y, d@s.z], -1)
    def glob(s, L):
        L = np.asarray(L, float); return s.o + L[...,0:1]*s.x + L[...,1:2]*s.y + L[...,2:3]*s.z
    def vec(s, L):
        L = np.asarray(L, float); return L[...,0:1]*s.x + L[...,1:2]*s.y + L[...,2:3]*s.z

class Surf:
    def __init__(s, kind, fr, R=0.0, r=0.0, alpha=0.0):
        s.k = kind; s.f = fr; s.R = R; s.r = r; s.a = alpha
    def normal(s, P):
        """outward natural normal (away from axis / along +z for planes) at 3-D points on the surface"""
        L = s.f.loc(P)
        if s.k == 'plane': n = np.zeros_like(L); n[...,2] = 1; return s.f.vec(n)
        rho = np.hypot(L[...,0], L[...,1]); rr = np.where(rho < 1e-9, 1, rho)
        cx, cy = L[...,0]/rr, L[...,1]/rr
        if s.k == 'cyl': n = np.stack([cx, cy, 0*cx], -1)
        elif s.k == 'cone':
            ca, sa = math.cos(s.a), math.sin(s.a); n = np.stack([cx*ca, cy*ca, -sa+0*cx], -1)
        elif s.k == 'sph': n = L/np.linalg.norm(L, axis=-1, keepdims=True)
        elif s.k == 'tor':
            q = rho-s.R; l = np.hypot(q, L[...,2]); l = np.where(l < 1e-12, 1, l)
            n = np.stack([cx*q/l, cy*q/l, L[...,2]/l], -1)
        return s.f.vec(n)
    def project(s, P):
        """snap points onto the surface along the natural normal"""
        L = s.f.loc(P).copy(); rho = np.hypot(L[...,0], L[...,1]); rr = np.where(rho < 1e-9, 1, rho)
        if s.k == 'plane': L[...,2] = 0
        elif s.k == 'cyl': L[...,0] *= s.R/rr; L[...,1] *= s.R/rr
        elif s.k == 'cone':
            t = (s.R + L[...,2]*math.tan(s.a))/rr; L[...,0] *= t; L[...,1] *= t
        elif s.k == 'sph': L *= (s.R/np.linalg.norm(L, axis=-1))[..., None]
        elif s.k == 'tor':
            q = rho-s.R; l = np.hypot(q, L[...,2]); l = np.where(l < 1e-12, 1, l)
            nr = s.R + q*s.r/l; L[...,0] *= nr/rr; L[...,1] *= nr/rr; L[...,2] *= s.r/l
        return s.f.glob(L)

class Edge:
    __slots__ = ('p','kind','faces','seam','R','c','ax','closed')
    def __init__(s, p, kind='line', R=0, c=None, ax=None):
        s.p = np.asarray(p, float); s.kind = kind; s.faces = []; s.seam = False; s.R = R; s.c = c; s.ax = ax
        s.closed = np.linalg.norm(s.p[0]-s.p[-1]) < 1e-7
class Face:
    __slots__ = ('surf','sense','loops','area','mesh','rng','full')
    def __init__(s, surf, sense, loops): s.surf = surf; s.sense = sense; s.loops = loops
class Solid:
    def __init__(s, faces, edges): s.faces = faces; s.edges = edges

# ---------------------------------------------------------------- STEP
class StepModel:
    def __init__(s, path):
        s.E = parse(path); s.cache = {}
    def a(s, i): return s.E[int(i)][1]
    def t(s, i): return s.E[int(i)][0]
    def pt(s, i): return np.array(s.a(i)[1], float)
    def frame(s, i):
        q = s.a(i); z = s.pt(q[2]) if q[2] is not None else (0,0,1); x = s.pt(q[3]) if q[3] is not None else (1,0,0)
        return Frame(s.pt(q[1]), z, x)
    def curve(s, i):
        t = s.t(i); a = s.a(i)
        if t in ('SURFACE_CURVE','SEAM_CURVE','INTERSECTION_CURVE'): return s.curve(a[1])
        if t == 'LINE':
            v = s.a(a[2]); return ('line', s.pt(a[1]), s.pt(v[1])*v[2])
        if t == 'CIRCLE': return ('circle', s.frame(a[1]), a[2])
        if t == 'ELLIPSE': return ('ellipse', s.frame(a[1]), a[2], a[3])
        if t == 'B_SPLINE_CURVE_WITH_KNOTS':
            return ('bs', a[1], np.array([s.pt(q) for q in a[2]]), a[6], a[7], None)
        if t == '*' and 'B_SPLINE_CURVE_WITH_KNOTS' in a:
            b = a['B_SPLINE_CURVE']; k = a['B_SPLINE_CURVE_WITH_KNOTS']; w = a.get('RATIONAL_B_SPLINE_CURVE')
            return ('bs', b[0], np.array([s.pt(q) for q in b[1]]), k[0], k[1], w[0] if w else None)
        raise ValueError(t)
    def surf(s, i):
        t = s.t(i); a = s.a(i)
        if t == 'PLANE': return Surf('plane', s.frame(a[1]))
        if t == 'CYLINDRICAL_SURFACE': return Surf('cyl', s.frame(a[1]), a[2])
        if t == 'CONICAL_SURFACE': return Surf('cone', s.frame(a[1]), a[2], 0, a[3])
        if t == 'SPHERICAL_SURFACE': return Surf('sph', s.frame(a[1]), a[2])
        if t == 'TOROIDAL_SURFACE': return Surf('tor', s.frame(a[1]), a[2], a[3])
        raise ValueError(t)
    def edge(s, i):
        if i in s.cache: return s.cache[i]
        _, v1, v2, cv, same = s.a(i)
        p1 = s.pt(s.a(v1)[1]); p2 = s.pt(s.a(v2)[1]); c = s.curve(cv); same = same == '.T.'
        e = sample_edge(c, p1, p2, same, int(v1) == int(v2))
        if s.t(cv) == 'SEAM_CURVE': e.seam = True
        s.cache[i] = e; return e
    def solid(s, i):
        """i : MANIFOLD_SOLID_BREP"""
        shell = s.a(i)[1]; faces = []; es = {}
        for f in s.a(shell)[1]:
            _, bounds, sf, sense = s.a(f); loops = []
            F = Face(s.surf(sf), sense == '.T.', loops)
            for b in bounds:
                _, lp, ori = s.a(b); L = []
                if s.t(lp) == 'VERTEX_LOOP': continue
                for oe in s.a(lp)[1]:
                    _, _, _, ec, fw = s.a(oe); ec = int(ec); e = s.edge(ec); es[ec] = e
                    L.append((e, fw == '.T.')); e.faces.append(F)
                if ori != '.T.': L = [(e, not w) for e, w in reversed(L)]
                loops.append(L)
            faces.append(F)
        return Solid(faces, list(es.values()))
    def parts(s):
        """[(name, color, [solids])] for a flat assembly with identity placements, or a single part file"""
        sr_of = {}; name = {}
        for i, (t, a) in s.E.items():
            if t == 'SHAPE_DEFINITION_REPRESENTATION':
                pd = s.a(a[0])[2]
                if s.t(pd) == 'PRODUCT_DEFINITION':
                    sr_of[int(pd)] = int(a[1]); name[int(pd)] = s.a(s.a(s.a(pd)[2])[2])[0]
        col = {}
        for i, (t, a) in s.E.items():
            if t == 'STYLED_ITEM':
                try:
                    x = s.a(a[1][0]); ssu = s.a(x[0][0]); sss = s.a(ssu[1]); fa = s.a(sss[1][0]); fs = s.a(fa[0]); fc = s.a(fs[1][0]); rgb = s.a(fc[1])
                    col[int(a[2])] = tuple(rgb[1:4])
                except Exception: pass
        out = []
        for pd, sr in sr_of.items():
            sols = [int(k) for k in s.a(sr)[1] if s.t(k) == 'MANIFOLD_SOLID_BREP']
            if sols: out.append((name[pd], col.get(sols[0]), sols))
        return out

def bspline_eval(c, ts):
    _, deg, P, mult, kn, w = c
    U = np.repeat(np.array(kn, float), mult); n = len(P)
    H = np.c_[P*(np.array(w)[:,None] if w else 1), np.array(w) if w else np.ones(n)]
    out = []
    for t in ts:
        t = min(max(t, U[deg]), U[n]); k = min(max(np.searchsorted(U, t, 'right')-1, deg), n-1)
        d = [H[j+k-deg].copy() for j in range(deg+1)]
        for r in range(1, deg+1):
            for j in range(deg, r-1, -1):
                den = U[j+1+k-r]-U[j+k-deg]; a = 0 if den == 0 else (t-U[j+k-deg])/den
                d[j] = (1-a)*d[j-1]+a*d[j]
        out.append(d[deg][:3]/d[deg][3])
    return np.array(out)

def sample_edge(c, p1, p2, same, closed):
    k = c[0]
    if k == 'line': return Edge([p1, p2], 'line')
    if k in ('circle','ellipse'):
        f = c[1]; R = c[2]; r2 = c[3] if k == 'ellipse' else R
        def par(p): l = f.loc(p); return math.atan2(l[1]/r2, l[0]/R)
        u1, u2 = par(p1), par(p2)
        if same:
            span = (u2-u1) % TAU
        else: span = -((u1-u2) % TAU)
        if closed or abs(span) < 1e-7 or abs(abs(span)-TAU) < 1e-7: span = TAU if same else -TAU
        n = nstep(max(R, r2), span)
        u = u1 + span*np.arange(n+1)/n
        q = f.glob(np.stack([R*np.cos(u), r2*np.sin(u), 0*u], -1)); q[0] = p1; q[-1] = p2
        return Edge(q, k, R, f.o, f.z)
    if k == 'bs':
        _, deg, P, mult, kn, w = c
        a, b = kn[0], kn[-1]
        # vertex parameters: ends of the knot range (OCC trims the spline at the vertices) else closest
        def closest(p, guess):
            ts = np.linspace(a, b, 400); q = bspline_eval(c, ts); d = np.linalg.norm(q-p, axis=1); j = d.argmin()
            lo, hi = ts[max(j-1,0)], ts[min(j+1,399)]
            for _ in range(60):
                m1 = lo+(hi-lo)/3; m2 = hi-(hi-lo)/3; e = bspline_eval(c, [m1, m2])
                if np.linalg.norm(e[0]-p) < np.linalg.norm(e[1]-p): hi = m2
                else: lo = m1
            return (lo+hi)/2
        ea, eb = bspline_eval(c, [a, b]); A, B = (p1, p2) if same else (p2, p1)
        ta = a if np.linalg.norm(ea-A) < 1e-4 else closest(A, a); tb = b if np.linalg.norm(eb-B) < 1e-4 else closest(B, b)
        ts = [ta, tb]; qs = list(bspline_eval(c, ts)); 
        # adaptive
        ts = list(np.linspace(ta, tb, 9)); qs = list(bspline_eval(c, ts)); i = 0
        while i < len(ts)-1 and len(ts) < 3000:
            m = (ts[i]+ts[i+1])/2; qm = bspline_eval(c, [m])[0]
            d = qs[i+1]-qs[i]; l = np.linalg.norm(d)
            dev = np.linalg.norm(np.cross(qm-qs[i], d))/l if l > 1e-9 else np.linalg.norm(qm-qs[i])
            # turning angle
            v1, v2 = qm-qs[i], qs[i+1]-qm; n1, n2 = np.linalg.norm(v1), np.linalg.norm(v2)
            an = math.acos(max(-1, min(1, float(v1@v2/(n1*n2))))) if n1 > 1e-6 and n2 > 1e-6 else 0
            if dev > CHORD or (an > ANG/2 and l > 0.05): ts.insert(i+1, m); qs.insert(i+1, qm)
            else: i += 1
        q = np.array(qs); 
        if not same: q = q[::-1]
        q[0] = p1; q[-1] = p2
        return Edge(q, 'bs')

# ---------------------------------------------------------------- tessellation
def loop_points(L):
    out = []
    for e, fw in L:
        q = e.p if fw else e.p[::-1]
        out.append(q[:-1])
    return np.concatenate(out)

def unwrap(u, ok=None):
    u = np.array(u, float)
    last = None
    for i in range(len(u)):
        if ok is not None and not ok[i]: continue
        if last is not None: u[i] += TAU*round((last-u[i])/TAU)
        last = u[i]
    return u

def tess_face(F):
    s = F.surf; loops = [loop_points(L) for L in F.loops]
    f = s.f
    # ---- parameterise loops into a 2-D domain with an invertible map back to 3-D
    if s.k == 'plane':
        uv = [f.loc(q)[:, :2] for q in loops]
        back = lambda W: f.glob(np.c_[W, np.zeros(len(W))]); curved = False
    elif s.k in ('cyl', 'cone', 'tor'):
        Ls = [f.loc(q) for q in loops]; U = []; 
        for l in Ls:
            rho = np.hypot(l[:,0], l[:,1]); U.append(unwrap(np.arctan2(l[:,1], l[:,0]), rho > 1e-6))
        if s.k == 'cyl':
            zs = np.concatenate([l[:,2] for l in Ls]); h = max(zs.max()-zs.min(), 1e-6)
            st = stepang(s.R); k = max(s.R, 0.5*h/st)
            uv = [np.c_[u*k, l[:,2]] for u, l in zip(U, Ls)]; per = (TAU*k, 0)
            def back(W): u = W[:,0]/k; return f.glob(np.stack([s.R*np.cos(u), s.R*np.sin(u), W[:,1]], -1))
        elif s.k == 'cone':
            sa, ta = math.sin(abs(s.a)), math.tan(s.a); sg = 1 if s.a > 0 else -1
            rho = [np.hypot(l[:,0], l[:,1]) for l in Ls]
            # fold u for points sitting on the apex : irrelevant, rho = 0
            if len(U) > 1:                                     # holes : same turn as the loop that runs round the axis
                sp = [np.ptp(u[r > 1e-6]) for u, r in zip(U, rho)]; o = int(np.argmax(sp)); c0 = (U[o][rho[o] > 1e-6].min()+U[o][rho[o] > 1e-6].max())/2
                U = [u if i == o else u+TAU*round((c0-(u.min()+u.max())/2)/TAU) for i, u in enumerate(U)]
            allu = np.concatenate([u[r > 1e-6] for u, r in zip(U, rho)]); um = (allu.min()+allu.max())/2
            rm = max(r.max() for r in rho)
            if min(r.min() for r in rho) < 1e-6 or sa > 0.12:
                uv = [np.c_[r/sa*np.cos((u-um)*sa), r/sa*np.sin((u-um)*sa)] for u, r in zip(U, rho)]; per = None
                def back(W):
                    R_ = np.hypot(W[:,0], W[:,1]); ph = np.arctan2(W[:,1], W[:,0]); u = ph/sa+um; r = R_*sa
                    return f.glob(np.stack([r*np.cos(u), r*np.sin(u), (r-s.R)/ta], -1))
                def shift(u0): return None
            else:
                k = rm; uv = [np.c_[u*k, l[:,2]] for u, l in zip(U, Ls)]; per = (TAU*k, 0)
                def back(W): u = W[:,0]/k; r = s.R+W[:,1]*ta; return f.glob(np.stack([r*np.cos(u), r*np.sin(u), W[:,1]], -1))
        else:
            Vv = []
            for l in Ls:
                rho = np.hypot(l[:,0], l[:,1]); Vv.append(unwrap(np.arctan2(l[:,2], rho-s.R)))
            k = s.R+s.r
            uv = [np.c_[u*k, v*s.r] for u, v in zip(U, Vv)]; per = (TAU*k, TAU*s.r)
            def back(W):
                u, v = W[:,0]/k, W[:,1]/s.r; r = s.R+s.r*np.cos(v)
                return f.glob(np.stack([r*np.cos(u), r*np.sin(u), s.r*np.sin(v)], -1))
        curved = True
        if per is not None and len(uv) > 1:
            ar = [abs(np.sum(w[:,0]*np.roll(w[:,1],-1)-np.roll(w[:,0],-1)*w[:,1])) for w in uv]; o = int(np.argmax(ar)); c0 = (uv[o].min(0)+uv[o].max(0))/2
            for i in range(len(uv)):
                if i == o: continue
                c = (uv[i].min(0)+uv[i].max(0))/2
                for d in (0, 1):
                    if per[d]: uv[i][:, d] += per[d]*round((c0[d]-c[d])/per[d])
    elif s.k == 'sph':
        allp = np.concatenate(loops); m = unit((allp-f.o).mean(0)); g = Frame(f.o, m, f.x)
        def fwd(q):
            l = g.loc(q); a = np.arccos(np.clip(l[:,2]/s.R, -1, 1)); r = np.hypot(l[:,0], l[:,1]); r = np.where(r < 1e-12, 1, r)
            return np.c_[l[:,0]/r*a*s.R, l[:,1]/r*a*s.R]
        uv = [fwd(q) for q in loops]
        def back(W):
            a = np.hypot(W[:,0], W[:,1])/s.R; r = np.where(a < 1e-12, 1, a)*s.R
            return g.glob(np.stack([W[:,0]/r*s.R*np.sin(a), W[:,1]/r*s.R*np.sin(a), s.R*np.cos(a)], -1))
        curved = True
    # ---- check closure (net winding) : OCC always writes seams, so only warn
    P3 = np.concatenate(loops); W = np.concatenate(uv); segs = []; b = 0
    for q in loops:
        n = len(q); segs += [(b+i, b+(i+1) % n) for i in range(n)]; b += n
    nb = len(W)
    extra = np.zeros((0, 2))
    if s.k in ('tor', 'sph'):
        lo, hi = W.min(0), W.max(0)
        if s.k == 'tor': du = stepang(s.R+s.r)*(s.R+s.r); dv = stepang(s.r)*s.r
        else: du = dv = stepang(s.R)*s.R
        nu = max(1, int(round((hi[0]-lo[0])/du))); nv = max(1, int(round((hi[1]-lo[1])/dv)))
        if nu*nv < 60000:
            gx, gy = np.meshgrid(lo[0]+(hi[0]-lo[0])*np.arange(1, nu)/nu, lo[1]+(hi[1]-lo[1])*np.arange(1, nv)/nv)
            extra = np.c_[gx.ravel(), gy.ravel()]
            if len(extra):
                from matplotlib.path import Path
                ins = np.zeros(len(extra), bool); b = 0
                for q in uv: ins ^= Path(np.vstack([q, q[:1]])).contains_points(extra)
                extra = extra[ins]
                if len(extra):
                    A = W[[a for a, _ in segs]]; B = W[[c for _, c in segs]]; keep = np.ones(len(extra), bool)
                    for i0 in range(0, len(extra), 512):
                        X = extra[i0:i0+512, None]; d = B-A; t = np.clip(((X-A)*d).sum(-1)/np.maximum((d*d).sum(-1), 1e-18), 0, 1)
                        dd = np.linalg.norm((X-A-t[..., None]*d)/np.array([du, dv]), axis=-1).min(1); keep[i0:i0+512] = dd > 0.35
                    extra = extra[keep]
    for it in range(12):
        X = np.vstack([W, extra]) if len(extra) else W
        T, rm = cdt(X, segs)
        if not curved or s.k in (): break
        if len(T) == 0: break
        # refine interior edges whose chord leaves the surface
        E = np.sort(np.concatenate([T[:, [0,1]], T[:, [1,2]], T[:, [2,0]]]), axis=1); E, ct = np.unique(E, axis=0, return_counts=True); E = E[ct == 2]
        if not len(E): break
        Q = np.vstack([P3, back(extra)]) if len(extra) else P3
        mid = (X[E[:,0]]+X[E[:,1]])/2; ms = back(mid); dev = np.linalg.norm(ms-(Q[E[:,0]]+Q[E[:,1]])/2, axis=1)
        bad = dev > CHORD*2.2
        if not bad.any(): break
        add = mid[bad]
        # thin out : keep points that are mutually separated
        if len(add) > 1:
            sc = W.max(0)-W.min(0); sc[sc == 0] = 1; order = np.argsort(-dev[bad]); kept = []
            cell = {}
            for j in order:
                key = tuple(np.round(add[j]/(sc/400)).astype(int))
                if key in cell: continue
                cell[key] = 1; kept.append(j)
            add = add[kept]
        extra = np.vstack([extra, add]) if len(extra) else add
    Q = np.vstack([P3, back(extra)]) if len(extra) else P3
    T = rm[T] if len(T) else T
    N = s.normal(Q); 
    if not F.sense: N = -N
    # drop degenerate triangles and orient to the outward normal
    a, b_, c = Q[T[:,0]], Q[T[:,1]], Q[T[:,2]]; cr = np.cross(b_-a, c-a); ar = np.linalg.norm(cr, axis=1)/2
    ok = ar > 1e-9; T = T[ok]; cr = cr[ok]; ar = ar[ok]
    nm = N[T].sum(1); fl = np.einsum('ij,ij->i', cr, nm) < 0; T[fl] = T[fl][:, [0, 2, 1]]
    # apex of a cone : one vertex per triangle with the normal of that triangle
    if s.k == 'cone':
        l = f.loc(Q); ap = np.hypot(l[:,0], l[:,1]) < 1e-6
        if ap.any():
            Q = list(Q); N = list(N); T = T.copy()
            for t in range(len(T)):
                for k_ in range(3):
                    if ap[T[t, k_]] if T[t, k_] < len(ap) else False:
                        o = [T[t, (k_+1) % 3], T[t, (k_+2) % 3]]; n = np.array(N[o[0]])+np.array(N[o[1]]); Q.append(np.array(Q[T[t, k_]])); N.append(unit(n)); T[t, k_] = len(Q)-1
            Q = np.array(Q); N = np.array(N)
    used = np.unique(T); mp = -np.ones(len(Q), int); mp[used] = np.arange(len(used))
    F.area = ar.sum(); F.mesh = (Q[used], N[used], mp[T])
    if s.k in ('cyl', 'cone', 'tor') and len(T):
        u = np.concatenate(U); F.full = bool(u.max()-u.min() > TAU-1e-3)
    else: F.full = False
    return F

def mesh_solid(S):
    V = []; N = []; T = []; n = 0; k = 0
    for F in S.faces:
        tess_face(F); v, nn, t = F.mesh; V.append(v); N.append(nn); T.append(t+n); n += len(v); F.rng = (k, k+len(t)); k += len(t)
    return np.concatenate(V), np.concatenate(N), np.concatenate(T)

def volume(V, T):
    a, b, c = V[T[:,0]], V[T[:,1]], V[T[:,2]]; return float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum()/6)

def edge_class(S):
    """sharp / smooth / seam for every edge"""
    out = []
    for e in S.edges:
        fs = e.faces
        if len(fs) == 2 and fs[0] is fs[1]: out.append('seam'); continue
        if len(fs) < 2: out.append('open'); continue
        m = e.p[len(e.p)//2:len(e.p)//2+1] if len(e.p) > 2 else e.p.mean(0, keepdims=True)
        n = []
        for F in fs[:2]:
            q = F.surf.normal(m)[0]; n.append(q if F.sense else -q)
        c = float(np.clip(n[0]@n[1], -1, 1)); out.append('smooth' if c > math.cos(math.radians(3)) else 'sharp')
    return out

def check_watertight(V, T):
    q = np.round(V*2e4).astype(np.int64); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); t = inv[T]
    t = t[(t[:,0] != t[:,1]) & (t[:,1] != t[:,2]) & (t[:,0] != t[:,2])]
    E = np.concatenate([t[:, [0,1]], t[:, [1,2]], t[:, [2,0]]]); 
    from collections import Counter
    c = Counter(map(tuple, E.tolist())); bad = 0
    for (a, b), k in c.items():
        if c.get((b, a), 0) != k: bad += 1
    return bad
