"""The plan of the table in the manual, to scale, with every place taken from cell.py : ../docs/img/table-plan.svg, and the same drawing in ../web/index.html.   python3 make_plan.py"""
import re, html
from cell import *
S, CX, Y0, W, H = 6.55, 179.0, 152.0, 358, 220                  # pixels an inch, middle of the table, front edge, size
px = lambda x: CX+x/IN*S
py = lambda y: Y0-y/IN*S
INK, HOT, SOFT, LINE, FIELD, PAPER = 'currentColor', 'var(--hot)', 'var(--soft)', 'var(--line)', 'var(--field)', 'var(--paper)'
LABEL = 'Plan of the table seen from above, to scale. From left to right: finished tray, vise 2, flip shoe, vise 1, rough tray. A tool setter stands in the back left corner. Dots mark the five work offsets.'
def box(lo, hi, f=FIELD, sw=1.25, r=1): return '<rect x="%.4g" y="%.4g" width="%.4g" height="%.4g" rx="%g" fill="%s" stroke="%s" stroke-width="%g"/>' % (px(lo[0]), py(hi[1]), (hi[0]-lo[0])/IN*S, (hi[1]-lo[1])/IN*S, r, f, INK, sw)
def ln(a, b, w, c=INK): return '<path d="M%.5g %.5gL%.5g %.5g" stroke="%s" stroke-width="%g"/>' % (*a, *b, c, w)
def txt(x, y, s, a='middle', size=12.5, w=500, c=INK): return '<text x="%.5g" y="%.5g" text-anchor="%s" font-size="%g" font-weight="%d" fill="%s">%s</text>' % (x, y, a, size, w, c, s)
def plan():
    sl = [68.6+80.0*k for k in range(5)]; o = [box((-660.4, 0), (660.4, 457.2), 'none', 1.5)]+[ln((px(-660.4), py(y)), (px(660.4), py(y)), 1, LINE) for y in sl]
    P, K = make_b(); f = np.array([-1.0, -1.0, 1.0]); tr = tray(); at = np.array([TX, TY0, 0]); b2 = lambda s: (s if isinstance(s, Sol) else s.weld()).box()
    for i in (1, 2):
        t = np.array([XV[i], 0, ZT]); q = lambda k: sorted_box(*b2(P[k]), f, t); v = [q(k) for k in ('vbase', 'vways', 'vsup')]; o.append(box((min(a[0][0] for a in v), max(0, min(a[0][1] for a in v))), (max(a[1][0] for a in v), max(a[1][1] for a in v))))
        j = q('jbody'); b = q('body'); d = q('bdoor'); o += [box(j[0], j[1], r=2), box((d[0][0], d[0][1]), (d[1][0], 0)), box((XV[i]-99, b[0][1]), b[1], r=2)]                                    # joint, battery end, housing
        o += [box((XV[i]-BX/2, YJ-BY), (XV[i]+BX/2, YJ), PAPER, r=0)]+[ln((px(XV[i]-76.2), py(y)), (px(XV[i]+76.2), py(y)), 3) for y in (YJ, YJ-BY)]
    for put, w in ((lambda s: s, wall(1)), (left, wall(-1))):
        T = lambda s: put(s.moved(tuple(at))).box(); lo, hi = T(tr['pan']); o.append(box(lo, hi)); lo, hi = T(tr['handle']); o.append(box(lo, hi, 'none'))
        for c in (0, 1):
            for r in (0, 1): lo, hi = put(bx(-BX/2, BX/2, -BY/2, BY/2, 0, 1).moved((TX+c*PX, TY0+r*PY, 0))).box(); o.append(box(lo, hi, PAPER, r=0))
        lo, hi = w.box(); x = (lo[0]+hi[0])/2; o.append(ln((px(x), py(lo[1])), (px(x), py(hi[1])), 2.5, SOFT))
    lo, hi = flip_parts()['fbase'].box(); o += [box(lo, hi), ln((px(-38.5), py(FLIP[1])), (px(51), py(FLIP[1])), 2.5)]
    x, y, r, _ = SETTER; o += ['<circle cx="%.4g" cy="%.4g" r="%.4g" fill="%s" stroke="%s" stroke-width="1.25"/>' % (px(x), py(y), r/IN*S, PAPER, INK), ln((px(x), 29), (px(x), py(y+r)), 1.25), txt(8, 24, 'tool setter', 'start')]
    for n, x, y in (('P21', TX, TY0), ('P22', XV[1], YJ), ('P23', FLIP[0], FLIP[1]), ('P24', XV[2], YJ), ('P25', -TXL, TYL)):
        low = n in ('P21', 'P25'); o += ['<circle cx="%.5g" cy="%.5g" r="4.5" fill="%s"/>' % (px(x), py(y), HOT), ln((px(x), 176 if low else 29), (px(x), py(y)+(5 if low else -5)), 1.25, HOT), txt(px(x), 190 if low else 24, n, size=14, w=700, c=HOT)]
    o += [txt(px(TX+PX/2+50), 212, 'rough tray'), txt(px(-TXL-PX/2-20), 212, 'finished tray'), txt(px(XV[1]), 212, 'vise 1, Op 1'), txt(px(XV[2]), 212, 'vise 2, Op 2'), txt(CX, py(138.6)+14, 'flip')]
    return '<svg viewBox="0 0 %d %d" role="img" aria-label="%s" fill="none" stroke-linejoin="round" font-family="inherit"><defs></defs><g fill="none">%s</g></svg>' % (W, H, LABEL, ''.join(o))
def sorted_box(lo, hi, f, t): a, b = lo*f+t, hi*f+t; return np.minimum(a, b), np.maximum(a, b)
if __name__ == '__main__':
    REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); s = plan(); p = REPO+'/web/index.html'; h = open(p).read(); m = [q for q in re.finditer(r'<svg.*?</svg>', h, re.S) if 'Plan of the table' in q[0]]; assert len(m) == 1; open(p, 'w').write(h[:m[0].start()]+s+h[m[0].end():])
    for k, v in {'--hot': '#8a4e0c', '--soft': '#54645b', '--line': '#b9c6be', '--field': '#e8eeea', '--paper': '#ffffff'}.items(): s = s.replace('var(%s)' % k, v)
    s = s.replace('currentColor', '#16211b').replace('font-family="inherit"', 'font-family="system-ui, -apple-system, Segoe UI, Helvetica, Arial, sans-serif"').replace('<svg viewBox="0 0 %d %d"' % (W, H), '<svg xmlns="http://www.w3.org/2000/svg" width="%g" height="%g" viewBox="-10 -10 %d %d"' % ((W+20)*1.6, (H+20)*1.6, W+20, H+20))
    i = s.index('>')+1; open(REPO+'/docs/img/table-plan.svg', 'w').write(s[:i]+'<rect x="-10" y="-10" width="%d" height="%d" fill="#ffffff"/>' % (W+20, H+20)+s[i:]+'\n'); print('plan of the table written, %d bytes' % len(s))
