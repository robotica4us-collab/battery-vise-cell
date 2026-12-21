"""does every note point at real faces, and is every stock size big enough ? prints what the page will say"""
from load import *
import brep as _br
from notes import P
class Q: pass
def recs(S, N=None):
    out = []
    for j, f in enumerate(S.faces):
        q = Q(); p = f.mesh[0]; q.j = j; q.k = f.surf.k; q.R = f.surf.R; q.hole = not f.sense; q.full = bool(f.full); q.lo = p.min(0); q.hi = p.max(0); q.c = (q.lo+q.hi)/2; q.n = f.surf.f.z*(1 if f.sense else -1)
        if q.k == 'cone': l = f.surf.f.loc(p); q.R = np.hypot(l[:,0], l[:,1]).max()
        out.append(q)
    return out
def need(d, stock, keep):
    """finished size d (inches, sorted) against the stock : (what is left over on each side pair)"""
    if stock[0] in ('bar', 'print'): s = sorted(stock[1:]); return [(a, b, b-a) for a, b in zip(sorted(d), s)]
    if stock[0] == 'sheet': s = sorted(stock[2:]); return [(a, b, b-a) for a, b in zip(sorted(d), s)]
    return None
if __name__ == '__main__':
    assert [p['k'] for p in P] and len({p['k'] for p in P}) == 37 and {p['k'] for p in P} == set(ORDER); tot = 0
    for p in P:
        S, V, N, T = load(p['k']); d = (V.max(0)-V.min(0))/25.4; R = recs(S); tot += p['q']; st = p['stock']; line = ''
        vol = _br.volume(V, T)/25.4**3
        if st[0] == 'round':
            ax = int(np.argmin([abs(d[(i+1) % 3]-d[(i+2) % 3]) for i in range(3)])) if p['k'] != 'B6' else 1; c = (V.max(0)+V.min(0))/2; o = [i for i in range(3) if i != ax]; cc = c.copy()
            if p['k'] == 'B6': cc = np.array([-69.5, 0, 0])
            dia = 2*np.hypot(V[:,o[0]]-cc[o[0]], V[:,o[1]]-cc[o[1]]).max()/25.4; line = 'dia %.3f in %.3f left %.3f  long %.3f in %.3f left %.3f' % (dia, st[1], st[1]-dia, d[ax], st[2], st[2]-d[ax]); sv = math.pi/4*st[1]**2*st[2]
        else: L = need(d, st, p.get('keep')); line = '  '.join('%.3f in %.3f left %.3f' % q for q in L); sv = np.prod(sorted(st[2:] if st[0] == 'sheet' else st[1:]))
        print('%-4s %-24s x%-2d %-26s %s   chips %.0f%%  keep %s' % (p['k'], p['n'], p['q'], p['mat'], line, 100*(1-vol/sv), p.get('keep', '-')))
        for kind, text, sel, side in p['notes']:
            hit = [q for q in R if sel(q)]; print('       %-5s %2d faces %s  %s' % (kind, len(hit), '' if hit else '<<<<<<<< NOTHING', text.replace('{chips}', '%.0f' % (100*(1-vol/sv)))[:110]))
    print(tot, 'pieces')
