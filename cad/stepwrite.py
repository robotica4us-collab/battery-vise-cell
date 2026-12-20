"""Sol -> exact boundary representation -> ISO 10303-21 (AP214) file.

Every face keeps the plane / cylinder / cone it was made from. Mesh points are pulled back onto those true surfaces first, so lines and
circles come out exact ; anything else (a cross hole in a cylinder, a chamfer through a bore) is a cubic spline held to 2e-6 mm.
"""
import math, numpy as np
from solidkit import *
from scipy.interpolate import make_interp_spline
TOL = 2e-6; KMIN = 12
def dist(q, P):
    """signed distance and normal of points to a surface"""
    P = np.atleast_2d(P); n = q.normal(P); return ((P-q.project(P))*n).sum(1), n
def same(a, b, sa, sb):
    """the same true surface, facing the same way"""
    if a.k != b.k: return False
    if a.k == 'plane': na = a.f.z*(1 if sa else -1); nb = b.f.z*(1 if sb else -1); return na@nb > 1-1e-10 and abs((b.f.o-a.f.o)@na) < 1.5e-4
    if sa != sb or abs(abs(a.f.z@b.f.z)-1) > 1e-10: return False
    d = b.f.o-a.f.o; off = np.linalg.norm(d-a.f.z*(d@a.f.z))
    if off > 1.5e-4: return False
    if a.k == 'cyl': return abs(a.R-b.R) < 1.5e-4
    if a.k == 'cone':
        s = np.sign(a.f.z@b.f.z); return abs(a.a-b.a*s) < 1e-7 and abs(a.R+(d@a.f.z)*math.tan(a.a)-b.R) < 1.5e-4
    return False
def merge(s):
    S = []; mp = []
    for q, k in s.S:
        for i, (q2, k2) in enumerate(S):
            if same(q2, q, k2, k): mp.append(i); break
        else: mp.append(len(S)); S.append((q, k))
    return Sol(s.V, s.T, np.array(mp, np.int32)[s.F], S)
def virtual(a, b, p):
    """two surfaces that only touch (a rounded corner running into a flat) : the plane through the line they share"""
    na = a.normal(p[None])[0]; nb = b.normal(p[None])[0]
    if abs(na@nb) < 1-2e-5: return None
    if a.k == 'plane' and b.k == 'plane': return None
    if 'tor' in (a.k, b.k):
        t, o = (a, b) if a.k == 'tor' else (b, a)
        if abs(abs(t.f.z@o.f.z)-1) > 1e-9: return None
        return Surf('cyl', t.f, t.R) if o.k == 'plane' else Surf('plane', t.f) if o.k == 'cyl' else None
    if a.k == 'plane': a, b, na = b, a, nb; nb = b.normal(p[None])[0]
    if b.k == 'plane':
        n = np.cross(a.f.z, b.f.z); l = np.linalg.norm(n)
        if l < 1e-6: return None
        return Surf('plane', Frame(a.f.o, n/l))
    d = b.f.o-a.f.o; d = d-a.f.z*(d@a.f.z); l = np.linalg.norm(d)
    if l < 1e-6 or abs(abs(a.f.z@b.f.z)-1) > 1e-9: return None
    return Surf('plane', Frame(a.f.o, np.cross(a.f.z, d/l)))
def solve(P, L, n=60):
    """move points onto all the surfaces in L at once (least squares Newton)"""
    P = np.array(np.atleast_2d(P), float); L = list(L); V = []
    for i in range(len(L)):
        for j in range(i):
            v = virtual(L[j], L[i], P[len(P)//2])
            if v is not None: V.append(v)
    L = L+V
    for _ in range(n):
        F = []; J = []
        for q in L: f, g = dist(q, P); F.append(f); J.append(g)
        F = np.stack(F, 1); J = np.stack(J, 1); st = np.einsum('ijk,ik->ij', np.linalg.pinv(J, rcond=1e-5), F); P = P-st
        if np.abs(F).max() < 1e-11: break
    return P
class Brep: pass
def brep(s, name=''):
    s = merge(s); lab, face, _ = regions(s); T = s.T; V = s.V; nr = len(face); half = {}
    for t, r in zip(T.tolist(), lab.tolist()):
        for k in range(3): half[(t[k], t[(k+1) % 3])] = r
    nxt = {}                                                    # half edge -> next half edge inside its triangle
    for t in T.tolist():
        for k in range(3): nxt[(t[k], t[(k+1) % 3])] = (t[(k+1) % 3], t[(k+2) % 3])
    bd = {e: r for e, r in half.items() if half[(e[1], e[0])] != r}; at = {}
    for a, b in bd: at.setdefault(a, set()).add(b); at.setdefault(b, set()).add(a)
    corner = {v for v, w in at.items() if len(w) != 2}
    def follow(e):
        """next boundary half edge of the same face"""
        f = nxt[e]
        while f not in bd: f = nxt[(f[1], f[0])]
        return f
    # ---- chains between corners, left face first
    chains = []; used = {}
    def trace(e):
        path = [e[0], e[1]]; r = bd[e]; o = bd[(e[1], e[0])]; used[e] = len(chains); used[(e[1], e[0])] = len(chains)
        while path[-1] not in corner and path[-1] != path[0]: e = follow(e); assert bd[e] == r; path.append(e[1]); used[e] = len(chains); used[(e[1], e[0])] = len(chains)
        chains.append(dict(v=path, l=r, r=o))
    for e in bd:
        if e not in used and e[0] in corner: trace(e)
    for e in bd:
        if e not in used: trace(e)
    sf = lambda r: s.S[face[r]]
    # ---- exact corner points
    rv = {}
    for e, r in bd.items(): rv.setdefault(e[0], set()).add(r); rv.setdefault(e[1], set()).add(r)
    X = {v: solve(V[v], [sf(r)[0] for r in rv[v]])[0] for v in corner}; mv = max([np.linalg.norm(X[v]-V[v]) for v in corner] or [0])
    for c in chains:
        P = V[c['v']]; n = len(P)-1; k = max(1, math.ceil(KMIN/n)); Q = np.concatenate([P[i]+(P[i+1]-P[i])*np.arange(k)[:, None]/k for i in range(n)]+[P[-1:]]); pair = [sf(c['l'])[0], sf(c['r'])[0]]; Q = solve(Q, pair); c['closed'] = c['v'][0] == c['v'][-1]; c['k'] = k
        if c['v'][0] in X: Q[0] = X[c['v'][0]]
        if c['v'][-1] in X: Q[-1] = X[c['v'][-1]]
        if c['closed'] and c['v'][0] not in X: Q[-1] = Q[0]
        c['p'] = Q; c['pair'] = pair; c['cut'] = []
    # ---- loops of every face : [(chain, forward)]
    start = {}
    for i, c in enumerate(chains): start[(c['v'][0], c['v'][1])] = (i, True); start[(c['v'][-1], c['v'][-2])] = (i, False)
    loops = [[] for _ in range(nr)]; seen = set()
    for e in bd:
        if e in seen: continue
        L = []; f = e
        while f not in seen:
            seen.add(f)
            if f in start and chains[start[f][0]]['l' if start[f][1] else 'r'] == bd[f]: L.append(start[f])
            f = follow(f)
        loops[bd[e]].append(L)
    # ---- seams : faces that run all the way round an axis
    seam = {}
    def pts(L): return np.concatenate([(chains[i]['p'] if fw else chains[i]['p'][::-1])[:-1] for i, fw in L])
    for r in range(nr):
        q = sf(r)[0]
        if q.k == 'plane': continue
        W = []
        for L in loops[r]:
            l = q.f.loc(pts(L)); a = np.arctan2(l[:,1], l[:,0]); d = np.diff(np.r_[a, a[:1]]); d = (d+math.pi) % TAU-math.pi; W.append(int(round(d.sum()/TAU)))
        ring = [i for i, w in enumerate(W) if w]
        if not ring: continue
        assert len(ring) == 2 and sum(W) == 0, (name, r, q.k, W)
        ref = np.array([.0, .0, 1.]) if abs(q.f.z[2]) < .9 else np.array([1., 0, 0]); th0 = math.atan2(ref@q.f.y, ref@q.f.x)
        for k in range(120):
            th = th0+(k+1)//2*(1 if k % 2 else -1)*math.radians(7.3); ok = True; hit = []
            for i, L in enumerate(loops[r]):
                n = 0
                for ci, fw in L:
                    p = chains[ci]['p']; l = q.f.loc(p); a = (np.arctan2(l[:,1], l[:,0])-th+math.pi) % TAU-math.pi; x = np.where((a[:-1]*a[1:] <= 0) & (abs(a[:-1]-a[1:]) < 2))[0]
                    for j in x:
                        if a[j+1] == 0 and j+2 < len(a): continue
                        n += 1; hit.append((i, ci, j, a[j]/(a[j]-a[j+1]) if a[j] != a[j+1] else 0))
                if n != (1 if i in ring else 0): ok = False; break
            if ok: break
        assert ok, (name, 'no room for a seam', r)
        u = math.cos(th)*q.f.x+math.sin(th)*q.f.y; hp = Surf('plane', Frame(q.f.o, np.cross(q.f.z, u))); g = {}
        for i, ci, j, t in hit:
            c = chains[ci]; p = solve(c['p'][j]*(1-t)+c['p'][j+1]*t, c['pair']+[hp])[0]
            if not c['closed'] or c['v'][0] in X:
                for e_ in (0, -1):
                    if np.linalg.norm(p-c['p'][e_]) < 1e-4: p = c['p'][e_]
            for jj, pp in c['cut']:
                if np.linalg.norm(pp-p) < 1e-4: p = pp
            c['cut'].append((j+t, p)); g[i] = p
        seam[r] = (ring, g, u)
    # ---- split chains where seams land, give every piece a curve
    vs = []; vid = {}
    def vert(p):
        k = tuple(np.round(p, 7))
        if k not in vid: vid[k] = len(vs); vs.append(p)
        return vid[k]
    edges = []
    for c in chains:
        cuts = []
        for t, p in sorted(c['cut'], key=lambda q: q[0]):
            if any(np.array_equal(p, pp) for _, pp in cuts): continue
            if (not c['closed'] or c['v'][0] in X) and (np.array_equal(p, c['p'][0]) or np.array_equal(p, c['p'][-1])): continue
            cuts.append((t, p))
        P = c['p']; n = len(P)-1
        if c['closed'] and c['v'][0] not in X and cuts:                         # a plain closed curve : start it at the first seam
            t0, p0 = cuts[0]; j = int(math.floor(t0)); body = np.concatenate([P[j+1:-1], P[:j+1]]); P = np.vstack([p0, body, p0]); new = []
            for t, p in cuts[1:]: new.append((t-j-1+1+(0 if t > j else 0), p))
            cuts = new; n = len(P)-1
        pcs = []; last = [P[0]]; i = 1; cu = list(cuts)
        while i <= n:
            if cu and cu[0][0] <= i: t, p = cu.pop(0); last.append(p); pcs.append(np.array(last)); last = [p]; continue
            last.append(P[i]); i += 1
        pcs.append(np.array(last)); c['e'] = []
        for Q in pcs:
            keep = [0]
            for j in range(1, len(Q)-1):
                if np.linalg.norm(Q[j]-Q[keep[-1]]) > 1e-5 and np.linalg.norm(Q[j]-Q[-1]) > 1e-5: keep.append(j)
            Q = Q[keep+[len(Q)-1]]; c['e'].append(len(edges)); edges.append(dict(p=Q, cv=curve(Q, c['pair']), a=vert(Q[0]), b=vert(Q[-1])))
    B_ = Brep(); B_.V = np.array(vs); B_.E = edges; B_.F = []; B_.moved = mv
    for r in range(nr):
        q, sense = sf(r); LL = []
        def ex(L):
            o = []
            for i, fw in L: e = chains[i]['e']; o += [(k, True) for k in e] if fw else [(k, False) for k in e[::-1]]
            return o
        if r in seam:
            ring, g, u = seam[r]; a, b = ring; A, C = ex(loops[r][a]), ex(loops[r][b]); va, vb = vert(g[a]), vert(g[b])
            def turn_to(L, v):
                for i, (k, fw) in enumerate(L):
                    if (edges[k]['a'] if fw else edges[k]['b']) == v: return L[i:]+L[:i]
                raise AssertionError((name, 'seam vertex not on loop'))
            A = turn_to(A, va); C = turn_to(C, vb); k = len(edges); sp = np.array([g[a], g[b]]); cv = ('line',)
            if q.k in ('tor', 'sph'):                               # the seam of a rounded face is an arc
                o = q.f.o+(u*q.R if q.k == 'tor' else 0); R = q.r if q.k == 'tor' else q.R; z = np.cross(sp[0]-o, sp[1]-o); z /= np.linalg.norm(z); x = (sp[0]-o)/R; y = np.cross(z, x); t = np.linspace(0, math.atan2((sp[1]-o)@y, (sp[1]-o)@x), 9); sp = np.vstack([sp[:1], (o+R*(np.cos(t)[:, None]*x+np.sin(t)[:, None]*y))[1:-1], sp[1:]]); cv = ('circle', o, z, R)
            edges.append(dict(p=sp, cv=cv, a=va, b=vb)); LL = [A+[(k, True)]+C+[(k, False)]]+[ex(L) for i, L in enumerate(loops[r]) if i not in ring]; x = u
        else:
            LL = [ex(L) for L in loops[r]]; x = None
            if q.k == 'plane':
                ar = []
                for L in loops[r]: w = q.f.loc(pts(L))[:, :2]; ar.append(abs(np.sum(w[:,0]*np.roll(w[:,1],-1)-np.roll(w[:,0],-1)*w[:,1])))
                o = int(np.argmax(ar))
            else:
                P = np.concatenate([pts(L) for L in loops[r]]); l = q.f.loc(P); a = np.sort(np.arctan2(l[:,1], l[:,0])); gp = np.diff(np.r_[a, a[0]+TAU]); j = int(gp.argmax()); th = a[j]+gp[j]/2; x = math.cos(th)*q.f.x+math.sin(th)*q.f.y
                ar = [np.ptp(q.f.loc(pts(L))[:,2]) for L in loops[r]]; o = int(np.argmax(ar))
            LL = [LL[o]]+LL[:o]+LL[o+1:]
        f = Frame(q.f.o, q.f.z, x if x is not None else q.f.x); al = q.a
        if q.k == 'cone' and al < 0: f = Frame(q.f.o, -q.f.z, x if x is not None else q.f.x); al = -al
        B_.F.append(dict(k=q.k, f=f, R=q.R, r=q.r, a=al, sense=sense, loops=LL, q=q))
    check(B_, name); return B_
def curve(Q, pair):
    p0, p1 = Q[0], Q[-1]; d = p1-p0; l = np.linalg.norm(d)
    if l > 1e-9:
        u = d/l; off = np.linalg.norm((Q-p0)-np.outer((Q-p0)@u, u), axis=1).max()
        if off < 2e-7 or len(Q) < 3: return ('line',)
    i, j = (len(Q)//3, 2*len(Q)//3) if l < 1e-9 else (len(Q)//2, len(Q)-1); a, b, c = Q[0], Q[i], Q[j]; ab, ac = b-a, c-a; n = np.cross(ab, ac); nn = n@n
    if nn > 1e-18:
        o = a+(np.cross(n, ab)*(ac@ac)+np.cross(ac, n)*(ab@ab))/(2*nn); R = np.linalg.norm(a-o); z = n/math.sqrt(nn); e = max(np.abs(np.linalg.norm(Q-o, axis=1)-R).max(), np.abs((Q-o)@z).max())
        if e < 4e-7:
            for q in pair:                                          # put the center exactly on the axis it belongs to
                if q.k != 'plane' and abs(abs(q.f.z@z)-1) < 1e-9: w = q.f.o+q.f.z*((o-q.f.o)@q.f.z); z = q.f.z*np.sign(q.f.z@z); o = w if np.linalg.norm(w-o) < 1e-5 else o; R = q.R if q.k == 'cyl' and abs(R-q.R) < 1e-6 else R; break
            if l < 1e-9 or True:                                    # direction of travel = counter-clockwise about z
                m = Q[1]-Q[0]; z = z if np.cross(z, Q[0]-o)@m > 0 else -z
            return ('circle', o, z, R)
    # anything else : spline through exact points, refined until it stays on both surfaces
    P = Q.copy(); dirs = lambda p, w: (lambda t: t/np.linalg.norm(t)*np.sign(t@w))(np.cross(pair[0].normal(p[None])[0], pair[1].normal(p[None])[0]))
    for _ in range(8):
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        try: T0, T1 = dirs(P[0], P[1]-P[0]), dirs(P[-1], P[-1]-P[-2]); ok = np.isfinite(T0).all() and np.isfinite(T1).all()
        except Exception: ok = False
        sp = make_interp_spline(t, P, 3, bc_type=([(1, T0)], [(1, T1)]) if ok and len(P) > 2 else None); m = (t[1:]+t[:-1])/2; y = sp(m); er = max(abs(dist(q, y)[0]).max() for q in pair)
        if er < TOL: break
        P2 = solve(y, pair); P = np.insert(P, np.arange(1, len(P)), P2, axis=0)
    return ('bs', sp.t, sp.c, er)
def sample(e, n=9):
    """points along the written curve, for checking"""
    p = e['p']; c = e['cv']
    if c[0] == 'line': return p[0]+(p[-1]-p[0])*np.linspace(0, 1, n)[:, None]
    if c[0] == 'circle':
        _, o, z, R = c; x = (p[0]-o)/np.linalg.norm(p[0]-o); y = np.cross(z, x); d = p[-1]-o; a = math.atan2(d@y, d@x) % TAU; a = TAU if e['a'] == e['b'] or a < 1e-9 else a; t = np.linspace(0, a, n); return o+R*(np.cos(t)[:, None]*x+np.sin(t)[:, None]*y)
    from scipy.interpolate import BSpline
    return BSpline(c[1], c[2], 3)(np.linspace(c[1][0], c[1][-1], n))
def check(b, name):
    """every edge used once each way, loops closed, curves on their faces, Euler number sane"""
    use = {}; worst = 0
    for f in b.F:
        for L in f['loops']:
            for i, (k, fw) in enumerate(L):
                use.setdefault(k, []).append(fw); e = b.E[k]; g = b.E[L[(i+1) % len(L)][0]]; fg = L[(i+1) % len(L)][1]; assert (e['b'] if fw else e['a']) == (g['a'] if fg else g['b']), (name, 'loop open'); worst = max(worst, abs(dist(f['q'], sample(e, 17))[0]).max())
    assert all(sorted(u) == [False, True] for u in use.values()) and len(use) == len(b.E), (name, 'edge use')
    for e in b.E: w = sample(e, 5); worst = max(worst, np.linalg.norm(w[0]-b.V[e['a']]), np.linalg.norm(w[-1]-b.V[e['b']]))
    nl = sum(len(f['loops']) for f in b.F); chi = len(b.V)-len(b.E)+2*len(b.F)-nl; assert chi % 2 == 0, (name, 'Euler', chi); b.genus = 1-chi//2; b.worst = worst; b.short = min(np.linalg.norm(np.diff(e['p'], axis=0), axis=1).sum() for e in b.E); b.kinds = {k: sum(1 for e in b.E if e['cv'][0] == k) for k in ('line', 'circle', 'bs')}
# ---------------------------------------------------------------- the file
def num(x):
    x = 0.0 if abs(x) < 5e-13 else float(x); t = ('%.10f' % x).rstrip('0'); return '0.' if t in ('-0.', '0.') else t
class Step:
    def __init__(s, title): s.L = []; s.title = title; s.root = None; s.styles = []
    def w(s, t): s.L.append(t); return '#%d' % len(s.L)
    def pt(s, p): return s.w("CARTESIAN_POINT('',(%s))" % ','.join(num(v) for v in p))
    def dr(s, d): d = np.asarray(d, float); d = d/np.linalg.norm(d); return s.w("DIRECTION('',(%s))" % ','.join(num(v) for v in d))
    def ax(s, o, z, x): z = np.asarray(z, float); x = np.asarray(x, float); x = x-z*(x@z); return s.w("AXIS2_PLACEMENT_3D('',%s,%s,%s)" % (s.pt(o), s.dr(z), s.dr(x)))
    def head(s):
        s.app = s.w("APPLICATION_CONTEXT('core data for automotive mechanical design processes')"); s.w("APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,%s)" % s.app); s.pc = s.w("PRODUCT_CONTEXT('',%s,'mechanical')" % s.app); s.dc = s.w("PRODUCT_DEFINITION_CONTEXT('part definition',%s,'design')" % s.app)
        mm = s.w("( LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.) )"); ra = s.w("( NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.) )"); sr = s.w("( NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT() )"); un = s.w("UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-05),%s,'distance_accuracy_value','confusion accuracy')" % mm)
        s.ctx = s.w("( GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((%s)) GLOBAL_UNIT_ASSIGNED_CONTEXT((%s,%s,%s)) REPRESENTATION_CONTEXT('Context #1','3D Context with UNIT and UNCERTAINTY') )" % (un, mm, ra, sr))
    def product(s, nm):
        p = s.w("PRODUCT('%s','%s','',(%s))" % (nm, nm, s.pc)); s.w("PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,(%s))" % p); f = s.w("PRODUCT_DEFINITION_FORMATION('','',%s)" % p); d = s.w("PRODUCT_DEFINITION('design','',%s,%s)" % (f, s.dc)); return d, s.w("PRODUCT_DEFINITION_SHAPE('','',%s)" % d)
    def solid(s, b, nm):
        V = [s.w("VERTEX_POINT('',%s)" % s.pt(p)) for p in b.V]; E = []
        for e in b.E:
            c = e['cv']; p = e['p']
            if c[0] == 'line': d = p[-1]-p[0]; g = s.w("LINE('',%s,%s)" % (s.pt(p[0]), s.w("VECTOR('',%s,1.)" % s.dr(d))))
            elif c[0] == 'circle': g = s.w("CIRCLE('',%s,%s)" % (s.ax(c[1], c[2], p[0]-c[1]), num(c[3])))
            else:
                t, m = np.unique(c[1], return_counts=True); cl = '.T.' if e['a'] == e['b'] else '.F.'; g = s.w("B_SPLINE_CURVE_WITH_KNOTS('',3,(%s),.UNSPECIFIED.,%s,.F.,(%s),(%s),.UNSPECIFIED.)" % (','.join(s.pt(q) for q in c[2]), cl, ','.join(str(k) for k in m), ','.join(num(x) for x in t)))
            E.append(s.w("EDGE_CURVE('',%s,%s,%s,.T.)" % (V[e['a']], V[e['b']], g)))
        F = []
        for f in b.F:
            a = s.ax(f['f'].o, f['f'].z, f['f'].x); g = {'plane': lambda: "PLANE('',%s)" % a, 'cyl': lambda: "CYLINDRICAL_SURFACE('',%s,%s)" % (a, num(f['R'])), 'cone': lambda: "CONICAL_SURFACE('',%s,%s,%s)" % (a, num(f['R']), num(f['a'])), 'tor': lambda: "TOROIDAL_SURFACE('',%s,%s,%s)" % (a, num(f['R']), num(f['r'])), 'sph': lambda: "SPHERICAL_SURFACE('',%s,%s)" % (a, num(f['R']))}[f['k']](); g = s.w(g); bs = []
            for i, L in enumerate(f['loops']): lp = s.w("EDGE_LOOP('',(%s))" % ','.join(s.w("ORIENTED_EDGE('',*,*,%s,%s)" % (E[k], '.T.' if fw else '.F.')) for k, fw in L)); bs.append(s.w("%s('',%s,.T.)" % ('FACE_OUTER_BOUND' if i == 0 else 'FACE_BOUND', lp)))
            F.append(s.w("ADVANCED_FACE('',(%s),%s,%s)" % (','.join(bs), g, '.T.' if f['sense'] else '.F.')))
        return s.w("MANIFOLD_SOLID_BREP('%s',%s)" % (nm, s.w("CLOSED_SHELL('',(%s))" % ','.join(F))))
    def part(s, nm, bs, rgb=None):
        """one named product holding one or more solids"""
        d, sh = s.product(nm); o = s.ax((0,0,0), (0,0,1), (1,0,0)); sol_ = [s.solid(b, nm) for b in bs]; r = s.w("ADVANCED_BREP_SHAPE_REPRESENTATION('',(%s),%s)" % (','.join([o]+sol_), s.ctx)); s.w("SHAPE_DEFINITION_REPRESENTATION(%s,%s)" % (sh, r))
        if rgb:
            for q in sol_: c = s.w("COLOUR_RGB('',%s,%s,%s)" % tuple(num(v) for v in rgb)); a = s.w("FILL_AREA_STYLE('',(%s))" % s.w("FILL_AREA_STYLE_COLOUR('',%s)" % c)); u = s.w("SURFACE_STYLE_USAGE(.BOTH.,%s)" % s.w("SURFACE_SIDE_STYLE('',(%s))" % s.w("SURFACE_STYLE_FILL_AREA(%s)" % a))); s.styles.append(s.w("STYLED_ITEM('color',(%s),%s)" % (s.w("PRESENTATION_STYLE_ASSIGNMENT((%s))" % u), q)))
        return d, r, o
    def assembly(s, nm, kids):
        d, sh = s.product(nm); o = s.ax((0,0,0), (0,0,1), (1,0,0)); at = [s.ax((0,0,0), (0,0,1), (1,0,0)) for _ in kids]; r = s.w("SHAPE_REPRESENTATION('',(%s),%s)" % (','.join([o]+at), s.ctx)); s.w("SHAPE_DEFINITION_REPRESENTATION(%s,%s)" % (sh, r))
        for i, ((n, (kd, kr, ko)), a) in enumerate(zip(kids, at)):
            t = s.w("ITEM_DEFINED_TRANSFORMATION('','',%s,%s)" % (ko, a)); rr = s.w("( REPRESENTATION_RELATIONSHIP('','',%s,%s) REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION(%s) SHAPE_REPRESENTATION_RELATIONSHIP() )" % (kr, r, t)); u = s.w("NEXT_ASSEMBLY_USAGE_OCCURRENCE('%d','%s','',%s,%s,$)" % (i+1, n, d, kd)); p = s.w("PRODUCT_DEFINITION_SHAPE('Placement','Placement of an item',%s)" % u); s.w("CONTEXT_DEPENDENT_SHAPE_REPRESENTATION(%s,%s)" % (rr, p))
    def save(s, path, date='2026-12-18T21:30:00'):
        if s.styles: s.w("MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',(%s),%s)" % (','.join(s.styles), s.ctx))
        with open(path, 'w') as f:
            f.write("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('%s'),'2;1');\nFILE_NAME('%s','%s',('Claude'),(''),'vise drive step writer','','');\nFILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n" % (s.title, path.split('/')[-1], date)); f.write(''.join('#%d = %s;\n' % (i+1, t) for i, t in enumerate(s.L))); f.write('ENDSEC;\nEND-ISO-10303-21;\n')
