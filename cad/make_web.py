"""Writes the solids the web page loads into ../web : joint.json (one vise drive), gripper.json, cell.json, camera.json (the camera box on the control).   python3 make_web.py [drive] [gripper] [cell] [camera]
The page shows a loading bar from the byte counts in joint.js, gripper.js and cell.js, so put the new sizes there when they change."""
import sys, json, os, math
from model2 import *
import meshfile as X_
WEB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'web')+'/'; WHAT = sys.argv[1:] or ['drive', 'gripper', 'cell', 'camera']
def put_all(P, out, skip=()):
    o = X_.Out(); o.TWIN = {}
    for nm, s in P.items():
        if nm in skip: continue
        if isinstance(s, Sol): V, N, T, fs, st = render(s); o.add(nm, V, N, T, [X_.face_rec(q) for q in fs], st)
        else: o.add(nm, s.V, s.N, s.T, [[0, len(s.T), 6]], s.strips)
    o.write(out); assert max(r['nv'] for r in o.rec) < 65536
if 'drive' in WHAT: P, K = make_b(); put_all(P, WEB+'joint.json')
if 'gripper' in WHAT:
    import stepwrite
    for go in range(12):
        try: P, K = make_g(); [stepwrite.brep(P[k], k) for k in P if isinstance(P[k], Sol)]; break
        except Exception as e: print('build', go+1, str(e)[:60])
    G = K['GAUGE']; P.update({n: K['bx'](-w, w, -76.2, 76.2, K['PADZ']-19.05, K['PADZ']+19.05) for n, w in (('gpart',50.8),('gpart3',38.1),('gpart2',25.4),('gpart1',12.7))}); put_all(P, WEB+'gripper.json'); print('gauge', G, 'PADZ', K['PADZ'])
if 'cell' in WHAT:
    import cell as C; from cell import _G, _GK; o = X_.Out(); o.TWIN = {}; g = _GK['GAUGE']
    def add(nm, *L):
        S = [q for q in L if isinstance(q, Sol)]; M = [q for q in L if not isinstance(q, Sol)]; V = []; N = []; T = []; st = []; n = 0
        if S: v, nn, t, fs, s_ = render(join(S)); V.append(v); N.append(nn); T.append(t); st += s_; n = len(v)
        for m in M: V.append(m.V); N.append(m.N); T.append(m.T+n); st += m.strips; n += len(m.V)
        V = np.concatenate(V); N = np.concatenate(N); T = np.concatenate(T); assert len(V) < 65536, (nm, len(V)); o.add(nm, V, N, T, [[0, len(T), 6]], st); print('%-10s %6d tris %6d verts  %s' % (nm, len(T), len(V), (V.max(0)-V.min(0)).round(0).tolist()))
    P, K = make_b(); k_ = lambda *a: [P[k] for k in P if k.startswith(a)]
    add('v_iron', P['vbase'], P['vsup'], P['vfix']); add('v_ways', P['vways']); add('v_mov', P['vmov']); add('v_jawF', P['vjawF']); add('v_jawM', P['vjawM'], P['scov']); add('v_pin', P['spin']); add('v_screw', P['vscrew'])
    add('d_alu', P['body'], P['cover'], P['bdoor']); add('d_black', *k_('ls','clamp','ds','bplug')); add('d_port', P['port'], P['portnut']); add('d_ss', P['button'], P['vent'], P['sgl']); add('d_cable', P['scab'])
    q = lambda *a: [_G[k].moved((0,0,-g)) if isinstance(_G[k], Sol) else _G[k] for k in _G if k.startswith(a) and not k.startswith('gbf')]
    add('g_alu', _G['gbody'].moved((0,0,-g)), _G['gcover'].moved((0,0,-g))); add('g_win', *[_G[k].moved((0,0,-g)) for k in ('gwin','gchg','gchgc')]); add('g_steel', *q('gshank','gsh0','gsh1','gsh2','gsh3','grail')); add('g_hold', *q('gcat','gknob','gweld'))
    add('j_alu', _G['gAslide'].moved((0,0,-g)), _G['gAfing'].moved((0,0,-g))); add('j_steel', *q('gAblk','gAthr','gAret','gArsc','gAfsc')); add('j_pad', _G['gApad'].moved((0,0,-g)))
    f = C.fan(); add('f_hub', f['fhub']); add('f_blade', f['fblade']); m = C.mill(); add('m_body', m['mbody']); add('m_tip', m['mtip']); add('nose', C.nose())
    add('table', C.table()); tr = C.tray(); z = 14.0; x0, x1, y0, y1 = C.TXA, C.TXB, 49.6-C.TY0, 407.6-C.TY0
    pan = cut(C.bxy_(x0, x1, y0, y1, z, z+14, 3), C.bxy_(x0+3, x1-3, y0+3, y1-3, z+3, z+30, 2)); pan = cut(pan, [C.bxy_(c*C.PX-44, c*C.PX+44, r*C.PY-30, r*C.PY+30, z-1, z+5, 6) for c in (0,1) for r in (0,1)]); add('t_alu', pan, *[C.bx(x-46, x+46, y-7, y+7, z+3.01, C.ZB, 0, .5, .5) for x, y in C.BARS], tr['handle'])
    head = lambda x, y, z, r=7.15, h=9.5: cut(cyl((x,y,z), C.Z, r, h), C._K['hexbar']((x,y,z+h-4.5), C.Z, C.X, 7.9, 6)); add('t_rods', *[C.rod().moved((x,y,0)) for x, y in C.rods()]); add('cap', C.cap()); add('blank', C.blank()); add('part1', C.part1()); add('part2', C.part2())
    fr = C.frame(1); add('r_alu', fr['run0'], fr['run1'], fr['endstop']); add('r_black', *[head(x, y, 4.2) for x in C.RB for y in (68.6, 388.6)]); add('r_pin', fr['pin']); add('wall', C.wall(1)); fl = C.frame(-1); add('l_alu', fl['run0'], fl['run1'], fl['endstop']); add('l_black', *[head(-x-C.OL, y, 4.2) for x in C.RB for y in (68.6, 388.6-C.SL)]); add('setter', C.setter())
    fp = C.flip_parts(); add('s_base', fp['fbase']); add('s_black', *[head(x, y, 12.02) for x in (-48, 48) for y in (148.6, 228.6)]); add('s_steel', fp['fshaft'], fp['fbush0'], fp['fbush1']); add('s_stop', fp['fstop']); add('s_spring', C.flip_spring()); add('s_shoe', C.shoe(), fp['fpin'].moved(-np.array(C.FLIP)))
    # side window frame, stands beside the table. origin = middle of its sill
    w = C.bx(-6, 6, -240, 240, -14, 0); add('window', w, C.bx(-6, 6, -240, 240, 320, 334), C.bx(-6, 6, -240, -226, 0, 320), C.bx(-6, 6, 226, 240, 0, 320))
    # chips : little curls on the table and on the jaws round one vise. origin = middle of the part, table top
    import random; random.seed(7); L = []
    def curl(x, y, z, r, a, tip):
        n = 9; t = [(x+r*math.cos(a+k*.62)*(1+.04*k), y+r*math.sin(a+k*.62)*(1+.04*k), z+.6+tip*k*.5) for k in range(n)]; return C.tube_(np.array(t), .9, 3)
    for k in range(150):
        u = random.random()
        if u < .34: x, y, z = random.uniform(-48, 48), random.uniform(-72, 72), 136.0
        elif u < .62: x, y, z = random.uniform(-72, 72), random.choice([random.uniform(79, 92), random.uniform(-92, -79)]), 117.2
        else: x, y, z = random.choice([-1, 1])*random.uniform(96, 103)*random.choice([1, 1]), random.uniform(-230, 150), .2
        L.append(curl(x, y, z, random.uniform(1.6, 3.4), random.uniform(0, 6.3), random.uniform(.0, .7)))
    add('chips', *L)
    o.write(WEB+'cell.json')
if 'camera' in WHAT: P, K = make_c(); put_all(P, WEB+'camera.json')
