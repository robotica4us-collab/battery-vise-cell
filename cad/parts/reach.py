"""what a straight, flat end mill can and cannot reach, from the six sides of each part"""
import ctypes, json, time, itertools
from load import *
import brep as _br
L = ctypes.CDLL(os.path.join(HERE, 'libvox.so')); D = lambda a: a.ctypes.data_as(ctypes.c_void_p); I = ctypes.c_int
def vox(V, T, h, pad):
    lo = V.min(0)-pad*h+np.array([.0137,.0271,.0193])*h; n = np.ceil((V.max(0)-lo)/h+pad).astype(int); Q = np.ascontiguousarray((V-lo)/h); t = np.ascontiguousarray(T.astype(np.int32)); o = np.zeros((n[2], n[1], n[0]), np.uint8); L.voxelize(D(Q), D(t), len(t), I(n[0]), I(n[1]), I(n[2]), D(o)); return o, lo, n
def height(o, ax, s):
    nz, ny, nx = o.shape; n = (nx, ny, nz); u, v = [(1,2),(0,2),(0,1)][ax]; r = np.zeros((n[v], n[u]), np.int32); L.height(D(o), nx, ny, nz, ax, s, D(r)); return r
def disc(a, r, mx): o = np.zeros_like(a); L.disc(D(a), a.shape[1], a.shape[0], ctypes.c_double(r), mx, D(o)); return o
def under(m, ax, s, c): nz, ny, nx = m.shape; c = np.ascontiguousarray(c, np.int32); L.under(D(m), nx, ny, nz, ax, s, D(c))
def blobs(m): nz, ny, nx = m.shape; l = np.zeros(m.shape, np.int32); n = L.blobs(D(m), nx, ny, nz, D(l)); return l, n
SIDES = [(0,1),(0,0),(1,1),(1,0),(2,1),(2,0)]; NM = ['+X','-X','+Y','-Y','+Z','-Z']
def plugs(S, o, lo, h, Rmax):
    """fill round holes up to Rmax : they are drilled, so they are not the end mill's job"""
    nz, ny, nx = o.shape; p = o.copy(); n = 0
    for f in S.faces:
        if f.surf.k not in ('cyl', 'cone') or f.sense or not f.full: continue
        P = f.mesh[0]; l = f.surf.f.loc(P); rho = np.hypot(l[:,0], l[:,1]).max()
        if rho > Rmax: continue
        n += 1; z0, z1 = l[:,2].min(), l[:,2].max(); a, b = P.min(0)-h, P.max(0)+h; i0 = np.maximum(((a-lo)/h).astype(int)-1, 0); i1 = np.minimum(((b-lo)/h).astype(int)+2, [nx, ny, nz]); g = [lo[k]+(np.arange(i0[k], i1[k])+.5)*h for k in range(3)]; Z, Y_, X_ = np.meshgrid(g[2], g[1], g[0], indexing='ij'); q = f.surf.f.loc(np.stack([X_, Y_, Z], -1)); m = (np.hypot(q[...,0], q[...,1]) < rho+h*.8) & (q[...,2] > z0-h*.8) & (q[...,2] < z1+h*.8); p[i0[2]:i1[2], i0[1]:i1[1], i0[0]:i1[0]] |= m
    return p, n
def left(p, H, r, sides=range(6)):
    """what stays after cutting from these sides with an end mill of radius r (voxels)"""
    m = np.ones_like(p)
    for i in sides:
        ax, s = SIDES[i]; q = int(r)+2; c = disc(disc(np.ascontiguousarray(np.pad(H[i], q)), r, 1), r, 0)[q:-q, q:-q] if r > .5 else H[i]; under(m, ax, s, c)
    return solid2(m & (p == 0))
def solid2(m):
    """drop slivers thinner than two voxels : they are only the grid"""
    a = m[:-1] & m[1:]; a = a[:, :-1] & a[:, 1:]; a = a[:, :, :-1] & a[:, :, 1:]; o = np.zeros_like(m)
    for z in (0, 1):
        for y in (0, 1):
            for x in (0, 1): o[z:m.shape[0]-1+z, y:m.shape[1]-1+y, x:m.shape[2]-1+x] |= a
    return o
def run(k, radii=(0, 1.0, 1.5, 2, 3, 4, 5, 6.35, 8), vmax=45e6, tiny=.1):
    S, V, N, T = load(k); d = V.max(0)-V.min(0); h = max(.1, (d.prod()/vmax)**(1/3)); o, lo, n = vox(V, T, h, 3); p, np_ = plugs(S, o, lo, h, 7.2); H = [height(p, *q) for q in SIDES]; res = []
    for r in radii:
        m = left(p, H, r/h); l, c = blobs(m); sz = np.bincount(l.ravel())[1:] if c else np.zeros(0, int); big = []
        for j in np.argsort(-sz)[:60]:
            if sz[j]*h**3 < tiny: break
            w = np.argwhere(l == j+1); big.append((sz[j]*h**3, lo+(w.min(0)[::-1])*h, lo+(w.max(0)[::-1]+1)*h))
        res.append((r, big))
    return h, o.size, res
if __name__ == '__main__':
    for k in sys.argv[1:] or ORDER:
        t = time.time(); h, sz, res = run(k); print('\n%-4s grid %.2f mm, %.0fM, %.0f s   left by tool radius : %s' % (k, h, sz/1e6, time.time()-t, '  '.join('R%g %.1f' % (r, sum(x[0] for x in b)) for r, b in res)))
        seen = 0
        for r, b in res[:5]:
            if abs(sum(x[0] for x in b)-seen) < .3: continue
            seen = sum(x[0] for x in b)
            for q in b[:10]: print('     R%-4g %8.1f mm3  %s to %s' % (r, q[0], q[1].round(1).tolist(), q[2].round(1).tolist()))
