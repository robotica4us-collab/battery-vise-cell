"""plays the G-code on the simulated machine and writes everything the demo page needs to play it back : ../web/run.json.   python3 make_run.py"""
import json, math, sys
import cellsim as cs, onumbers as N
from cellsim import *
LOG = []
class Log(cs.Haas):
    def run(s, n, local=None):
        if n not in (N.SETTINGS, N.ORDER, N.TRAVEL, N.PICK, N.PUT): a = s.loc[-1].get(20, s.loc[-1].get(1)) if s.loc else None; LOG.append((CELL[0].t, n, a))
        return super().run(n, local)
CELL = [None]; _C = cs.Cell
class Cell2(_C):
    def __init__(s, *a, **k): super().__init__(*a, **k); CELL[0] = s; s.all0 = list(s.objs); s.start = [(o.kind, tuple(float(v) for v in o.p)) for o in s.objs]
cs.Haas = Log; cs.Cell = Cell2
c, h = cs.play(cs.GC+'with_macros', probe=False); print(len(c.kf), 'keyframes,', len(c.ev), 'events,', len(c.all0), 'things,', '%.0f s' % c.t, len(LOG), 'calls')

KF = [list(map(float, k)) for k in c.kf]; EV = [tuple(float(x) if isinstance(x, (np.floating,)) else x for x in e) for e in c.ev]
# ---- example cuts : a face mill goes over the part while the program waits at the M00
def mill_path(i, t0, home):
    x0, y0, top = XV[i], YJ-BY/2, ZP+(T1 if i == 1 else T2); z = top+128.0; hi = z+70; L = [(0, *home), (.7, *home), (1.9, x0-34, y0+118, hi), (2.4, x0-34, y0+118, z)]; t = 2.4; y = 118
    for k, x in enumerate((-34, 0, 34)):
        if k: t += .45; L.append((t, x0+x, y0+y, z))
        y = -y; t += 2.25; L.append((t, x0+x, y0+y, z))
    L += [(t+.5, x0+34, y0+y, hi), (t+1.5, *home), (12.0, *home)]; assert t+1.5 < 12, t; return [(t0+a, x, y_, z_) for a, x, y_, z_ in L], t0+t
cuts = [(e[0], e[2]) for e in EV if e[1] == 'cut']; ends = {}
for t0, i in cuts:
    pre = [k for k in KF if k[0] <= t0+.005][-1]; home = pre[1:4]; path, te = mill_path(i, t0, home); ends[(round(t0, 3), i)] = te
    KF = [k for k in KF if not t0+.005 < k[0] < t0+12.0]; KF += [[t, x, y, z, 99 if t0+.6 < t < t0+11.9 else pre[4], pre[5], 0.0, pre[7], -1.0] for t, x, y, z in path]; KF.sort(key=lambda k: k[0])
# ---- keep only the keyframes that matter
def thin(K, tol=(.15, .15, .15, 0, .02, .03, .004)):
    """K : t x y z tool jaw press pad held. drops points that lie on the straight line between their neighbours"""
    out = [K[0]]; a = 0
    while a < len(K)-1:
        b = a+1
        while b+1 < len(K) and b-a < 400:
            A, B_ = K[a], K[b+1]; dt = B_[0]-A[0]
            if dt <= 1e-9: break
            if any(K[m][4] != A[4] or K[m][8] != A[8] for m in range(a+1, b+2)): break
            ok = True
            for m in range(a+1, b+1):
                u = (K[m][0]-A[0])/dt
                if any(abs(A[q]+(B_[q]-A[q])*u-K[m][q]) > tol[q-1] for q in (1, 2, 3, 5, 6, 7)): ok = False; break
            if not ok: break
            b += 1
        out.append(K[b]); a = b
    return out
K2 = thin(KF); print(len(KF), '->', len(K2), 'keyframes')
def delta(v): o = []; p = 0; [o.append(int(x)-p) or (p := int(x)) for x in v]; return o
cols = dict(t=delta([round(k[0]*100) for k in K2]), x=delta([round(k[1]*10) for k in K2]), y=delta([round(k[2]*10) for k in K2]), z=delta([round(k[3]*10) for k in K2]), jaw=delta([round(k[5]*100) for k in K2]), press=delta([round(k[6]*100) for k in K2]), pad=delta([round(k[7]*1000) for k in K2]))
def runs(v): o = []; [o.append([i, int(x)]) for i, x in enumerate(v) if i == 0 or x != v[i-1]]; return o
cols['tool'] = runs([k[4] for k in K2]); cols['held'] = runs([k[8] for k in K2])
# ---- things
T_END = c.t; stops = [(e[0], e[2]) for e in EV if e[1] == 'stop' and 'WINDOW' in e[2]]; R = next(t for t, x in stops if 'RIGHT' in x); Lf = next(t for t, x in stops if 'LEFT' in x); mid = lambda t: t+10.0
START = [(k, *p) for k, p in c.start]; objs = []
cut_shift = {}
for (t0, i), te in ends.items(): cut_shift[round(t0+12.0, 2)] = te
for o, (kind, x, y, z) in zip(c.all0, START):
    E = []
    for k in o.key:
        t = float(k[0])
        if k[1] == 'held': E.append([round(t*100), 0])
        elif k[1] == 'rest': E.append([round(t*100), 1, *[round(float(v)*10) for v in k[2:5]], int(k[5])])
        elif k[1] == 'stage': near = min(cut_shift, key=lambda q: abs(q-t)); assert abs(near-t) < .3, (near, t); E.append([round(cut_shift[near]*100), 2, int(k[2])])
    if o.kind == 'cap': side = 1 if x > 0 else -1; tm = mid(R if side > 0 else Lf); E.append([round(tm*100), 1, round(x*10), round(y*10), round((ZB+3*BZ if side > 0 else ZB)*10), 0])
    objs.append(dict(k=1 if o.kind == 'cap' else 0, p=[round(v*10) for v in (x, y, z)], e=sorted(E, key=lambda q: q[0]), **({'gone': round(mid(Lf)*100)} if o.kind == 'part' else {})))
for c_, r in ((0,0),(0,1),(1,0),(1,1)):
    for m in range(3): objs.append(dict(k=0, p=[round(v*10) for v in (TX+c_*PX, TY0+r*PY, ZB+m*BZ)], e=[], born=round(mid(R)*100)))
# ---- orders, vises, spindle, captions, chips
orders = []; open_ = None
for e in EV:
    if e[1] == 'order': open_ = (e[0], e[2])
    if e[1] == 'done': orders.append([round(open_[0]*100), round(e[0]*100), e[2]])
vise = [[round(o[0]+(120 if o[2] in (1, 3) else 90)), round(o[1]-(90 if o[2] in (1, 3) else 150)), 1 if o[2] < 3 else 2, 0 if o[2] in (1, 3) else 1] for o in orders if o[2] in (1, 2, 3, 4)]
spin = [[round(e[0]*100), int(e[2])] for e in EV if e[1] == 'spin']
CAP_ = {(N.CAP_OFF, 1): 0, (N.CAP_OFF, 2): 1, (N.TAKE, 0): 2, (N.LOAD, 1): 3, (N.LOAD, 2): 4, (N.CAP_ON, 1): 5, (N.CAP_ON, 2): 6, (N.UNLOAD, 1): 7, (N.UNLOAD, 2): 8, (N.FLIP, 0): 9, (N.FAN, 0): 10, (N.INTO_LEFT, 0): 11, (N.OP1, 0): 13, (N.OP2, 0): 14}
steps = [[0, 16]]
for t, n, a in LOG:
    k = (n, int(a) if a is not None and n in (N.CAP_OFF, N.CAP_ON, N.LOAD, N.UNLOAD) else 0)
    if n == N.SWAP: continue
    if k in CAP_: steps.append([round(t*100), CAP_[k]])
for t, x in stops: steps.append([round(t*100)-1, 12 if 'RIGHT' in x else 15])
steps.sort(); steps = [s_ for i, s_ in enumerate(steps) if i == 0 or s_[1] != steps[i-1][1]]
chips = []                                                      # [vise, appear from, to, blown off from, to]
P_ = np.array([[k[0], k[1], k[2], k[4]] for k in K2])
for (t0, i), te in sorted(ends.items()):
    q = P_[(P_[:,0] > te) & (P_[:,3] == 21) & (abs(P_[:,1]-XV[i]) < 60)]
    if len(q): a = q[0][0]; b = q[q[:,0] < a+14][-1][0]; chips.append([i, round((t0+2.4)*100), round(te*100), round((a+1.0)*100), round((b+1.4)*100)])
flip = []; q = [e for e in EV if e[1] in ('arc0', 'arc1', 'shoe')]
for k, e in enumerate(q):
    if e[1] == 'arc0': e1 = next(x for x in q[k:] if x[1] == 'arc1'); e2 = next(x for x in q[k:] if x[1] == 'shoe' and x[2] == 'out'); flip.append([round(e[0]*100), round(e1[0]*100), round(e2[0]*100)])
out = dict(flip=flip, end=round(T_END*100), k=cols, objs=objs, orders=orders, vise=vise, spin=spin, steps=steps, chips=chips, swap=[[1, round(R*100), round((R+20)*100)], [-1, round(Lf*100), round((Lf+20)*100)]])
open(cs.REPO+'/web/run.json', 'w').write('{\n'+',\n'.join('%s:%s' % (json.dumps(k), json.dumps(v, separators=(',', ':'))) for k, v in out.items())+'\n}\n')
import os; print(os.path.getsize(cs.REPO+'/web/run.json'), 'bytes', len(objs), 'things', len(orders), 'orders', len(steps), 'captions', len(chips), 'chips', 'end', T_END, 'swap', R, Lf, 'cuts', cuts[:3]); print(steps[:16], steps[-6:]); print(vise[:4], spin[:4], chips[:4])
