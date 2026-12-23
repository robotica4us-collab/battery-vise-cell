"""fewest sides a part has to be cut from, with the reach of the holes and counterbores counted, and its thinnest walls"""
from features import *
def access(S, H, lo, n, h):
    """for every round concave face : the sides its full width is open to"""
    out = []
    for j, f in enumerate(S.faces):
        if f.surf.k not in ('cyl', 'cone') or f.sense or not f.full: continue
        P = f.mesh[0]; z = f.surf.f.z; ax = int(np.abs(z).argmax())
        if abs(z[ax]) < .999: out.append((j, None)); continue
        l = f.surf.f.loc(P); R = np.hypot(l[:,0], l[:,1]).max(); ok = []
        for i, (x, s) in enumerate(SIDES):
            if x != ax: continue
            bot = P[:,ax].min() if s else -P[:,ax].max()
            # a cone counts as open if its wide end is towards the tool : look at the metal above its wide end
            if f.surf.k == 'cone': t = P[:,ax]*(1 if s else -1); r = np.hypot(l[:,0], l[:,1]); wide = t[r > R-1e-3].max(); bot = wide if wide > t.min()+1e-3 else 1e9
            if bot == 1e9: continue
            if colmax(H, i, lo, n, h, f.surf.f.o, max(R-1.2*h, .3*R)) <= bot+1.5*h+.02: ok.append(i)
        out.append((j, ok))
    return out
def ways(k, R, vmax=14e6, tol=1.5):
    S, V, N, T = load(k); d = V.max(0)-V.min(0); h = max(.1, (d.prod()/vmax)**(1/3)); o, lo, n = vox(V, T, h, 3); H0 = [height(o, *q) for q in SIDES]; A = access(S, H0, lo, n, h); p, _ = plugs(S, o, lo, h, 7.2); H = [height(p, *q) for q in SIDES]; M = []; r = R/h; q = int(r)+2
    for i in range(6):
        m = np.ones_like(p); ax, s = SIDES[i]; c = disc(disc(np.ascontiguousarray(np.pad(H[i], q)), r, 1), r, 0)[q:-q, q:-q]; under(m, ax, s, c); M.append(m & (p == 0))
    full = None; res = []
    for size in range(6, 0, -1):
        for c in itertools.combinations(range(6), size):
            m = M[c[0]].copy()
            for i in c[1:]: m &= M[i]
            v = int(solid2(m).sum())*h**3; miss = [j for j, ok in A if ok is not None and not set(ok) & set(c)]; hid = [j for j, ok in A if ok is not None and not ok]
            if full is None: full = (v, hid)
            if v-full[0] < tol and len(miss) <= len(full[1]): res.append((size, tuple(NM[i] for i in c), round(v-full[0], 1)))
    best = min(x[0] for x in res); return full, [x for x in res if x[0] == best], A, S
def thin(V, T, n=4000, top=5, seed=2):
    rng = np.random.default_rng(seed); a, b, c = V[T[:,0]], V[T[:,1]], V[T[:,2]]; cr = np.cross(b-a, c-a); ar = np.linalg.norm(cr, axis=1); Nn = cr/np.maximum(ar, 1e-12)[:, None]; i = rng.choice(len(T), n, p=ar/ar.sum()); u = rng.random((n, 2)); f = u.sum(1) > 1; u[f] = 1-u[f]; O = a[i]+u[:, :1]*(b[i]-a[i])+u[:, 1:]*(c[i]-a[i]); Dd = -Nn[i]; O = O+Dd*1e-4; e1, e2 = b-a, c-a; best = np.full(n, 1e9); who = np.zeros(n, int)
    for k0 in range(0, n, 100):
        o, d = O[k0:k0+100, None], Dd[k0:k0+100, None]; p = np.cross(d, e2[None]); det = (e1[None]*p).sum(-1); det = np.where(abs(det) < 1e-12, 1e-12, det); t = o-a[None]; uu = (t*p).sum(-1)/det; q = np.cross(t, e1[None]); vv = (d*q).sum(-1)/det; hh = (e2[None]*q).sum(-1)/det; ok = (uu >= 0) & (vv >= 0) & (uu+vv <= 1) & (hh > 1e-3); g = np.where(ok, hh, 1e9); best[k0:k0+100] = g.min(1); who[k0:k0+100] = g.argmin(1)
    # a real wall : the far side faces back the other way
    par = np.einsum('ij,ij->i', Nn[who], Dd); o = [j for j in np.argsort(best) if par[j] > .95]; out = []
    for j in o:
        if all(np.linalg.norm(O[j]-q[1]) > 8 for q in out): out.append((best[j], O[j], i[j], who[j]))
        if len(out) >= top: break
    return out
if __name__ == '__main__':
    RR = dict(B1=1.4, B2=2, B3=2, B4=4, B5=4, B6=4, S1=2.3, S2=.6, S3=3, S4=4, G1=2, G2=2, G3=4, G4=4, G5=2, G6=4, G7=.6, G8=4, C1=1.5, C2=2, C3=4, C5=4, C6=5, C7=5, C14=6.35, C8=5, C11=6.35, C12=1.5, C13=2, C4=2, C9=1, C10=4, G9=3, G10=3, G11=2, G12=4)
    for k in sys.argv[1:] or ORDER:
        full, best, A, S = ways(k, RR[k]); _, V, N, T = load(k); w = thin(V, T); print('%-4s R%-4g left %.1f  holes hidden %s  fewest sides %d : %s' % (k, RR[k], full[0], full[1] or '-', best[0][0], ' | '.join('+'.join(b[1]).replace('++', '+').replace('+-', ' -') for b in best[:6])), '  walls', ', '.join('%.2f @(%.0f %.0f %.0f)' % (q[0], *q[1]) for q in w[:4]))
