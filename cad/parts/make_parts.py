"""Everything that is said about the 37 made parts, from notes.py and the STEP files :
  ../../web/made.json, made.js and the list in ../../web/index.html   the parts page
  ../../docs/parts-and-stock.md and ../../step/PARTS_AND_STOCK.txt     material, smallest stock, finished size
Run it after make_step.py.   python3 make_parts.py"""
import json, re
from features import *
import brep as _br
from brep import Surf, Frame, Face
from notes import P as DEFS
from check import recs
import meshfile as X_
DIR = {'+X': (1,0,0), '-X': (-1,0,0), '+Y': (0,1,0), '-Y': (0,-1,0), '+Z': (0,0,1), '-Z': (0,0,-1)}
# what a drawn diameter means, part by part. T = thread, drawn at the tap drill. everything else is a plain hole
TAP = dict(B1={3.3: 'M4', 5.0: 'M6', 10.5: 'M12 x 1.5'}, B7={3.3: 'M4', 2.05: 'M2.5', 2.5: 'M3'}, B4={6.8: 'M8', 5.0: 'M6'}, B5={6.8: 'M8', 5.0: 'M6'}, B6={3.3: 'M4'}, S1={2.5: 'M3'}, G1={2.5: 'M3', 2.1: 'M2.5', 4.2: 'M5', 7.5: 'M8 x 0.5'}, G5={4.2: 'M5'}, G6={3.3: 'M4'}, G7={3.3: 'M4'}, G8={2.5: 'M3', 6.2: 'Tr8 x 2'}, C3={3.3: 'M4'}, C4={3.3: 'M4'}, C5={4.2: 'M5'}, C6={5.0: 'M6'}, C7={5.0: 'M6'}, C8={4.2: 'M5'}, C11={4.2: 'M5'})
NAME = {'T': 'top', 'B': 'bottom', 'F': 'front', 'K': 'back', 'L': 'left', 'R': 'right'}
fr = lambda x: ('%.3f' % x).rstrip('0').rstrip('.')
def frac(x):
    """1/8 steps (or 1/32) the way a saw list says it"""
    n = round(x*32); assert abs(n/32-x) < 1e-6, x; w, r = divmod(n, 32)
    if not r: return '%d' % w
    from math import gcd; g = gcd(r, 32); s = '%d/%d' % (r//g, 32//g); return '%d-%s' % (w, s) if w else s
def stock_text(d):
    s = d['stock']
    if s[0] == 'bar': return ' x '.join(frac(x) for x in s[1:])+' in'
    if s[0] == 'round': return ('8 mm' if abs(s[1]-8/25.4) < 1e-6 else '10 mm' if abs(s[1]-10/25.4) < 1e-6 else frac(s[1])+' in')+' round x '+frac(s[2])+' in'
    if s[0] == 'sheet': return '%s sheet, %s x %s in' % (s[1], frac(s[3]), frac(s[4]))
    if s[0] == 'print': return 'About 160 g of filament'
def hole_lines(k, S, M, lo, hi, cuts):
    """every round hole and bore, grouped. depths in inches from the side it is open to"""
    G = {}; tap = TAP.get(k, {}); H = maps(*load(k)[1:4:2], max(.12, ((hi-lo).prod()/30e6)**(1/3)))
    o, l0, n, HM = H; hh = max(.12, ((hi-lo).prod()/30e6)**(1/3))
    for o0, z, L_ in holes(S):
        ax = int(np.abs(z).argmax())
        if abs(z[ax]) < .999: continue
        # joined pieces that follow each other without a gap make one hole ; pieces apart are separate
        runs = [[L_[0]]]
        for q in L_[1:]: (runs[-1].append(q) if q[3] < runs[-1][-1][4]+.05 else runs.append([q]))
        for run in runs:
            a0, a1 = run[0][3], run[-1][4]; ends = []; brk = []
            for s, bot, i in ((1, a1, ax*2), (0, a0, ax*2+1)):              # open to the + side, to the - side ?
                c = o0+z*((a0+a1)/2); r = (run[-1][2] if s else run[0][1])/2; top = colmax(HM, i, l0, n, hh, c, max(r-1.5*hh, .3*r)); ends.append(top <= (a1 if s else -a0)+1.6*hh); e_ = o0+z*((a1+.9) if s else (a0-.9)); w_ = ((e_-l0)/hh).astype(int); w_ = np.clip(w_, 0, np.array(o.shape[::-1])-1); brk.append(not o[w_[2], w_[1], w_[0]])      # breaks into a pocket or out of the part ?
            same = len(runs) > 1 and len({round(q[0][1], 1) for q in runs}) == 1
            if same and run is not runs[0]: last.extend(q[5] for q in run); continue
            far = round(float((hi[ax]-(o0+z*a1)[ax])-((o0+z*a0)[ax]-lo[ax])), 1); far = 0 if abs(far) < 15 or same else 1 if far < 0 else -1
            key = (ax, far, tuple(ends) if not same else (True, True), tuple((q[0], round(q[1], 2), round(q[2], 2), round(q[4]-q[3], 1)) for q in run), same, all(brk)); last = [q[5] for q in run]; G.setdefault(key, []).append(last)
    out = []
    for (ax, far, (p, m), run, same, brk), faces in G.items():
        e = np.zeros(3); e[ax] = 1; b = M@e; j = int(np.abs(b).argmax()); side = {(0,1): 'R', (0,-1): 'L', (1,1): 'K', (1,-1): 'F', (2,1): 'T', (2,-1): 'B'}; sp, sm = side[(j, int(np.sign(b[j])))], side[(j, -int(np.sign(b[j])))]
        cyls = [q for q in run if q[0] == 'cyl']; cones = [q for q in run if q[0] == 'cone']; thr = p and m; 
        if not p and not m: frm = None
        elif thr:                                                         # through : the side with the wider end
            frm = sp if max(run[-1][1], run[-1][2]) > max(run[0][1], run[0][2])+.02 else sm if max(run[0][1], run[0][2]) > max(run[-1][1], run[-1][2])+.02 else (sp if far > 0 else sm) if far and (sp in cuts) == (sm in cuts) else sp if sp in cuts else sm if sm in cuts else sp if sp in 'TFR' else sm      # else the end on the outside of the part
        else: frm = sp if p else sm
        wall = sum(q[3] for q in run)
        if not cyls: txt = 'Dimple for the ball, %s mm across' % fr(max(max(q[1], q[2]) for q in cones)); d0 = 99
        else:
            c0 = min(cyls, key=lambda q: q[1]); i0 = run.index(c0); d0 = c0[1]; name = next((v for d, v in tap.items() if abs(d-d0) < .03), None); dp = lambda w: ('%.2f' if w > 2.6 else '%.3f') % (w/25.4)
            how = 'through both walls' if same else 'through' if thr or brk else None; txt = ('%s thread, %s' % (name, how+', %s mm drill' % fr(d0) if how else '%s mm drill %s in deep' % (fr(d0), dp(wall)))) if name else '%s mm %s, %s' % (fr(d0), 'hole' if d0 < 25 else 'bore', how or dp(wall)+' in deep')
            for part, sd in ((run[i0+1:], sp), (run[:i0][::-1], sm)):                # wider steps, seen from the side they are cut from
                big = [q for q in part if q[0] == 'cyl' and q[1] > d0+.05]; deep = 0; L2 = []
                for q in big[::-1]: deep += q[3]; L2.append('%s mm, %s in deep' % (fr(q[1]), dp(deep)))
                if L2: txt += '. From the %s: %s' % (NAME[sd], ', then '.join(L2))
            if cones: txt += ', countersunk' if max(max(q[1], q[2]) for q in cones) > d0*1.35 else ', chamfered'
        out.append(dict(q=len(faces), t=txt, v=frm or 'F', f=sorted(sum(faces, [])), d=d0))
    J = {}
    for r in out: (J[(r['t'], r['v'])].update(q=J[(r['t'], r['v'])]['q']+r['q'], f=sorted(J[(r['t'], r['v'])]['f']+r['f'])) if (r['t'], r['v']) in J else J.setdefault((r['t'], r['v']), r))
    out = list(J.values()); order = 'TBFKLR'; out.sort(key=lambda r: (order.index(r['v']), -r['q'], r['d'])); return out
def lay(S, d):
    up = np.array(DIR[d['up']], float); rt = np.array(DIR[d['right']], float); bk = np.cross(up, rt); M = np.array([rt, bk, up]); assert abs(np.linalg.det(M)-1) < 1e-9
    V = np.concatenate([f.mesh[0] for f in S.faces])@M.T; lo, hi = V.min(0), V.max(0); t = -np.array([(lo[0]+hi[0])/2, (lo[1]+hi[1])/2, hi[2]]); return M, t
def true_size(S, lo, hi):
    """finished size. the mesh cuts the corner on round faces, so take those from the radius"""
    lo, hi = lo.copy(), hi.copy()
    for f in S.faces:
        if f.surf.k not in ('cyl', 'cone') or not f.sense: continue
        ax = int(np.abs(f.surf.f.z).argmax())
        if abs(f.surf.f.z[ax]) < .9999: continue
        l = f.surf.f.loc(f.mesh[0]); r = f.surf.R if f.surf.k == 'cyl' else np.hypot(l[:,0], l[:,1]).max()
        for i in range(3):
            if i == ax: continue
            for v, s in ((hi, 1), (lo, -1)):
                e = f.surf.f.o[i]+s*r
                if 0 < s*(e-v[i]) < .04 and abs((f.mesh[0][:,i]*s).max()-s*v[i]) < .04: v[i] = e
    return hi-lo
def size_text(d, size):
    s = sorted(size); t = lambda x: '%.3f' % (x/25.4)
    if d['stock'][0] == 'round':
        a = [(abs(size[i]-size[j]), i, j) for i, j in ((0, 1), (0, 2), (1, 2))]; e, i, j = min(a)
        if e < .02: return '%s in round x %s in' % (t(max(size[i], size[j])), t(size[3-i-j]))
    return ' x '.join(t(x) for x in size)+' in'
SETS = {'Vise drive': 'Two sets, one for each vise.', 'Jaws and clamp sensor': 'Two sets, one for each vise.', 'Gripper': 'One set. Make two of the parts that sit on both jaws.', 'Trays': 'One tray for rough stock and one for finished parts.', 'Flip station': 'One, between the vises.'}
def page(M):
    """the tiles in web/index.html, between the two marks"""
    def tile(i, m):
        st = re.sub(r'[^ ]*\d-?\d*/\d+( in)?', lambda q: '<i>%s</i>' % q[0], m['stock'])
        return '<li data-part="%s"><div class="pic" style="background-position:%d%% %.4g%%"><canvas aria-hidden="true"></canvas></div><span class="rule" data-n="" aria-hidden="true"></span><button type="button" class="nm">%s<span>%d\u00a0x</span></button><p class="mat">%s</p><p class="st"><span>Min stock</span> %s</p></li>' % (m['id'], i % 5*25, i//5*100/7, m['n'], m['q'], m['mat']+(', '+m['alt'] if m['alt'] else ''), st)
    f = REPO+'/web/index.html'; s = open(f).read(); a = s.index('<!-- parts -->')+14; b = s.index('<!-- /parts -->')
    open(f, 'w').write(s[:a]+''.join('<section><h2>%s</h2><p>%s</p><ul class="lay">%s</ul></section>' % (g, t, ''.join(tile(i, m) for i, m in enumerate(M) if m['g'] == g)) for g, t in SETS.items())+s[b:])
def lists(M):
    mat = lambda m: m['mat']+(' ('+m['alt']+')' if m['alt'] else ''); tot = '%d parts, %d pieces.' % (len(M), sum(m['q'] for m in M)); say = 'Smallest stock that cleans up, the next standard size up from the finished part. Add what your jaws need.'
    L = ['# Parts to make', '', tot+' '+say, '', 'Sizes are in inches. The drawings are in millimeters, in [`step`](../step).', '']
    for g, t in SETS.items():
        L += ['## '+g, '', t, '', '| No. | Part | Make | Material | Min stock | Finished | How |', '|---|---|---:|---|---|---|---|']
        L += ['| %s | %s | %d | %s | %s | %s | %s |' % (m['id'], m['n'], m['q'], mat(m), m['stock'], m['fin'], m['how']+((', from the '+', '.join(NAME[c] for c in m['cuts'])) if m['cuts'] else '')) for m in M if m['g'] == g]+['']
    L += ['## What to look at', '', 'The same notes light up the faces they talk about on the [web page](../web).', '']; KIND = {'cut': 'Takes care', 'fit': 'Has to fit', 'save': 'Could be easier'}
    for m in M:
        if m['notes']: L += ['**%s %s**' % (m['id'], m['n']), '']+['- %s: %s' % (KIND[n['k']], n['t']) for k in KIND for n in m['notes'] if n['k'] == k]+['']
    open(REPO+'/docs/parts-and-stock.md', 'w').write('\n'.join(L).rstrip()+'\n')
    T = ['PARTS AND STOCK                                                                        19 December 2026', '', say, 'Finished sizes in inches.', '']; row = '%-4s %-23s %4s  %-28s %-33s %s'
    for g in SETS: T += ['', g.upper(), row % ('No.', 'Part', 'Make', 'Material', 'Min stock', 'Finished')]+[(row % (m['id'], m['n'], m['q'], mat(m), m['stock'], m['fin'].replace(' in round', ' round').removesuffix(' in'))).rstrip() for m in M if m['g'] == g]
    open(REPO+'/step/PARTS_AND_STOCK.txt', 'w').write('\n'.join(T+['', tot])+'\n')
if __name__ == '__main__':
    o = X_.Out(); o.TWIN = {}; info = []
    for d in DEFS:
        k = d['k']; S, V, N, T = load(k); M, t = lay(S, d); R0 = recs(S); lo0, hi0 = V.min(0), V.max(0); cl = _br.edge_class(S); hl = hole_lines(k, S, M, lo0, hi0, d['cuts'])
        V2 = V@M.T+t; N2 = N@M.T; fc = []; st = []
        for f in S.faces:
            g = Face(Surf(f.surf.k, Frame(M@f.surf.f.o+t, M@f.surf.f.z, M@f.surf.f.x), f.surf.R, f.surf.r, f.surf.a), f.sense, f.loops); g.mesh = (f.mesh[0]@M.T+t, f.mesh[1]@M.T, f.mesh[2]); g.rng = f.rng; g.full = f.full; fc.append(X_.face_rec(g))
        for e, c in zip(S.edges, cl):
            if c == 'seam' or e.seam: continue
            st.append((c != 'smooth', e.p@M.T+t))
        o.add(k, V2, N2, T, fc, st); size = np.abs(M)@true_size(S, V.min(0), V.max(0)); assert np.abs(size-(V2.max(0)-V2.min(0))).max() < .05, k; vol = _br.volume(V2, T); s = d['stock']; sv = (math.pi/4*s[1]**2*s[2] if s[0] == 'round' else np.prod(s[2:] if s[0] == 'sheet' else s[1:]))*25.4**3
        notes = [dict(k=q[0], t=q[1].replace('{chips}', '%.0f' % (100*(1-vol/sv))), v=q[3], f=[r.j for r in R0 if q[2](r)]) for q in d['notes']]; assert all(n['f'] for n in notes)
        info.append(dict(id=k, n=d['n'], g=d['g'], q=d['q'], mat=d['mat'], alt=d.get('alt'), stock=stock_text(d), keep=d.get('keep'), how=d['how'], cuts=d['cuts'], size=[round(float(x), 2) for x in size], fin=size_text(d, size), vol=round(vol, 1), notes=notes, holes=[{a: h[a] for a in ('q','t','v','f')} for h in hl], file=os.path.basename(FILES[k])))
        print('%-3s %-22s %s  %s' % (k, d['n'], stock_text(d), ' x '.join('%.2f' % (x/25.4) for x in size)))
        for h in hl: print('       %2d x %s  [%s]' % (h['q'], h['t'], NAME[h['v']]))
    o.write(REPO+'/web/made.json')
    with open(REPO+'/web/made.js', 'w') as f: f.write('// The 37 made parts: what each is, its material and stock, what to look at and its holes. The solids are in made.json, lying the way they are drawn here.\n// Written by cad/parts/make_parts.py. k: cut = takes care, fit = has to fit, save = could be easier. v: the side to look from. f: numbers of the faces to light up.\nexport const MADE = [\n'+',\n'.join('  '+json.dumps(x, ensure_ascii=False) for x in info)+'\n];\n')
    page(info); lists(info)
