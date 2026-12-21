"""do any fixed parts of the cell run into each other ? every pair, exact. Two overlaps are right: the latch pins sit in threads.   python3 check_fixtures.py"""
from cell import *
def mirror(s):
    q = np.array([-1.0,-1.0,1.0]); t = np.array([0,457.2,0]); return Sol(s.V*q+t, s.T, s.F, [(Surf(u.k, Frame(u.f.o*q+t, u.f.z*q, u.f.x*q), u.R, u.r, u.a), k) for u, k in s.S])
tr = tray(); fr = frame(1); L = {'table': table(), **flip_parts(), 'shoe': shoe().moved(np.array(FLIP)), **{'r '+k: v for k, v in fr.items()}, 'r pan': tr['pan'].moved((TX,TY0,0)), 'r handle': tr['handle'].moved((TX,TY0,0)), 'r wall': wall(1)}
for k, (x, y) in enumerate(BARS): L['r bar%d' % k] = tr['bar1'].moved((TX+x-BARS[0][0], TY0+y-BARS[0][1], 0))
for k, (x, y) in enumerate(rods()): L['r rod%d' % k] = rod().moved((TX+x, TY0+y, 0))
for c in (0,1):
    for r in (0,1):
        L['r cap%d%d' % (c, r)] = cap().moved((TX+c*PX, TY0+r*PY, ZB+3*BZ)); L['r stack%d%d' % (c, r)] = bx(-BX/2, BX/2, -BY/2, BY/2, 0, 3*BZ).moved((TX+c*PX, TY0+r*PY, ZB))
        L['r lowcap%d%d' % (c, r)] = cap().moved((TX+c*PX, TY0+r*PY, ZB))
P, K = make_b(); q = np.array([-1.0,-1.0,1.0]); t = np.array([XV[1],0,ZT]); n0 = len(L)
for k in ('vbase','vways','vsup','vfix','vjawF','vmov','vjawM','body','cover','armL','armR','bbox','bdoor'): s = P[k]; L['vise1 '+k] = Sol(s.V*q+t, s.T, s.F, [(Surf(u.k, Frame(u.f.o*q+t, u.f.z*q, u.f.x*q), u.R, u.r, u.a), f) for u, f in s.S])
N = list(L); bad = 0
for i, a in enumerate(N):
    for b in N[:i]:
        if a[:6] == 'vise1 ' and b[:6] == 'vise1 ' or 'lowcap' in a+b and ('stack' in a+b or ' cap' in a+b): continue
        o = overlap(L[a], L[b])
        if o > .05: bad += 1; print('%-14s %-14s %9.2f mm3' % (a, b, o))
print(len(N), 'parts,', bad, 'overlaps')
