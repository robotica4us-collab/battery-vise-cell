"""3D print files for every part, from the STEP files.   python3 make_print.py      writes ../print. Takes five minutes
                                                          python3 make_print.py camera    only the camera box
  one STL a part, standing the way it prints with the least support
  the parts that are longer than a normal printer also come cut in two or four, with jigsaw tabs to glue them
  stand-ins for the bought parts, and the list with weights and prices in ../print/README.md
Threads stay at the tap drill, as in the STEP files. Tap them after printing."""
import os, sys, struct, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'parts'))
from load import *                                              # load(), solidkit, FILES, ORDER, REPO
from reach import vox
import brep as _br
from scipy import ndimage as nd
OUT = os.path.join(REPO, 'print'); BED = 250.0                  # longest side that still counts as a normal printer
GROUP = {'B': '1_vise_drive', 'S': '2_jaws_and_sensor', 'G': '3_gripper', 'C': '4_trays_and_flip'}
PETG = 1.27                                                     # g/cm3
REAL = ('C1', 'S3', 'G2', 'B6'); BUY = {'C4': '8 mm steel rod', 'C10': '2 mm sheet', 'C13': '10 mm steel rod', 'G11': 'Tr8 x 2 screw'}
GAP = 0.15                                                      # room round a tab, a side

# ---------------------------------------------------------------- which way up
UPS = [(2,1), (2,-1), (1,1), (1,-1), (0,1), (0,-1)]
def turned(V, ax, s):
    """the part with side (ax, s) up, long side along X, standing on Z = 0"""
    u, v = [(1,2), (2,0), (0,1)][ax]; W = V[:, [u, v, ax]].copy()
    if s < 0: W[:, 2] *= -1; W[:, 1] *= -1
    d = W.max(0)-W.min(0)
    if d[1] > d[0]+.01: W = np.c_[W[:,1], -W[:,0], W[:,2]]
    return W-W.min(0)
def support(V, T):
    """how much support it takes (cm3) and how much of it touches the bed (cm2), on a grid"""
    d = V.max(0)-V.min(0); h = max(.6, float((d.prod()/1.2e6)**(1/3))); o, lo, n = vox(V, T, h, 1); o = o > 0; k0 = int(np.argmax(o.any((1,2)))); o = o[k0:]
    need = np.zeros(o.shape[1:], bool); tot = 0; w = max(3, int(round(8/h))); ring = np.ones((3,3), bool)
    for k in range(len(o)-1, 0, -1):
        hang = o[k] & ~nd.binary_dilation(o[k-1], ring)
        if hang.any(): hang = nd.binary_opening(hang, np.ones((w, w), bool)) if w > 1 else hang      # a printer bridges 8 mm
        need = (need | hang) & ~o[k-1]; tot += int(need.sum())
    return tot*h**3/1000, float(o[0].sum())*h*h/100
def best(V, T, name):
    """least support first. a tall thin one, or one that stands on nothing, loses"""
    R = []
    for ax, s in UPS:
        W = turned(V, ax, s); d = W.max(0); sup, bed = support(W, T); foot = d[0]*d[1]/100
        R.append((sup+.012*d[2]+(3 if bed < .12*foot else 0)+(4 if d[2] > 2.5*d[1] else 0)+(1000 if max(d[:2]) > 460 else 0), (ax, s), sup, bed))
    R.sort(key=lambda r: r[0]); return R[0][1:]
HAND = {'B3': (1,-1), 'C9': (2,-1), 'G5': (2,-1), 'E10': (1,1)}  # part -> (axis, side) that goes up, where a person knows better : hub on its closed end, pin on its head, teeth up
BOX = {'E1': ('Housing', 1, 'to try it out. Use aluminum later, it carries the heat away'), 'E2': ('Back cover', 1, 'yes'), 'E3': ('Camera arm', 1, 'yes'), 'E4': ('Arm lid', 1, 'yes'), 'E5': ('Camera cover', 1, 'yes'), 'E6': ('SD card cover', 1, 'yes'),
       'E7': ('Display bar', 2, 'yes'), 'E8': ('Finger block', 1, 'to try it out'), 'E9': ('Servo cover', 1, 'yes'), 'E10': ('Plunger', 1, 'to try it out. Acetal slides better'), 'E11': ('Button cap, green', 1, 'yes'), 'E12': ('Lever', 1, 'to try it out')}

# ---------------------------------------------------------------- cutting the long ones
def split(S, u, at, thru, tabs, wide=12.0, deep=7.0, flare=2.0):
    """cut a solid across axis u at 'at'. thru : the axis the tabs go straight through, tabs : where they sit on the third axis"""
    v = 3-u-thru; lo, hi = S.box(); lo = lo-6; hi = hi+6
    def region(g):                                              # everything on the low side, tabs included, grown by g
        p = [(lo[u], lo[v]), (at+g, lo[v])]
        for t in sorted(tabs): a, b = wide/2+g, wide/2+flare+g; p += [(at+g, t-a), (at+deep+g, t-b), (at+deep+g, t+b), (at+g, t+a)]
        p += [(at+g, hi[v]), (lo[u], hi[v])]; z = np.eye(3)[thru]; x = np.eye(3)[u]; y = np.cross(z, x); s = 1 if y[v] > 0 else -1
        return prism(z*lo[thru], tuple(z), tuple(x), [poly([(a, s*b) for a, b in p])], hi[thru]-lo[thru])
    return common(S, region(0.0)), cut(S, region(GAP))
def pieces(k, S):
    if k == 'C2': a, b = split(S, 0, 440.65, 2, [90, 145, 175, 285, 340], 11, 6.5); return [q for h in (a, b) for q in split(h, 1, 240.9, 2, [320, 400] if h is a else [480, 560], 14, 5.5, 1.5)]
    if k in ('C6', 'C7'): lo, hi = S.box(); return split(S, 0, 400.0, 2, [(lo[1]+hi[1])/2+(8 if k == 'C6' else -8)], 12, 9)
    if k == 'C14': return split(S, 0, -424.0, 2, [-15.0], 12, 9)
    if k == 'C8': return split(S, 1, 200.0, 0, [12.0], 9, 8)
    if k == 'C10': return split(S, 1, 212.0, 0, [30, 75, 120], 14, 9, 2.5)

# ---------------------------------------------------------------- files
def write(path, V, T, head):
    os.makedirs(os.path.dirname(path), exist_ok=True); A = V[T].astype(np.float64); N = np.cross(A[:,1]-A[:,0], A[:,2]-A[:,0]); l = np.linalg.norm(N, axis=1); ok = l > 1e-9; A = A[ok]; N = N[ok]/l[ok][:,None]
    r = np.zeros(len(A), np.dtype([('n', '<f4', 3), ('v', '<f4', (3,3)), ('a', '<u2')])); r['n'] = N; r['v'] = A
    with open(path, 'wb') as f: f.write(head.encode('ascii')[:80].ljust(80)); f.write(struct.pack('<I', len(r))); f.write(r.tobytes())
def tight(V, T):
    q = np.round(V*2e4).astype(np.int64); _, i = np.unique(q, axis=0, return_inverse=True); t = i.ravel()[T]; t = t[(t[:,0] != t[:,1]) & (t[:,1] != t[:,2]) & (t[:,0] != t[:,2])]
    e = np.concatenate([t[:, [0,1]], t[:, [1,2]], t[:, [2,0]]]); a = np.sort(e, 1); _, c = np.unique(a, axis=0, return_counts=True); return bool((c == 2).all())
def plastic(V, T, walls=1.26, caps=1.0, fill=.15):
    """cm3 of filament : three outlines, five layers top and bottom, 15% inside. on a grid"""
    d = V.max(0)-V.min(0); h = max(.32, float((d.prod()/9e6)**(1/3))); o, lo, n = vox(V, T, h, 2); o = o > 0; full = o.sum()*h**3/1000
    side = nd.distance_transform_edt(o, sampling=(1e3, h, h))-h/2; up = nd.distance_transform_edt(o, sampling=(h, 1e3, 1e3))-h/2; core = (side > walls) & (up > caps); inside = core.sum()*h**3/1000
    return full, full-inside*(1-fill)
def together(a, *L):
    """stand-ins are only for looks : if the numbers fall on an awkward spot, try again with the pieces a thousandth of a millimeter over"""
    for k in range(12):
        try: return fuse(a, *[q.moved(np.array((1.1,.7,.9))*k*1e-3) for q in L])
        except RuntimeError: pass
    raise RuntimeError('the dummy does not come together')
def dummies():
    """stand-ins for the bought parts that fill the housings, so a printed drive or gripper can be put together without them"""
    from model2 import make_b, make_g
    P, K = make_b(); w = lambda s: s if isinstance(s, Sol) else s.weld(); JY = K['JY']; fill = K['turn']((0,JY,0), K['Y'], [(5.15,7.5),(20.5,7.5),(20.5,9.6),(5.15,9.6)])
    yield 'robot_joint_DM-J6248P', 2, together(w(P['jbody']), fill, w(P['jstar']), w(P['jring']))
    yield 'drive_battery_pack', 2, w(P['pack'])
    yield 'controller_ATOM_on_CAN_base', 3, together(w(P['canb']), K['bx'](-81.9, -58.1, 15.0, 24.6, -23.9, -.1, 1.5), K['bx'](-80, -60, 15.0, 22.6, 6, 22, .6))
    P, K = make_g(); yield 'gripper_joint', 1, w(P['gmot']); yield 'gripper_battery_pack', 1, w(P['gpack'])
def slug(t): return ''.join(c if c.isalnum() else '_' for c in t).strip('_').lower().replace('__', '_')
def grams(r): return (r['use']+.15*r['sup'])*PETG
def readme(R, DEFS):
    inch = lambda d: ' x '.join('%.1f' % (x/25.4) if x >= 25.4 else '%.2f' % (x/25.4) for x in d); E = [r for r in R if r['id'] in BOX]; R = [r for r in R if r['id'] not in BOX]; full = [r for r in R if r['id'] != 'dummy' and not r.get('piece')]
    ebox = '\n'.join('| %s | %s | %d | %s | %s | %s |' % (r['id'], BOX[r['id']][0], r['q'], inch(r['size']), '%.0f' % grams(r) if grams(r) >= 1 else 'under 1', BOX[r['id']][2]) for r in E); elb = sum(r['q']*grams(r) for r in E)/453.6; cutup = {r['id'] for r in R if r.get('piece')}
    rows = ['| %s | %s | %d | %s | %s | %s |' % (r['id'], DEFS[r['id']]['n']+(' (also cut in %d)' % len([q for q in R if q['id'] == r['id'] and q.get('piece')]) if r['id'] in cutup else ''), r['q'], inch(r['size']), '%.0f' % grams(r) if grams(r) >= 1 else 'under 1', 'yes' if r['id'] in REAL else 'buy '+BUY[r['id']] if r['id'] in BUY else 'fit check only') for r in full]
    dm = ['| %s | %d | %s | %.0f |' % (os.path.basename(r['file'])[6:].rsplit('_x', 1)[0].replace('_', ' '), r['q'], inch(r['size']), grams(r)) for r in R if r['id'] == 'dummy']; t = README % dict(ebox=ebox, elb=elb, en=sum(r['q'] for r in E), n=len(full), p=sum(r['q'] for r in full), rows='\n'.join(rows), dm='\n'.join(dm), lb=sum(r['q']*grams(r) for r in R if r['id'] != 'dummy' and not (r['id'] in cutup and not r.get('piece')))/453.6, vol=sum(r['q']*r['vol'] for r in full)/1000)
    open(os.path.join(OUT, 'README.md'), 'w').write(t)
README = """# 3D print files

Every part of the build as an STL file, %(n)d parts and %(p)d pieces, and the camera box. Millimeters. The number after the x in a file name is how many to print. They stand the way they print with the least support.

**The parts in folders 1 to 5 are for checking fit and for showing.** They are the metal parts as plastic. Don't clamp, lift or cut with them. They break. Never put the printed shank in the spindle.

| Folder | What is in it |
|---|---|
| `0_print_this_first` | the fit gauge for the vise drive. Try it on the vise before you order anything else |
| `1_vise_drive` to `4_trays_and_flip` | the parts, whole |
| `5_long_parts_cut_to_fit_a_10_inch_printer` | the six parts longer than 10 in, cut in two or four with jigsaw tabs. Print these instead of the whole ones, and glue them |
| `6_dummies_of_bought_parts` | stand-ins for the motors, batteries and controllers, so a printed drive goes together without buying them |
| `7_camera_box` | the camera box on top of the Haas's control, %(en)d pieces. A first draft: check the sizes of your control before you print it |
| [`8_vise_drive_for_a_10_inch_printer`](8_vise_drive_for_a_10_inch_printer) | the vise drive drawn again for filament: the clamp arms are part of the housing, no supports, up to 6 ft-lb. This one is for trying it out with a motor in it |

After printing, tap the threads, because holes for threads are drawn at the tap drill. Holes come out a little small: run a drill through the ones for screws and dowels.

## Parts

Weight is PETG with three walls and 15%% inside.

| No. | Part | Print | Size, in | Each, g | Good for real use? |
|---|---|---:|---|---:|---|
%(rows)s

## Dummies

| Part | Print | Size, in | Each, g |
|---|---:|---|---:|
%(dm)s

## Camera box

%(elb).1f lb of PETG for all of it. It isn't in the costs below.

| No. | Part | Print | Size, in | Each, g | Good for real use? |
|---|---|---:|---|---:|---|
%(ebox)s

## What a full set costs

Estimates from December 21, 2026. The services only give a real price after an upload.

| | Parts | Delivered to the US |
|---|---:|---:|
| PETG from a US shop, %(lb).0f lb | $210 to $390 | plus shipping |
| White resin, JLC3DP | about $540 | about $850 |
| Nylon (SLS), JLC3DP | about $1,730 | about $2,500 |

- **PETG:** worked out with [Printforgers' published rates](https://printforgers.com/3d-printing-service-pricing), and with [quotes Get3DPrints published](https://www.get3dprints.com/guides/compare-3d-printing-services) on December 19. Get3DPrints prints up to 10 in, so use folder 5.
- **Resin and nylon:** the whole set is %(vol).1f liters of plastic. A [22.5 cm3 test part](https://3dprintpick.com/sls-3d-printing-service) cost $2.05 in white resin and $5.56 in nylon there in November. White resin [came down 15.91%%](https://jlc3dp.com/news/white-9600-resin-price-update-december2026) on December 10. The splash wall, C10, is too long for nylon, so take the two halves from folder 5. The pad washer, G9, is a hair under their 2 mm minimum and may be turned down.
- **Delivered:** adds the [40%% JLC3DP has collected for US import since March](https://jlc3dp.com/help/article/us-tariff-policy-faq), and about $100 for shipping. The shipping is a guess.

The files are written by [`cad/make_print.py`](../cad/make_print.py).
"""
if __name__ == '__main__':
    import shutil
    from notes import P; DEFS = {d['k']: d for d in P}; only = sys.argv[1:] == ['camera']; INFO = os.path.join(REPO, 'cad', 'print_info.json')
    if os.path.isdir(OUT) and not only:
        for d in os.listdir(OUT):                                # folder 8 comes from make_print_drive.py
            if not d.startswith('8_') and os.path.isdir(os.path.join(OUT, d)): shutil.rmtree(os.path.join(OUT, d))
    if only: shutil.rmtree(OUT+'/7_camera_box', ignore_errors=True)
    out = [r for r in json.load(open(INFO)) if r['id'] not in BOX] if only else []
    def save(folder, name, q, V, T, **more):
        W, up, sup, bed = V, more.pop('up'), more.pop('sup'), more.pop('bed'); assert tight(W, T), name; full, use = plastic(W, T); d = W.max(0); vol = _br.volume(W, T)/1000; path = os.path.join(OUT, folder, '%s_x%d.stl' % (name, q)); write(path, W, T, name+', millimeters')
        r = dict(file=folder+'/'+os.path.basename(path), q=q, size=[round(float(x), 1) for x in d], vol=round(vol, 3), use=round(use*vol/full, 3), sup=round(sup, 1), **more); out.append(r); print('%-64s %5.0f x %4.0f x %3.0f mm %7.1f cm3, %6.1f printed, support %5.1f, bed %5.1f cm2' % (r['file'], *d, vol, r['use'], sup, bed), flush=True); return r
    for k in [] if only else ORDER:
        S, V, N, T = load(k); ax_s, sup, bed = best(V, T, k) if k not in HAND else (HAND[k], *support(turned(V, *HAND[k]), T)); W = turned(V, *ax_s); name = k+'_'+slug(DEFS[k]['n']); q = DEFS[k]['q']
        r = save(GROUP[k[0]], name, q, W, T, up=ax_s, sup=sup, bed=bed, id=k)
        if max(r['size'][:2]) > BED:
            C = pieces(k, sol(S)); tot = sum(p.vol() for p in C)/1000; assert all(not p.open() for p in C), k; assert r['vol']*.97 < tot < r['vol'], (k, tot, r['vol'])
            for i, p in enumerate(C):
                w = turned(p.V, *ax_s); assert max(w.max(0)[:2]) <= BED, (k, i, w.max(0)); save('5_long_parts_cut_to_fit_a_10_inch_printer', '%s_piece_%d_of_%d' % (name, i+1, len(C)), q, w, p.T, up=ax_s, sup=0, bed=0, id=k, piece=i+1)
    for name, q, s in [] if only else dummies():
        assert not s.open(), name; ax_s, sup, bed = best(s.V, s.T, name); save('6_dummies_of_bought_parts', 'dummy_'+name, q, turned(s.V, *ax_s), s.T, up=ax_s, sup=sup, bed=bed, id='dummy')
    for k in CAMERA:
        S, V, N, T = load(k); ax_s, sup, bed = best(V, T, k) if k not in HAND else (HAND[k], *support(turned(V, *HAND[k]), T)); save('7_camera_box', k+'_'+slug(BOX[k][0]), BOX[k][1], turned(V, *ax_s), T, up=ax_s, sup=sup, bed=bed, id=k)
    os.makedirs(OUT+'/0_print_this_first', exist_ok=True); shutil.copy(os.path.join(REPO, 'step', 'fit_gauge', 'DX6_fit_gauge.stl'), OUT+'/0_print_this_first/DX6_fit_gauge_x1.stl')
    json.dump(out, open(INFO, 'w'), indent=0); readme(out, DEFS); print(len(out)+1, 'files', round(sum(os.path.getsize(os.path.join(a, f)) for a, _, c in os.walk(OUT) for f in c)/1e6, 1), 'MB')
