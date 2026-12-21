"""slide the gripper's jaws through their whole travel and look for anything they touch.   python3 check_travel.py [n]   n = how many teeth in the fingers sit, 0 to 28"""
from model2 import *
P, K = make_g(int(sys.argv[1]) if len(sys.argv) > 1 else 0); A = [k for k in P if k[:2] == 'gA']; Bj = [k for k in P if k[:2] == 'gB' and k not in ('gBlk',)]; S = {k: (v if isinstance(v, Sol) else v.weld()) for k, v in P.items()}; fixed = [k for k in P if k not in A and k not in Bj]
c0 = K['FC'](int(sys.argv[1]) if len(sys.argv) > 1 else 0); THREAD = {('gAnut', 'gscr'), ('gBnut', 'gscr')}                  # the screw runs in these two, and their bore is drawn at the tap drill
for x in (-10.25, -5, 0, 5, 9.75):
    M = {**{k: S[k].moved((x,0,0)) for k in A}, **{k: S[k].moved((-x,0,0)) for k in Bj}}; hits = []
    for a in A:
        for b in fixed+Bj:
            p, q = M[a], (M[b] if b in M else S[b]); la, ha = p.box(); lb, hb = q.box()
            if (la >= hb-1e-3).any() or (lb >= ha-1e-3).any(): continue
            v = overlap(p, q)
            if v > .05 and (a, b) not in THREAD: hits.append((round(v, 2), a, b))
    r = max(np.hypot(M[k].V[:,0], M[k].V[:,1]).max() for k in A); print('jaw at %+6.2f mm : opening %.1f mm (%.2f in), reach %.1f mm, touches' % (x, 2*(c0+x), 2*(c0+x)/25.4, r), sorted(hits, reverse=True) or 'nothing')
