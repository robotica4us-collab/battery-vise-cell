"""inside corners, holes and bores of every part, with how far the cutter has to reach"""
from reach import *
def maps(V, T, h):
    o, lo, n = vox(V, T, h, 3); return o, lo, n, [height(o, *q) for q in SIDES]
def colmax(H, i, lo, n, h, c, r):
    """highest metal within r of the point c, seen from side i, as a coordinate along that side's axis (pointing to the tool)"""
    ax, s = SIDES[i]; u, v = [(1,2),(0,2),(0,1)][ax]; a = (c[u]-lo[u])/h; b = (c[v]-lo[v])/h; R = r/h; h_, w = H[i].shape; x0, x1, y0, y1 = max(0, int(a-R)), min(w, int(a+R)+2), max(0, int(b-R)), min(h_, int(b+R)+2)
    if x1 <= x0 or y1 <= y0: return -1e9
    g = H[i][y0:y1, x0:x1]; Y_, X_ = np.mgrid[y0:y1, x0:x1]; m = (X_+.5-a)**2+(Y_+.5-b)**2 <= R*R; q = g[m].max() if m.any() else 0; return -1e9 if q == 0 else (lo[ax]+q*h if s else -(lo[ax]+n[ax]*h-q*h))
def corners(k, S, V, T, h=None):
    d = V.max(0)-V.min(0); h = h or max(.12, (d.prod()/30e6)**(1/3)); o, lo, n, H = maps(V, T, h); out = []
    for j, f in enumerate(S.faces):
        if f.surf.k != 'cyl' or f.sense or f.full: continue
        P = f.mesh[0]; l = f.surf.f.loc(P); ax = int(np.abs(f.surf.f.z).argmax())
        if abs(f.surf.f.z[ax]) < .999: out.append((j, f.surf.R, None, None, None, None)); continue
        a = np.unwrap(np.sort(np.arctan2(l[:,1], l[:,0]))); g = np.diff(np.r_[a, a[0]+TAU]); span = math.degrees(TAU-g.max()); z0, z1 = P[:,ax].min(), P[:,ax].max(); c = f.surf.f.o.copy(); best = None
        for i, (x, s) in enumerate(SIDES):
            if x != ax: continue
            sg = 1 if s else -1; bot = z0 if s else -z1; top = z1 if s else -z0
            # center column must be open from this side : highest metal under the cutter (a touch smaller than the corner) is not above the bottom of the corner
            mid = colmax(H, i, lo, n, h, c, max(f.surf.R*.5, h*1.5)); near = colmax(H, i, lo, n, h, c, f.surf.R+2.0); far = colmax(H, i, lo, n, h, c, 25.0)
            if mid > bot+2*h+.05: continue
            q = (near-bot, far-bot, NM[i]); best = q if best is None or q[0] < best[0] else best
        out.append((j, f.surf.R, span, z1-z0, best, (P.min(0)+P.max(0))/2))
    return out
def holes(S):
    """full round concave faces, joined along a common axis : [(axis point, dir, [(kind, d, depth0, depth1, face)])]"""
    G = []
    for j, f in enumerate(S.faces):
        if f.surf.k not in ('cyl', 'cone') or f.sense or not f.full: continue
        P = f.mesh[0]; z = f.surf.f.z*(1 if f.surf.f.z[np.abs(f.surf.f.z).argmax()] > 0 else -1); o = f.surf.f.o
        for g in G:
            if abs(g[1]@z) > .99999 and np.linalg.norm(np.cross(o-g[0], g[1])) < 5e-3: break
        else: g = [o-z*(o@z), z, []]; G.append(g)
        t = P@g[1]; rho = np.linalg.norm(np.cross(P-g[0], g[1]), axis=1); g[2].append((f.surf.k, 2*rho[t < t.min()+1e-3].max(), 2*rho[t > t.max()-1e-3].max(), t.min(), t.max(), j))
    for g in G: g[2].sort(key=lambda q: (q[3], q[4]))
    return G
if __name__ == '__main__':
    for k in sys.argv[1:] or ORDER:
        S, V, N, T = load(k); print('\n== %s  %s' % (k, ' x '.join('%.2f' % x for x in V.max(0)-V.min(0))))
        C = corners(k, S, V, T); by = {}
        for j, R, sp, L_, b, c in C: key = (round(R, 2), None if b is None else (round(b[0], 1), round(b[1], 1), b[2])); by.setdefault(key, []).append((j, sp, L_, c))
        for (R, b), q in sorted(by.items(), key=lambda t: (t[0][0], str(t[0][1]))): print('  corner R%-5g x%-3d %s  span %s  len %s  at %s' % (R, len(q), 'from %s reach %.1f (holder %.1f) = %.1f x D' % (b[2], b[0], b[1], b[0]/(2*R)) if b else 'NOT OPEN along its axis', sorted({round(x[1]) if x[1] else None for x in q}, key=str), sorted({round(x[2], 1) if x[2] else None for x in q}, key=str), [x[3].round(1).tolist() if x[3] is not None else None for x in q[:3]]))
        H = {}
        for o, z, L_ in holes(S): key = ('XYZ'[int(np.abs(z).argmax())] if np.abs(z).max() > .9999 else str(z.round(3).tolist()), tuple((kk, round(a, 2), round(b, 2), round(t1-t0, 2)) for kk, a, b, t0, t1, j in L_), tuple((round(L_[0][3], 1), round(L_[-1][4], 1)))); H.setdefault(key, []).append(o)
        for (a, s, e), q in sorted(H.items(), key=lambda t: str(t[0])): print('  hole along %s x%-3d %s  from %s' % (a, len(q), ' + '.join(('D%g x %g' % (x[1], x[3]) if x[0] == 'cyl' else 'cone D%g-D%g x %g' % (x[1], x[2], x[3])) for x in s), e), '' if len(q) > 3 else [x.round(1).tolist() for x in q])
