"""Solids with real booleans. Triangles carry the id of the true surface they came from, so normals, radii and edges stay exact."""
import sys, os, math, ctypes, numpy as np
from brep import *; from build import *
import build as _b
_l = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'libbool.so')); PTR = ctypes.c_void_p
_l.mb_run.argtypes = [ctypes.c_int, PTR, ctypes.c_int, PTR, PTR, ctypes.c_int, PTR, ctypes.c_int, PTR, PTR, ctypes.c_int, ctypes.c_double, PTR, PTR]; _l.mb_get.argtypes = [PTR, PTR, PTR]
GR = 1048576.0
class Sol:
    def __init__(s, V, T, F, S): s.V = V; s.T = T; s.F = F; s.S = S
    def vol(s): return volume(s.V, s.T) if len(s.T) else 0.0
    def box(s): return s.V.min(0), s.V.max(0)
    def open(s): return check_watertight(s.V, s.T)
    def moved(s, d): d = np.asarray(d, float); return Sol(s.V+d, s.T, s.F, [(shift(q, d), k) for q, k in s.S])
def shift(q, d): f = Frame(q.f.o+d, q.f.z, q.f.x); return Surf(q.k, f, q.R, q.r, q.a)
def weld(V, T):
    q = np.round(V*GR).astype(np.int64); u, inv = np.unique(q, axis=0, return_inverse=True); T = inv.ravel()[T]
    ok = (T[:,0] != T[:,1]) & (T[:,1] != T[:,2]) & (T[:,0] != T[:,2]); return u/GR, T, ok
def sol(S):
    """builder / STEP solid -> Sol"""
    V, N, T = mesh_solid(S); F = np.zeros(len(T), np.int32)
    for i, f in enumerate(S.faces): F[f.rng[0]:f.rng[1]] = i
    V, T, ok = weld(V, T); return Sol(V, T[ok], F[ok], [(f.surf, bool(f.sense)) for f in S.faces])
def _op(A, B, op, tol=2e-5):
    a = [np.ascontiguousarray(A.V, np.float64), np.ascontiguousarray(A.T, np.int32), np.ascontiguousarray(A.F, np.int32)]; b = [np.ascontiguousarray(B.V, np.float64), np.ascontiguousarray(B.T, np.int32), np.ascontiguousarray(B.F+len(A.S), np.int32)]
    nv, nt = ctypes.c_int(), ctypes.c_int(); r = _l.mb_run(len(a[0]), a[0].ctypes.data, len(a[1]), a[1].ctypes.data, a[2].ctypes.data, len(b[0]), b[0].ctypes.data, len(b[1]), b[1].ctypes.data, b[2].ctypes.data, op, tol, ctypes.byref(nv), ctypes.byref(nt))
    if r: raise RuntimeError('boolean failed')
    V = np.zeros((nv.value, 3)); T = np.zeros((nt.value, 3), np.int32); F = np.zeros(nt.value, np.int32); _l.mb_get(V.ctypes.data, T.ctypes.data, F.ctypes.data)
    fl = (F >> 30) & 1; F = F & ((1 << 30)-1); use = np.unique(F); mp = np.zeros((use.max()+1) if len(use) else 1, np.int32); mp[use] = np.arange(len(use)); al = A.S+[(q, (not k) if op == 1 else k) for q, k in B.S]; return Sol(V, T, mp[F], [al[i] for i in use])
NUDGED = []
def _safe(A, B, op, parts=None):
    """the same cut, but if the numbers fall on an awkward coincidence : one tool at a time, then with the tool moved by a few microns at most"""
    D = ((0,0,0), (1.1,.7,.9), (-.8,1.3,.6), (1.7,-1.1,1.2), (-2.3,-1.9,1.6), (31,22,-27), (-43,27,35), (52,-61,44))
    for k, d in enumerate(D):
        if k == 1 and parts and len(parts) > 1:
            for q in parts: A = _safe(A, q, op)
            return A
        try: r = _op(A, B.moved(np.array(d)*1e-4) if k else B, op)
        except RuntimeError: continue
        if not len(r.T) or r.open() == 0:
            if k: NUDGED.append((op, k))
            return r
    raise RuntimeError('boolean failed')
def join(L):
    """several separate solids as one body (they must not touch)"""
    V = []; T = []; F = []; S = []; n = 0
    for q in L: V.append(q.V); T.append(q.T+n); F.append(q.F+len(S)); S += q.S; n += len(q.V)
    return Sol(np.concatenate(V), np.concatenate(T), np.concatenate(F), S)
def groups(L, gap=.002, raw=False):
    """batches of cutters whose boxes do not overlap, so each batch is one clean cut"""
    out = []
    for q in L:
        lo, hi = q.box()
        for g in out:
            if all((lo > h2+gap).any() or (hi < l2-gap).any() for _, l2, h2 in g): g.append((q, lo, hi)); break
        else: out.append([(q, lo, hi)])
    return [[x[0] for x in g] for g in out] if raw else [join([x[0] for x in g]) for g in out]
def flat(L):
    for q in L:
        if isinstance(q, (list, tuple)): yield from flat(q)
        elif q is not None: yield q
def cut(a, *b):
    for g in groups(list(flat(b)), raw=True): a = _safe(a, join(g), 1, g)
    return a
def fuse(a, *b):
    for g in groups(list(flat(b)), raw=True): a = _safe(a, join(g), 0, g)
    return a
def common(a, b): return _op(a, b, 2)
def overlap(a, b):
    la, ha = a.box(); lb, hb = b.box()
    if (la >= hb).any() or (lb >= ha).any(): return 0.0
    q = _op(a, b, 2, 0); return abs(volume(q.V, q.T)) if len(q.T) else 0.0
def clean(s, eps=4e-4):
    """takes out what is left where two shapes shared a face : flats that carry on become one face, edges and slivers thinner than eps mm close up"""
    from stepwrite import merge
    v0 = s.vol(); s = merge(s); V = s.V.copy(); T = [tuple(t) for t in s.T.tolist()]; F = s.F.tolist()
    for _ in range(40):
        T_ = np.array(T); E = np.sort(np.concatenate([T_[:, [0,1]], T_[:, [1,2]], T_[:, [2,0]]]), axis=1); E = np.unique(E, axis=0); short = E[np.linalg.norm(V[E[:,0]]-V[E[:,1]], axis=1) < eps]; done = True
        if len(short):                                          # edges with no length : both ends become one point
            up = np.arange(len(V))
            def top(i):
                while up[i] != i: up[i] = up[up[i]]; i = up[i]
                return i
            for a, b in short: a, b = top(a), top(b); up[max(a, b)] = min(a, b)
            mp = np.array([top(i) for i in range(len(V))]); K = [(tuple(int(mp[i]) for i in t), f) for t, f in zip(T, F)]; K = [(t, f) for t, f in K if len(set(t)) == 3]; pair = {}
            for i, (t, f) in enumerate(K): pair.setdefault(tuple(sorted(t)), []).append(i)
            gone = {i for q in pair.values() if len(q) == 2 for i in q}; T = [t for i, (t, f) in enumerate(K) if i not in gone]; F = [f for i, (t, f) in enumerate(K) if i not in gone]; done = False
        own = {(t[k], t[(k+1) % 3]): i for i, t in enumerate(T) for k in range(3)}; used = set()
        for i, t in enumerate(T):                               # triangles with no height : turn the long side over, so the point in its middle sits in the neighbor's edge
            p = V[list(t)]; l = [np.linalg.norm(p[(k+1) % 3]-p[k]) for k in range(3)]; k = int(np.argmax(l))
            if np.linalg.norm(np.cross(p[1]-p[0], p[2]-p[0]))/l[k] >= eps: continue
            a, b, c = t[k], t[(k+1) % 3], t[(k+2) % 3]; j = own.get((b, a))
            if j is None or i in used or j in used: continue
            d = [q for q in T[j] if q not in (a, b)][0]
            if d == c: continue
            T[i], T[j] = (a, d, c), (d, b, c); F[i] = F[j]; used |= {i, j}; done = False
        if done: break
    u, inv = np.unique(np.array(T), return_inverse=True); r = Sol(V[u], inv.reshape(-1, 3).astype(np.int32), np.array(F, np.int32), s.S); use = np.unique(r.F); mp = np.zeros(use.max()+1, np.int32); mp[use] = np.arange(len(use)); r.F = mp[r.F]; r.S = [s.S[i] for i in use]
    if r.open() or abs(r.vol()/v0-1) > 1e-6: raise RuntimeError('clean : open %s, volume %.8f' % (r.open(), r.vol()/v0-1))
    return r
# ---------------------------------------------------------------- to the viewer's records
def regions(s):
    """split every face into connected patches. returns region id per triangle and the face of each region"""
    T, F = s.T, s.F; m = len(T); E = np.sort(np.concatenate([T[:, [0,1]], T[:, [1,2]], T[:, [2,0]]]), axis=1); own = np.tile(np.arange(m), 3); o = np.lexsort((E[:,1], E[:,0])); E = E[o]; own = own[o]
    same = (E[1:] == E[:-1]).all(1); a = own[:-1][same]; b = own[1:][same]; k = F[a] == F[b]; p = np.arange(m)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, lab = connected_components(coo_matrix((np.ones(k.sum()), (a[k], b[k])), shape=(m, m)), directed=False); face = np.zeros(lab.max()+1, int); face[lab] = F; return lab, face, (a, b, E[:-1][same])
class RF: pass
def render(s):
    """-> V, N, T, faces (surf, sense, rng, mesh, full), strips [(sharp, pts)]"""
    lab, face, (ta, tb, E) = regions(s); V = []; N = []; T = []; fs = []; n = k = 0; order = np.argsort(lab, kind='stable'); st = np.searchsorted(lab[order], np.arange(len(face)+1))
    for r in range(len(face)):
        t = s.T[order[st[r]:st[r+1]]]; u, inv = np.unique(t, return_inverse=True); P = s.V[u]; sf, sense = s.S[face[r]]; nn = sf.normal(P)*(1 if sense else -1); t = inv.reshape(-1, 3).astype(int)
        if sf.k == 'cone':
            l = sf.f.loc(P); ap = np.where(np.hypot(l[:,0], l[:,1]) < 1e-5)[0]
            if len(ap):
                P = list(P); nn = list(nn)
                for i in range(len(t)):
                    for c in range(3):
                        if t[i, c] in ap: q = np.array(nn[t[i, (c+1) % 3]])+np.array(nn[t[i, (c+2) % 3]]); P.append(P[t[i, c]]); nn.append(q/np.linalg.norm(q)); t[i, c] = len(P)-1
                P = np.array(P); nn = np.array(nn); u = np.unique(t); mp = np.zeros(len(P), int); mp[u] = np.arange(len(u)); P = P[u]; nn = nn[u]; t = mp[t]
        f = RF(); f.surf = sf; f.sense = sense; f.rng = (k, k+len(t)); f.mesh = (P, nn, t); f.full = False
        if sf.k in ('cyl', 'cone', 'tor'):
            l = sf.f.loc(P); rho = np.hypot(l[:,0], l[:,1]); a = np.sort(np.arctan2(l[:,1], l[:,0])[rho > 1e-6])
            if len(a) > 2: f.full = bool(max(np.diff(a).max(), TAU-(a[-1]-a[0])) < .5)
        fs.append(f); V.append(P); N.append(nn); T.append(t+n); n += len(P); k += len(t)
    # edges between different patches
    d = lab[ta] != lab[tb]; ta, tb, E = ta[d], tb[d], E[d]; pr = np.sort(np.c_[lab[ta], lab[tb]], axis=1); by = {}
    for (a, b), e in zip(map(tuple, pr), E): by.setdefault((a, b), []).append((int(e[0]), int(e[1])))
    strips = []
    for (a, b), L in by.items():
        ad = {}
        for x, y in L: ad.setdefault(x, []).append(y); ad.setdefault(y, []).append(x)
        done = set(); ends = [v for v, w in ad.items() if len(w) != 2]; seeds = ends+[v for v in ad if len(ad[v]) == 2]
        for v0 in seeds:
            for w in ad[v0]:
                if (min(v0, w), max(v0, w)) in done: continue
                path = [v0, w]; done.add((min(v0, w), max(v0, w)))
                while len(ad[path[-1]]) == 2:
                    x = [q for q in ad[path[-1]] if (min(q, path[-1]), max(q, path[-1])) not in done]
                    if not x: break
                    done.add((min(x[0], path[-1]), max(x[0], path[-1]))); path.append(x[0])
                p = s.V[path]; m = p[len(p)//2:len(p)//2+1] if len(p) > 2 else p.mean(0, keepdims=True); n1 = fs[a].surf.normal(m)[0]*(1 if fs[a].sense else -1); n2 = fs[b].surf.normal(m)[0]*(1 if fs[b].sense else -1); strips.append((float(n1@n2) < math.cos(math.radians(8)), p))
    return np.concatenate(V), np.concatenate(N), np.concatenate(T), fs, strips
# ---------------------------------------------------------------- primitives
def axf(p, d, x=None):
    d = unit(d); x = x if x is not None else ((1,0,0) if abs(d[0]) < .9 else (0,1,0)); return Frame(p, d, x)
def cyl(p, d, r, h): b = B(axf(p, d)); b.lathe([(0,0), (r,0), (r,h), (0,h)]); return sol(b.solid())
def cone(p, d, r0, r1, h): b = B(axf(p, d)); b.lathe([(0,0), (r0,0)]+([(r1,h), (0,h)] if r1 > 1e-9 else [(0,h)])); return sol(b.solid())
def lathe(p, d, prof, x=None): b = B(axf(p, d, x)); b.lathe(prof); return sol(b.solid())
def prism(p, d, x, loops, h): b = B(axf(p, d, x)); b.prism(loops, 0, h); return sol(b.solid())
if __name__ == '__main__':
    import time; rng = np.random.default_rng(3); bad = 0; t0 = time.time(); n = 0
    def rnd():
        k = rng.integers(4); p = rng.uniform(-8, 8, 3); d = rng.normal(size=3)
        if rng.random() < .5: d = np.eye(3)[rng.integers(3)]*rng.choice([-1, 1])
        if k == 0: return cyl(p, d, rng.uniform(1, 9), rng.uniform(2, 25))
        if k == 1: return cone(p, d, rng.uniform(2, 9), rng.uniform(0, 6)*(rng.random() < .6), rng.uniform(3, 18))
        if k == 2: return lathe(p, d, [(2,0), (6,0), (7,1), (7,5), ('a', 5, 7, 5, 5, True), (2,7)])
        a, b_ = rng.uniform(3, 12, 2); return prism(p, d, None, [rrect(-a, -b_, a, b_, 1.5), circ(0, 0, 1.2, False)], rng.uniform(3, 20))
    for i in range(160):
        A, C = rnd(), rnd()
        try: u, x, m, w = fuse(A, C), common(A, C), cut(A, C), cut(C, A)
        except RuntimeError as e: print(i, e); bad += 1; continue
        va, vc = A.vol(), C.vol(); vu, vx, vm, vw = (q.vol() if len(q.T) else 0 for q in (u, x, m, w)); op = [q.open() if len(q.T) else 0 for q in (u, x, m, w)]
        if abs(va+vc-vu-vx) > 1e-3 or abs(va-vm-vx) > 1e-3 or abs(vc-vw-vx) > 1e-3 or any(op): print(i, 'vol', va+vc-vu-vx, va-vm-vx, vc-vw-vx, 'open', op); bad += 1
        n += 1
    print('pairs', n, 'bad', bad, '%.1f s' % (time.time()-t0))
    # a plate with sixty holes one after the other, then render it
    t0 = time.time(); P = prism((0,0,0), (0,0,1), (1,0,0), [rrect(-50,-30,50,30,5)], 12); exp = P.vol(); hs = [cyl((-45+10*i, -25+10*j, -1), (0,0,1), 2.5, 14) for i in range(10) for j in range(6)]
    for h in hs: P = cut(P, h)
    P = cut(P, cyl((-60,0,6), (1,0,0), 3, 120)); V, N, T, fs, st = render(P); print('sixty holes + a cross bore : open', P.open(), 'tris', len(P.T), 'faces', len(fs), 'edges', len(st), 'vol', round(P.vol(), 2), '%.2f s' % (time.time()-t0), 'render volume', round(volume(V, T), 2))
