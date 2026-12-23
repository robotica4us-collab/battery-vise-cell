"""do any fixed parts of the cell run into each other ? every pair, exact, with both tray stations, both vises with their drives, and a tool setter in the back left corner.
Four overlaps are right: the end stops' screws sit in threads. Also: does the left tray get past the tool setter on its way out ?   python3 check_fixtures.py"""
from cell import *
tr = tray(); L = {'table': table(), **flip_parts(), 'shoe': shoe().moved(np.array(FLIP)), 'tool setter': setter()}
for nm, side, put in (('r', 1, lambda s: s), ('l', -1, left)):
    L.update({'%s %s' % (nm, k): v for k, v in frame(side).items()}); L[nm+' wall'] = wall(side); T = lambda s, x=0, y=0, z=0: put(s.moved((TX+x, TY0+y, z))); L[nm+' pan'] = T(tr['pan']); L[nm+' handle'] = T(tr['handle'])
    for k, (x, y) in enumerate(BARS): L['%s bar%d' % (nm, k)] = T(tr['bar1'], x-BARS[0][0], y-BARS[0][1])
    for k, (x, y) in enumerate(rods()): L['%s rod%d' % (nm, k)] = T(rod(), x, y)
    for c in (0,1):
        for r in (0,1):
            L['%s cap%d%d' % (nm, c, r)] = T(cap(), c*PX, r*PY, ZB+3*BZ); L['%s stack%d%d' % (nm, c, r)] = T(bx(-BX/2, BX/2, -BY/2, BY/2, 0, 3*BZ), c*PX, r*PY, ZB); L['%s lowcap%d%d' % (nm, c, r)] = T(cap(), c*PX, r*PY, ZB)
P, K = make_b(); q = np.array([-1.0,-1.0,1.0])
for i in (1, 2):
    t = np.array([XV[i],0,ZT])
    for k in ('vbase','vways','vsup','vfix','vjawF','vmov','vjawM','body','cover','bdoor','bplug','port','button'): s = P[k]; s = s if isinstance(s, Sol) else s.weld(); L['vise%d %s' % (i, k)] = Sol(s.V*q+t, s.T, s.F, [(Surf(u.k, Frame(u.f.o*q+t, u.f.z*q, u.f.x*q), u.R, u.r, u.a), f) for u, f in s.S])
# a tray on its way out through the side window : nothing may stand in its path
for nm, side, d in (('r', 1, 1), ('l', -1, -1)):
    lo = np.min([L[nm+' '+k].box()[0] for k in ('pan', 'cap00', 'cap11', 'cap01', 'cap10', 'handle')], 0); hi = np.max([L[nm+' '+k].box()[1] for k in ('pan', 'cap00', 'cap11', 'cap01', 'cap10', 'handle')], 0); w = L['tool setter'].box(); gap = max(w[0][1]-hi[1], lo[1]-w[1][1]); print('%s tray : y %.1f to %.1f, %s' % ({'r': 'right', 'l': 'left'}[nm], lo[1], hi[1], 'goes past the tool setter with %.1f mm to spare' % gap if d < 0 else 'the tool setter is on the other side')); assert d > 0 or gap > 5
def shared(a, b):
    """volume two parts share. faces that lie exactly on each other can stop the solid cutter, then one part is nudged by a ten thousandth"""
    for d in (0, 1, -1, 2, 5):
        try: return overlap(a, b.moved(np.array([1.1,.7,.9])*1e-4*d) if d else b)
        except RuntimeError: pass
    raise RuntimeError('boolean failed')
N = list(L); bad = 0
for i, a in enumerate(N):
    for b in N[:i]:
        if a[:4] == 'vise' and a[:6] == b[:6] or 'lowcap' in a+b and ('stack' in a+b or ' cap' in a+b): continue
        o = shared(L[a], L[b])
        if o > .05: bad += 1; print('%-14s %-14s %9.2f mm3' % (a, b, o))
print(len(N), 'parts,', bad, 'overlaps')
