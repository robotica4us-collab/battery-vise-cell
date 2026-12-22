"""Checks the drive for the 3D printer.   python3 check_print.py
  1  every pair of parts that touch, cut against each other : printed parts, bought parts, wires and the vise
  2  every part the way it stands in the printer : does it fit a 10 in bed, and what hangs in the air
  3  walls thinner than three passes of a 0.4 mm nozzle"""
import itertools, os, sys, time
from model2 import *
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'parts'))
import make_print as mp, solidkit
from scipy import ndimage as nd
BED = 250.0; SOLID = ('P2', 'P3', 'P7', 'P8', 'P9')
def clashes(P):
    S = {k: (v if isinstance(v, Sol) else v.weld()) for k, v in P.items()}; box = {k: s.box() for k, s in S.items()}; out = []; n = 0
    for a, b in itertools.combinations(S, 2):
        if not any(k[:2] in ('p_','il','id','ii','io','ih','hp','ls','ds','ai','ao','n6','pc','cl','he','jw') for k in (a, b)): continue      # the rest is the metal drive's, checked there
        la, ha = box[a]; lb, hb = box[b]
        if (la >= hb-1e-4).any() or (lb >= ha-1e-4).any(): continue
        n += 1; v = None
        for tol, d in ((0,0),(3e-4,0),(1e-5,1),(4e-4,2),(1e-3,3)):
            q = S[b].moved(np.array([1.1,.7,.9])*1e-4*d) if d else S[b]
            try: q = solidkit._op(S[a], q, 2, tol); v = abs(q.vol()) if len(q.T) else 0; break
            except RuntimeError: pass
        if v is None or v > .05: out.append((v, a, b))
    return n, out
INSERT = {'il': 'ls', 'id': 'ds', 'ii': 'ai', 'io': 'ao', 'ih': 'hp'}
def meant(a, b):
    """a screw in its insert or nut, an insert melted into plastic, a thread cut by the screw itself"""
    for x, y in ((a, b), (b, a)):
        if x[:2] == 'n6' and y[:-1] in ('clamp', 'height'): return True
        if x[:2] in INSERT and (y.startswith(INSERT[x[:2]]) or y.startswith('p_')): return True
        if x[:2] == 'js' and y == 'p_house' or x[:2] == 'pc' and y == 'p_cover' or x[:2] == 'ks' and y == 'p_house': return True
    return False
def hanging(V, T):
    """ceilings flatter than 45 degrees that lie more than half a layer above the bed : (area cm2, height, longest way to the nearest wall, mm)"""
    d = V.max(0)-V.min(0); h = .5; o, lo, n = mp.vox(V, T, h, 2); o = o > 0; k0 = int(np.argmax(o.any((1,2)))); R = []; ring = nd.generate_binary_structure(2, 2)
    for k in range(k0+1, len(o)):
        hang = o[k] & ~nd.binary_dilation(o[k-1], ring)
        if not hang.any(): continue
        lab, m = nd.label(hang, ring)
        for i, sl in enumerate(nd.find_objects(lab)):
            r = lab[sl] == i+1; a = r.sum()*h*h
            if a < 4: continue
            g = np.pad(r, 1); reach = nd.distance_transform_edt(g).max()*h; R.append((a/100, (k-k0)*h, 2*reach, [round(float((q.start+q.stop)/2*h), 0) for q in sl][::-1]))
    return R
def thin(V, T, t=1.2):
    """how much of the part is thinner than t, cm3, and where"""
    h = .4; o, lo, n = mp.vox(V, T, h, 3); o = o > 0; d = nd.distance_transform_edt(o)*h; core = d >= t/2; back = nd.distance_transform_edt(~core)*h <= t/2+h*.87; bad = o & ~back; bad = nd.binary_opening(bad, np.ones((2,2,2), bool)); lab, m = nd.label(bad); L = []
    for i, sl in enumerate(nd.find_objects(lab)):
        c = int((lab[sl] == i+1).sum())
        if c*h**3 > 6: L.append((c*h**3, [round(float((q.start+q.stop)/2*h), 0) for q in sl][::-1], [round(float((q.stop-q.start)*h), 1) for q in sl][::-1]))
    return sorted(L, reverse=True)
if __name__ == '__main__':
    t0 = time.time(); P, K = make_p(); n, H = clashes(P); left = [h for h in H if not meant(h[1], h[2])]; print(n, 'pairs whose boxes touch, %.0f s. screws in inserts and nuts, inserts in plastic: %d. anything else: %s' % (time.time()-t0, len(H)-len(left), '' if left else 'nothing'))
    for v, a, b in sorted(left, key=lambda q: -(q[0] or 1e9)): print('   %s x %s  %s mm3' % (a, b, 'not cut' if v is None else '%.2f' % v))
    tot = 0
    for k, (s, q, name, up) in K['PRINT'].items():
        V = mp.turned(s.V, *up); d = V.max(0); g = mp.plastic(V, s.T, *(9.0 if k in SOLID else 1.8, 1.0, 1.0 if k in SOLID else .2))[1]*mp.PETG; tot += q*g; ok = max(d) <= BED
        H = hanging(V, s.T); W = thin(V, s.T); print('%-3s %-27s x%d  %5.1f x %5.1f x %5.1f mm%s  %4.0f g' % (k, name, q, *d, '' if ok else '  TOO BIG', g))
        for a, z, r, c in sorted(H, reverse=True)[:6]: print('       hangs: %.2f cm2 at %.1f mm height, %.0f mm wide, near %s' % (a, z, r, c))
        for v, c, w in W[:4]: print('       thin: %.0f mm3 near %s, %s' % (v, c, w))
    print('one drive: %.0f g' % tot)
