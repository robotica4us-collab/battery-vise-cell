"""Writes solids to the small text files the web page loads: vertices and normals packed to 16 bits, triangles, edges, and one record per true face (plane, cylinder, cone ...) for measuring."""
import json, math, os, zlib, base64, numpy as np
from brep import *
KT = dict(plane=0, cyl=1, cone=2, sph=3, tor=4)
def r(x, n=3):
    if isinstance(x, (list, tuple, np.ndarray)): return [r(float(v), n) for v in x]
    x = round(float(x), n); return int(x) if x == int(x) else x
def oct16(N):
    N = N/np.maximum(np.abs(N).sum(1, keepdims=True), 1e-12); xy = N[:, :2].copy(); neg = N[:, 2] < 0
    s = np.where(xy >= 0, 1.0, -1.0); xy[neg] = ((1-np.abs(xy[:, ::-1]))*s)[neg]
    q = np.round((xy*0.5+0.5)*4095).astype(np.int64); return q            # 12-bit octahedral
def planes(a):                                                            # delta + byte split, column by column
    out = []
    for c in np.asarray(a, np.int64).reshape(len(a), -1).T:
        d = np.diff(c, prepend=0) & 0xffff; out += [(d & 255).astype(np.uint8).tobytes(), (d >> 8).astype(np.uint8).tobytes()]
    return b''.join(out)
def face_rec(F, kind=None):
    s = F.surf; k = KT[s.k]; n = F.rng[1]-F.rng[0]; rec = [F.rng[0], n, k]
    if k == 0: n_ = s.f.z*(1 if F.sense else -1); return rec+[r(float(n_@s.f.o), 4), r(n_, 5)]
    P = F.mesh[0]; L = s.f.loc(P); z0, z1 = L[:,2].min(), L[:,2].max()
    concave = int(not F.sense)                                             # natural normal points away from the axis
    ax = s.f.o+s.f.z*(z0+z1)/2
    return rec+[r(s.R, 4), r(s.r if k == 4 else (math.degrees(s.a) if k == 2 else 0), 3), concave, int(bool(F.full)), r(ax), r(s.f.z, 4), r(z1-z0, 3)]
class Out:
    def __init__(s): s.rec = []; s.mesh = {}; s.inst = []; s.info = {}
    TWIN = {}                                                              # name -> (name it repeats, turned half round or not)
    def add(s, nm, V, N, T, faces, strips):
        """strips : [(sharp, pts)]"""
        c = (V.min(0)+V.max(0))/2; s.info[nm] = dict(vol=volume(V, T), lo=V.min(0), hi=V.max(0), nt=len(T))
        tw = s.TWIN.get(nm)
        if tw and tw[0] in s.mesh:
            mV, mN, mT, mc = s.mesh[tw[0]]; f = np.array([-1,-1,1]) if tw[1] else np.ones(3)
            assert np.abs((mV.max(0)-mV.min(0))-(V.max(0)-V.min(0))).max() < 0.02 and abs(volume(mV, mT)-volume(V, T)) < 0.5, nm
            s.inst.append([nm, tw[0], tw[1], r(c-mc*f, 4)]); return
        key0 = (len(V), len(T)); found = None
        for mid, (mV, mN, mT, mc) in s.mesh.items():
            if (len(mV), len(mT)) != key0: continue
            if not np.array_equal(mT, T): continue
            for flip in (0, 1):
                f = np.array([-1,-1,1]) if flip else np.ones(3)
                if np.abs((mV-mc)*f-(V-c)).max() < 2e-3 and np.abs(mN*f-N).max() < 2e-2: found = (mid, flip, c-mc*f); break
            if found: break
        if found: s.inst.append([nm, found[0], found[1], r(found[2], 4)]); return
        s.mesh[nm] = (V, N, T, c); s.inst.append([nm, nm, 0, [0,0,0]])
        lo = V.min(0); sc = float((V.max(0)-lo).max())/65535
        q = np.round((V-lo)/sc).astype(np.int64)
        ep = np.concatenate([p for _, p in strips]) if strips else np.zeros((0,3)); eq = np.clip(np.round((ep-lo)/sc), 0, 65535).astype(np.int64)
        cnt = np.array([len(p) for _, p in strips], np.int64); cls = bytes(int(c_) for c_, _ in strips)
        raw = planes(q)+planes(oct16(N))+planes(T.reshape(-1, 1))+(planes(cnt.reshape(-1,1)) if len(cnt) else b'')+cls+(planes(eq) if len(eq) else b'')
        s.rec.append(dict(m=nm, nv=len(V), nt=len(T), ns=len(strips), ne=len(ep), lo=r(lo, 5), s=float('%.8g' % sc), f=faces, b=base64.b64encode(zlib.compress(raw, 9)).decode()))
    def solid(s, nm, S):
        V, N, T = mesh_solid(S); cl = edge_class(S); st = []
        for e, c in zip(S.edges, cl):
            if c == 'seam' or e.seam: continue
            st.append((c != 'smooth', e.p))
        s.add(nm, V, N, T, [face_rec(F) for F in S.faces], st)
    def write(s, path):
        rows = [dict(inst=s.inst)]+s.rec
        with open(path, 'w') as f: f.write('[\n'+',\n'.join(json.dumps(x, separators=(',', ':')) for x in rows)+'\n]\n')
        print(path, os.path.getsize(path), 'bytes', len(s.rec), 'meshes', len(s.inst), 'instances', sum(x['nt'] for x in s.rec), 'unique tris', sum(x['nv'] for x in s.rec), 'verts', 'drawn tris', sum(i['nt'] for i in s.info.values()), 'edge pts', sum(x['ne'] for x in s.rec))
