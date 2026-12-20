"""Clearance of the gripper, spindle nose and carried part along the whole path of the G-code. 
python3 check_clearance.py              the macro version
python3 check_clearance.py no_macros 8150   the plain one"""
import ctypes, sys, time
from scipy.ndimage import distance_transform_edt
import cellsim as cs
from cellsim import *
C_ = ctypes.CDLL(os.path.join(REPO, 'cad', 'libclear.so')); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def cloud(V, T, h):
    """points over a surface, no further than about h apart"""
    a, b, c = V[T[:,0]], V[T[:,1]], V[T[:,2]]; L = np.maximum.reduce([np.linalg.norm(b-a, axis=1), np.linalg.norm(c-b, axis=1), np.linalg.norm(a-c, axis=1)]); n = np.maximum(1, np.ceil(L/h)).astype(int); out = [V]
    for m in np.unique(n):
        t = np.where(n == m)[0]; i, j = np.meshgrid(np.arange(m+1), np.arange(m+1)); k = i+j <= m; u = (i[k]/m)[:,None,None]; v = (j[k]/m)[:,None,None]
        for s in range(0, len(t), 20000): q = t[s:s+20000]; out.append((a[q]*(1-u-v)+b[q]*u+c[q]*v).reshape(-1, 3))
    P = np.concatenate(out); _, i = np.unique(np.round(P/(h*.5)).astype(np.int64), axis=0, return_index=True); return P[i]
def tri(s): return (s.V, s.T)
def scene():
    """everything that stays put, in cell coordinates : list of (name, V, T)"""
    P, K = make_b(); o = [('table', *tri(table()))]
    for i in (1, 2):
        f = np.array([-1.0,-1.0,1.0]); t = np.array([XV[i], 0, ZT])
        for k in ('vbase','vways','vsup','vfix','vjawF','body','cover','armL','armR','port','button','vent','sgl','scab','clampL','clampR','heightL','heightR'): o.append(('vise %d %s' % (i, k), P[k].V*f+t, P[k].T))
    F = flip_parts(); o += [('flip '+k, *tri(v)) for k, v in F.items()]; fr = frame(1); tr = tray(); rd = rod(); R = rods(); f = np.array([-1.0,-1.0,1.0]); t = np.array([0, 457.2, 0])
    right = [('right '+k, *tri(v)) for k, v in fr.items()]+[('right tray '+k, v.V+np.array([TX, TY0, 0]), v.T) for k, v in tr.items()]+[('right rod', rd.V+np.array([TX+x, TY0+y, 0]), rd.T) for x, y in R]+[('right wall', *tri(wall(1)))]
    return o+right+[(n.replace('right', 'left'), V*f+t, T) for n, V, T in right]
H_, LO = 2.0, np.array([-672.0, -130.0, -8.0]); NN = np.array([672, 300, 176])
def field():
    import os
    g = np.ones(NN, np.uint8); own = {}
    for n, V, T in scene():
        q = np.floor((cloud(V, T, 1.3)-LO)/H_+.5).astype(int); k = ((q >= 0) & (q < NN)).all(1); q = q[k]; g[q[:,0], q[:,1], q[:,2]] = 0
    out = np.empty(NN, np.float32)
    for a in range(0, NN[0], 168): lo, hi = max(0, a-40), min(NN[0], a+208); d = distance_transform_edt(g[lo:hi]); out[a:a+168] = d[a-lo:a-lo+168]*H_
    return out
GP, GK = make_g()
def gripper(state):
    x = JAWX[state]; pts = []; names = []
    for k, s in GP.items():
        if k in ('gknob','gmot','gout','ghub','gg1','gg2','gpack','gbms','gcanb','gatom','gterm','gpsw','gpswf','gbuck','gbuckl','gplug','gfuse') or k.startswith(('gbf','gw','gms')) and k[:4] != 'gwin': continue
        V = s.V+np.array([x if k[:2] == 'gA' else -x if k[:2] == 'gB' else 0, 0, 0]); q = cloud(V, s.T, 3.0); pts.append(q); names += [k]*len(q)
    q = cloud(nose().V+np.array([0, 0, GK['GAUGE']]), nose().T, 5.0); pts.append(q); names += ['nose']*len(q); P = np.concatenate(pts); P[:,2] -= GK['GAUGE']; return P.astype(np.float32), names      # origin = spindle nose
def load(o):
    """surface of a carried thing, seen from the center of its bottom"""
    s = cap() if o.kind == 'cap' else bx(-BX/2, BX/2, -BY/2, BY/2, 0, o.h); P = cloud(s.V, s.T, 3.0); return P
if __name__ == '__main__':
    folder = GC+(sys.argv[1] if len(sys.argv) > 1 else 'with_macros'); t0 = time.time(); G = field(); print('scene ready %.0f s' % (time.time()-t0), 'grid', G.shape)
    c, h = play(folder, main=int(sys.argv[2]) if len(sys.argv) > 2 else 8100); S = c.samples; print(len(S), 'places along the path'); GR = {k: gripper(k) for k in JAWX}; res = []
    jaws = lambda o_: [(XV[i]-76.2, YJ-BY-18.4-(0 if not o_[i] else V_OPEN)-101.6, 73.0, XV[i]+76.2, YJ-BY-18.4-(0 if not o_[i] else V_OPEN), 110.8) for i in (1, 2)]+[(XV[i]-76.2, YJ-BY-18.4-(0 if not o_[i] else V_OPEN), 73.0, XV[i]+76.2, YJ-BY-(0 if not o_[i] else V_OPEN), 117.1) for i in (1, 2)]
    vi = sorted([e for e in c.ev if e[1] == 'vise']); 
    def vopen(t, i): q = [e for e in vi if e[2] == i and e[0] <= t]; return bool(q[-1][3]) if q else True
    def boxes(s, pad=32, skip=None):
        B = []; n = s[1]
        for kind, hh, p in s[6]:
            if abs(p[0]-n[0]) > 150+pad or abs(p[1]-n[1]) > 160+pad: continue
            if kind == 'cap': B += [(p[0]-BX/2, p[1]-BY/2, p[2]+3, p[0]+BX/2, p[1]+BY/2, p[2]+38.1), (p[0]-56.5, p[1]-81.9, p[2]-14, p[0]+56.5, p[1]+81.9, p[2]+3)]
            else: B.append((p[0]-BX/2, p[1]-BY/2, p[2], p[0]+BX/2, p[1]+BY/2, p[2]+hh))
        if abs(abs(n[0])-179) < 150: B += jaws({i: vopen(s[0], i) for i in (1, 2)})
        return B
    def run(P, names, idx, shifts, rot, what, skiptop=None):
        P = np.ascontiguousarray(P, np.float32); Q = np.ascontiguousarray(shifts, float); R = np.ascontiguousarray(rot, np.float32); n = len(idx); b = np.zeros(n, np.float32); a = np.zeros(n, np.int32); C_.grid_min(ptr(G), ptr(NN.astype(np.int32)), ptr(LO), ctypes.c_double(H_), ptr(P), len(P), ptr(Q), n, ptr(R), ptr(b), ptr(a))
        for k in np.argsort(b)[:40]: res.append((float(b[k]), what+' to fixed things', names[a[k]] if a[k] >= 0 else '', S[idx[k]], a[k], P[a[k]]))
        BB = []; F = [0]
        for k in idx: BB += boxes(S[k]); F.append(len(BB))
        if BB:
            BB = np.array(BB, float); F = np.array(F, np.int32); w = np.zeros(n, np.int32); C_.box_min(ptr(P), len(P), ptr(Q), n, ptr(R), ptr(BB), ptr(F), ptr(b), ptr(a), ptr(w))
            for k in np.argsort(b)[:40]: res.append((float(b[k]), what+' to parts, caps or jaws', names[a[k]] if a[k] >= 0 else '', S[idx[k]], a[k], P[a[k]]))
        return b
    for st in JAWX:
        idx = [k for k, s in enumerate(S) if s[2] == st and s[3] < .05]; P, nm = GR[st]
        if idx: run(P, nm, idx, np.array([S[k][1] for k in idx])+np.array([0, 0, 0.0]), np.tile([1, 0], (len(idx), 1)), 'gripper '+st)
        idx = [k for k, s in enumerate(S) if s[2] == st and s[3] >= .05]
        if idx and st != 'closed': run(P, nm, idx, np.array([S[k][1]+np.array([0, 0, S[k][3]]) for k in idx]), np.tile([1, 0], (len(idx), 1)), 'gripper on its springs '+st)
    for kind, hh in (('part', BZ), ('part', T1), ('part', T2), ('cap', CAP['h'])):
        idx = [k for k, s in enumerate(S) if s[4] and s[4][0] == kind and abs(s[4][1]-hh) < .01]; arc = [k for k in idx if S[k][7] == 'arc']; idx = [k for k in idx if S[k][7] != 'arc']
        for ids, turning in ((idx, 0), (arc, 1)):
            if not ids: continue
            P = load(type('q', (), dict(kind=kind, h=hh))()); P = P[P[:,2] > (2.2 if kind == 'part' else -11.5)] if not turning else P; g = S[ids[0]][4][2][2]; P = P+np.array([0, 0, g]); pads = np.array([[S[k][1][0], S[k][1][1], S[k][1][2]-GAUGE_TIP+PAD_UP+S[k][3]] for k in ids])
            run(P, ['%s %.1f high' % (kind, hh)]*len(P), ids, pads, np.array([[math.cos(S[k][5]), math.sin(S[k][5])] if turning else [1, 0] for k in ids]), 'carried '+kind+(' turning over' if turning else ''))
    seen = {}
    for r in sorted(res, key=lambda r: r[0]):
        k = (r[1], r[2]); 
        if k in seen: continue
        seen[k] = 1; s = r[3]
        if len(seen) < 46: print('%6.2f mm  %-44s %-8s at %s, nose %s, point %s' % (r[0], r[1], r[2], s[8], np.round(s[1]).astype(int).tolist(), np.round(r[5], 1).tolist()))
