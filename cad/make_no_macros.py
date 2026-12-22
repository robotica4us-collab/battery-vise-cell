"""Writes the version without macros : runs the macro programs on the simulated control and writes down every plain block it carries out, with the numbers filled in.
Every order to the relay box becomes a small program of its own. Change the blank in cell.py and in the settings program first, then run this.   python3 make_no_macros.py"""
import re, os, shutil, glob
import cellsim as cs, haas, onumbers as N
from haas import Haas
REC = []; NOTE = {N.CAP_OFF: {1.0: 'RIGHT TRAY: CAP OFF', 2.0: 'LEFT TRAY: CAP OFF'}, N.CAP_ON: {1.0: 'RIGHT TRAY: CAP BACK ON', 2.0: 'LEFT TRAY: CAP BACK ON'}, N.LOAD: {1.0: 'LOAD VISE 1', 2.0: 'LOAD VISE 2'}, N.UNLOAD: {1.0: 'TAKE THE PART OUT OF VISE 1', 2.0: 'TAKE THE PART OUT OF VISE 2'}, N.FLIP: 'TURN THE PART OVER', N.FAN: 'CHIP FAN', N.INTO_LEFT: 'PART INTO THE LEFT TRAY', N.TAKE: 'TAKE THE TOP BLANK', N.SWAP: 'SWAP THE TRAYS'}
ORD = ['TRIES OUT THE WIRING', 'VISE 1 CLAMP', 'VISE 1 OPEN', 'VISE 2 CLAMP', 'VISE 2 OPEN', 'GRIP', 'LET GO', 'CLOSE FOR THE CAROUSEL']
def num(v):
    t = '%.4f' % v; t = t.rstrip('0'); t = '0' if t in ('-0.', '0.') else t; return t
class Rec(Haas):
    quiet = 0
    def run(s, n, local=None):
        if n == N.SETTINGS: s.quiet += 1; r = super().run(n, local); s.quiet -= 1; return r
        if n == N.ORDER:
            c = int(round(s.loc[-1][3])); REC.append('M98 P%d (%s)' % (N.ORDERS+c, ORD[c])); s.quiet += 1; r = super().run(n, local); s.quiet -= 1; return r
        if n in (N.OP1, N.OP2): REC.append('M98 P%d (YOUR OP %d IN VISE %d)' % (n, n-N.OP1+1, n-N.OP1+1)); s.quiet += 1; r = super().run(n, local); s.quiet -= 1; return r
        if n in NOTE:
            q = NOTE[n]; a = s.loc[-1].get(20, s.loc[-1].get(1)); REC.append('('+(q if isinstance(q, str) else q[a])+')')
        return super().run(n, local)
    def block(s, t, raw):
        r = super().block(t, raw)
        if s.quiet or re.match(r'(IF|GOTO|#|G65|O\d|M9[789])', t) or re.match(r'G103', t): return r
        W = s.words(t); o = []; c = re.search(r'\((.*)\)', raw); c = ' ('+c.group(1)+')' if c and 'M00' in t else ''
        for L, v in W:
            if L in 'GM': o.append(L+v); continue
            x = s.val(v)
            if L == 'P' and 'G154' in t or L in 'TS': o.append(L+'%d' % round(x))
            elif L == 'H': o.append('H%d' % round(x))
            else: o.append(L+num(x))
        REC.append(' '.join(o)+c); return r
def build(out=cs.GC+'no_macros', src=cs.GC+'with_macros', orders=None):
    haas_old = cs.Haas; cs.Haas = Rec; REC.clear()
    c, h = cs.play(src, blanks=12, probe=False); cs.Haas = haas_old; assert c.gone == 12
    i = next(k for k, l in enumerate(REC) if l.startswith('(SWAP')); body = [l for l in REC[:i] if not l.startswith('M130') and 'START YOURSELF' not in l]; L = ['%', N.name(N.PLAIN)+' (VISE CELL WITHOUT MACROS. 12 BLANKS, %s X %s X %s IN)' % tuple('%g' % (v/25.4) for v in (cs.BX, cs.BY, cs.BZ)), '(START WITH BOTH VISES EMPTY, RIGHT TRAY FULL, LEFT TRAY EMPTY, ALL CAPS ON)', '(IT CANNOT REMEMBER WHERE IT WAS. AFTER A STOP, FINISH BY HAND AND START OVER)', 'M00 (CHECK: VISES EMPTY, RIGHT TRAY FULL, LEFT TRAY EMPTY, CAPS ON)']; n = 0
    for l in body:
        if l == 'T20 M06': n += 1; L.append('N%d (ROUND %d)' % (n*10, n))
        L.append(l)
    L += ['G53 G00 Z0', 'M30 (DONE. SWAP THE TRAYS)', '%']; shutil.rmtree(out, ignore_errors=True); os.makedirs(out); wr = lambda k, t: open('%s/%s.nc' % (out, N.name(k)), 'w', newline='').write('\r\n'.join(t)+'\r\n'); wr(N.PLAIN, L)
    for c_ in range(8):
        if orders: wr(N.ORDERS+c_, orders(c_)); continue
        b = [c_ >> k & 1 for k in (2, 1, 0)]; off = ['M69 P115', 'M69 P112', 'G04 P0.06']; t = ['%', '%s (%s)' % (N.name(N.ORDERS+c_), ORD[c_])]+off+['M59 P115', 'G04 P0.06', 'M59 P112', 'G04 P0.06']+off
        for x in b: t += ['M59 P%d' % (112 if x else 115), 'G04 P0.06']+off
        wr(N.ORDERS+c_, t+['M29 P114 (GO, AND WAIT FOR THE FINISH SIGNAL)', 'M99', '%'])
    for k in (N.OP1, N.OP2): shutil.copy(src+'/%s.nc' % N.name(k), out)
    return L
if __name__ == '__main__':
    L = build(); print(len(L), 'lines,', sum(len(l)+2 for l in L), 'bytes'); print('\n'.join(L[:74]))
    c, h = cs.play(cs.GC+'no_macros', main=N.PLAIN); print('plain version : finished', sum(o.kind == 'part' and o.stage == 2 and o.p[0] < -300 for o in c.objs), 'of 12, %d orders, %.1f min' % (len(c.orders), c.t/60))
