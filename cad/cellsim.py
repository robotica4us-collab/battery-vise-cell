"""Runs the Haas programs in ../gcode/with_macros on a simulated VF-4SS with the modelled cell on its table, from nine starting points.
Checks the orders and every pick and place. check_clearance.py looks at the room round the gripper along the same path.   python3 cellsim.py"""
import sys, os, re, json, math, numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GC = REPO+'/gcode/'
from cell import *
from haas import Haas, Err
import onumbers as N
GAUGE_TIP, PAD_UP = 318.2, 14.0                                 # gauge line to fingertip, fingertip to pad axis
TIME = {1: 5.3, 2: 4.6, 3: 7.7, 4: 4.7, 5: 2.8, 6: 2.4, 7: 2.2, 0: 1.6}   # seconds per order, from firmware/test/times.cpp
DIAL = .62                                                      # of which sending the number
EYE = {0: 2.6, 1: 6.4, 2: 5.6, 3: 6.6, 4: 5.6, 5: 3.6, 6: 2.6, 7: 2.8}     # the same with the camera box, from firmware/test/camera.cpp
OPENING = lambda t: 90.5+5.818*t
JAWX = {'closed': -10.25+2.909*.3, 'open': -10.25+2.909*3.6, 'hold': (BX-111.0)/2}
V_OPEN = .25*25.4                                               # the vises open a quarter inch
IN = 25.4
mach = lambda x, y, z: (x/IN-25.0, y/IN-19.0, z/IN-29.2)         # cell mm (z = height over the table) -> machine inches of the spindle nose
cellp = lambda p: np.array([(p[0]+25)*IN, (p[1]+19)*IN, (p[2]+29.2)*IN])
OFFS = {21: mach(TX, TY0, ZB), 22: mach(XV[1], YJ, ZP), 23: mach(*FLIP), 24: mach(XV[2], YJ, ZP), 25: mach(-TXL, TYL, ZB)}
WALLX = (WALL_X, -WALL_X-OL)
PROBE = 190.0; BALL = 3.0; STYLUS = 50.0; PRB = 31.5              # probe : gauge line to the ball, ball radius, bare stylus above it, body radius
LEN = {20: GAUGE_TIP/IN, 21: 196.0/IN, 25: PROBE/IN}            # gripper to the fingertips, chip fan, probe
ACC, RAP = 4500.0, 1400*IN/60                                   # mm/s2, rapid mm/s
def seg_time(L, v, a=ACC): return 0 if L < 1e-9 else (L/v+v/a if L > v*v/a else 2*math.sqrt(L/a))
class Obj:
    def __init__(s, kind, x, y, z, stage=0): s.kind = kind; s.p = np.array([x, y, z], float); s.stage = stage; s.turned = False; s.h = CAP['h'] if kind == 'cap' else (BZ, T1, T2)[stage]; s.id = None; s.key = []
class Cell:
    def __init__(s, blanks=12, done=0, v1=0, v2=0, caps=2):
        s.t = 0.0; s.nose = cellp((0, 0, 0)); s.tool = 0; s.jaw = 'closed'; s.held = None; s.lines = {112: 0, 114: 0, 115: 0}; s.ear = []; s.objs = []; s.vise = {1: dict(open=v1 == 0, part=None), 2: dict(open=v2 == 0, part=None)}; s.kf = []; s.ev = []; s.press = 0.0; s.spin = 0; s.log = []; s.in_shoe = False; s.orders = []; s.notes = []; s.cut = 0; s.pad = 0.0; s.samples = []; s.swapped = []
        s.nest = {(d, c, r): (d*((TX if d > 0 else TXL)+c*PX), (TY0 if d > 0 else TYL)+r*PY) for d in (1, -1) for c in (0, 1) for r in (0, 1)}
        n = blanks
        for k in range(3, -1, -1):
            c, r = k//2, k % 2; m = min(LAY, n); n -= m
            for i in range(m): s.add('part', *s.nest[(1, c, r)], ZB+i*BZ, 0)
            if caps >= 1: s.add('cap', *s.nest[(1, c, r)], ZB+m*BZ)
        n = done
        for k in range(4):
            c, r = k//2, k % 2; m = min(LAY, n); n -= m
            for i in range(m): s.add('part', *s.nest[(-1, c, r)], ZB+i*T2, 2)
            if caps >= 2: s.add('cap', *s.nest[(-1, c, r)], ZB+m*T2)
        if v1: s.vise[1]['part'] = s.add('part', XV[1], YJ-BY/2, ZP, 0)
        if v2: s.vise[2]['part'] = s.add('part', XV[2], YJ-BY/2, ZP, 1)
    def add(s, kind, x, y, z, stage=0): o = Obj(kind, x, y, z, stage); o.id = len(s.objs); s.objs.append(o); return o
    def fail(s, t): raise AssertionError('%.1f s, at %s : %s' % (s.t, s.where(), t))
    def where(s): return 'O%05d line %d' % s.h.where
    def pads(s): return np.array([s.nose[0], s.nose[1], s.nose[2]-GAUGE_TIP+PAD_UP+s.press])
    def out(s, kind, **k): return getattr(s, 'on_'+kind)(**k)
    def on_set(s, n, v): pass
    def on_look(s, p): s.look = p
    def on_alarm(s, text): s.notes.append('ALARM '+text)
    def on_dwell(s, sec): s.t += sec; s.frame()
    def frame(s): s.kf.append((s.t, *s.nose, s.tool, JAWX[s.jaw], s.press, s.pad, s.held.id if s.held else -1))
    def glide(s, pts, T, kind):
        t0 = s.t
        for k, q in enumerate(pts[1:], 1): s.nose = q; s.t = t0+T*k/(len(pts)-1); s.follow(); s.take(kind); s.frame() if k == len(pts)-1 or kind == 'arc' and k % 6 == 0 else None
    def take(s, kind):
        if s.tool == 20: s.samples.append((s.t, s.nose.copy(), s.jaw, s.press, s.held and (s.held.kind, s.held.h, s.grab.copy()), s.pad, [(o.kind, o.h, o.p.copy()) for o in s.objs if o is not s.held], kind, s.where()))
    def follow(s):
        if s.held: s.held.p = s.pads()+s.grab
    def on_move(s, g, a, b, f):
        A, B_ = cellp(a), cellp(b); L = float(np.linalg.norm(B_-A)); 
        if L < 1e-6: return
        if s.tool == 20 and g == 'G00' and s.press: s.press = 0.0
        if g == 'G00' and abs(B_[2]-A[2]) < 1e-6 and s.held: s.fail('rapid across with a part')
        v = RAP if g == 'G00' else f*IN/60; T = seg_time(L, v); n = max(2, int(L/2.5)+1); s.frame()
        low = s.press_floor() if s.tool == 20 else None; pts = [A+(B_-A)*k/(n-1) for k in range(n)]
        if s.tool == 20 and abs(A[0]-B_[0])+abs(A[1]-B_[1]) < 1e-6:
            t0 = s.t
            for k, q in enumerate(pts[1:], 1):
                s.nose = q; s.t = t0+T*k/(n-1); s.press = 0.0; d = (low-s.tipz()) if low is not None else -1
                if d > 0: s.press = min(d, 9.9); s.press > 6.5 and s.fail('presses the springs %.1f mm, they only give 6.5' % d)
                s.follow(); s.take(g)
            s.frame(); return
        if s.press > .01: s.fail('moves sideways while pressing down')
        if s.tool == 20 and s.eyes and s.jaw != 'closed' and not s.square and abs(A[0]-B_[0])+abs(A[1]-B_[1]) > 1: s.fail('travels without M19 after an M00')
        if s.held and s.support(s.held) is not None and abs(B_[2]-A[2]) < 1e-6 and not s.in_shoe and s.nose[2]-GAUGE_TIP < 130 and abs(A[0]) > 60: s.fail('drags the part')
        s.glide(pts, T, g); s.shoe(A, B_)
    def tipz(s): return s.nose[2]-GAUGE_TIP
    def press_floor(s):
        """height the fingertips (empty) or the part's bottom (holding, given as fingertip height) comes to rest at, below the present place"""
        x, y = s.nose[0], s.nose[1]
        if s.held: q = s.under(x+s.grab[0], y+s.grab[1], s.held); return None if q is None else q-(s.grab[2]+PAD_UP)
        if s.jaw == 'closed':
            t = [o.p[2]+o.h for o in s.objs if abs(o.p[0]-x) < 3 and abs(o.p[1]-y) < 12]; return max(t) if t else None
        return None
    def under(s, x, y, me):
        """top of whatever a part or cap at x, y would stand on"""
        t = [o.p[2]+o.h for o in s.objs if o is not me and abs(o.p[0]-x) < 6 and abs(o.p[1]-y) < 6 and o.p[2]+o.h <= me.p[2]+3]
        for q in s.nest.values():
            if abs(q[0]-x) < 2.5 and abs(q[1]-y) < 2.5: t.append(ZB)
        for i in (1, 2):
            if abs(XV[i]-x) < 2.5 and YJ-BY/2-V_OPEN-.1 <= y <= YJ-BY/2+.1: t.append(ZP)
        return max(t) if t else None
    def support(s, o): q = s.under(o.p[0], o.p[1], o); return None if q is None or abs(q-o.p[2]) > .6 else q
    def shoe(s, A, B_):
        if not s.held or abs(s.nose[0]-FLIP[0]) > 1 or s.tipz() > 130: return
        end = s.held.p[1]-BY/2*np.sign(s.held.p[1]-FLIP[1]); gap = abs(end-FLIP[1])
        if abs(B_[1]-A[1]) > 5 and abs(B_[2]-A[2]) < 1e-6: s.in_shoe = gap < FP+FD-3; s.ev.append((s.t, 'shoe', 'in' if s.in_shoe else 'out'))
    def on_arc(s, a, b, c, r, a0, d, f):
        if not s.in_shoe: s.fail('swings the part without having it in the shoe')
        A = cellp(a); cy, cz = (c[0]+19)*IN, (c[1]+29.2)*IN-GAUGE_TIP+PAD_UP; R = r*IN
        if math.hypot(cy-FLIP[1], cz-FLIP[2]) > .2: s.fail('arc center is %.2f %.2f off the pivot' % (cy-FLIP[1], cz-FLIP[2]))
        T = seg_time(abs(d)*R, f*IN/60); n = int(abs(d)*R/2.5)+1; s.frame(); t0 = s.t; g0 = s.grab.copy(); p0 = s.pad; s.ev.append((s.t, 'arc0', 0))
        for k in range(1, n+1):
            q = a0+d*k/n; s.nose = np.array([A[0], cy+R*math.cos(q), (c[1]+29.2)*IN+R*math.sin(q)]); s.t = t0+T*k/n; s.pad = p0+d*k/n; s.held.p = s.pads()+g0; s.take('arc')
            if k % 5 == 0 or k == n: s.frame()
        s.held.turned = not s.held.turned; h = s.held.h; s.grab = np.array([g0[0], -g0[1], -(g0[2]+h)]); s.follow(); s.ev.append((s.t, 'arc1', s.held.id)); s.pad = p0+d; s.frame()
        if abs(abs(d)-math.pi) > 1e-3: s.fail('not half a turn')
    slip = None; probed = 0                                         # slip : {vise: (dx, dz, drop over the part's width) in mm, or None for a part that is gone}
    def on_probe(s, do, a=None, b=None, f=None, at=None, z=None, w=None, r=None):
        """the probe body (a 63 mm can on a 50 mm stylus) and its ball against the part, the jaws and the splash walls. gives back machine inches"""
        if do in ('on', 'off'): s.tool == 25 or s.fail('probe %s with tool %d' % (do, s.tool)); s.t += 1.0; return
        def where(p): q = cellp(p); q[2] -= PROBE; return q
        def clear(q, what):
            i = 1 if q[0] > 0 else 2; v = s.vise[i]; X0, Z0 = XV[i], ZP; o = v['part']; e = (s.slip or {}).get(i, (0, 0, 0)); dx, dz = (e[0], e[1]) if e else (0, 0)
            abs(q[0]-X0) < 110 and abs(q[1]-(YJ-BY/2)) < BY/2 or s.fail(what+' is not over a vise'); wall = min(abs(q[0]-W) for W in WALLX); wall > PRB or s.fail('%s : probe body %.1f mm from a splash wall' % (what, wall-PRB))
            if e and o and abs(q[0]-X0-dx) < BX/2+PRB and Z0+dz+o.h > q[2]-BALL+STYLUS: s.fail(what+' : probe body hits the part')
            return i, X0, Z0, o, e
        if do == 'move':
            A, B_ = where(a), where(b); T = seg_time(float(np.linalg.norm(B_-A)), f*IN/60)
            for k in range(41):
                q = A+(B_-A)*k/40; i, X0, Z0, o, e = clear(q, 'protected move')
                if e and o and abs(q[0]-X0-e[0]) < BX/2+BALL and q[2]-BALL < Z0+e[1]+abs(e[2])+o.h: raise Err('PATH OBSTRUCTED')
            s.nose = cellp(b); s.t += T; s.frame(); return
        s.probed += 1; q = where(at); i, X0, Z0, o, e = clear(q, do); s.t += 6.0 if do == 'web' else 3.0
        if not e or not o: raise Err('PROBE FOUND NOTHING')
        if do == 'top': T_ = Z0+o.h+e[1]+e[2]*(q[0]-X0)/BX; return (T_-29.2*IN+0)/IN+PROBE/IN
        for sd in (1, -1):                                          # down beside the part, clear of the jaws' steps
            h = where((at[0], at[1], z)); h[0] = X0+sd*(w*IN/2+r*IN+BALL); clear(h, 'beside the part'); h[2]-BALL > Z0 or s.fail('ball goes below the jaw steps'); h[2]-BALL < Z0+17 or s.fail('ball touches above the jaws')
            sd*(h[0]-X0-e[0])-BALL > BX/2 or s.fail('ball comes down on the part')
        return (X0+e[0])/IN-25.0
    def on_tool(s, n):
        if s.tool == 20: s.jaw != 'closed' and s.fail('gripper goes back to the carousel with its jaws open'); s.held and s.fail('gripper goes back holding something')
        s.nose[2] = 29.2*IN; s.t += 3.6; s.tool = n; s.frame(); s.ev.append((s.t, 'tool', n))
    def on_spin(s, rpm):
        if s.tool == 20: s.fail('SPINS THE GRIPPER')
        s.spin = rpm; s.ev.append((s.t, 'spin', s.spin)); s.t += .8; s.frame()
    def on_m(s, m, p=None, text=''):
        s.t += .012
        if m in (59, 69):
            if p not in s.lines: s.fail('relay P%s' % p)
            v = int(m == 59); 
            if s.lines[p] != v: s.lines[p] = v; s.ear.append((s.t, s.lines[115], s.lines[112]))
        elif m == 29: s.eyes and s.fail('relays in the camera version'); p == 114 or s.fail('M29 P%s' % p); s.order(s.decode())
        elif m == 19: s.square = True; s.t += .5 if s.eyes else 0
        elif m == 5: s.spin = 0; s.t += .8; s.ev.append((s.t, 'spin', 0)); s.frame()
        elif m == 130: s.screen = text; s.eyes = True; s.waited = False
        elif m == 0 and s.eyes and s.screen != 'READY.png': n = int(re.fullmatch(r'C([0-7])\.png', s.screen).group(1)); s.waited and s.fail('stops twice with the same picture'); s.waited = True; s.square = False; s.order(n)       # the camera box reads the picture, does the order and presses CYCLE START
        elif m == 0: s.square = False; s.ev.append((s.t, 'stop', text)); s.log.append((s.t, 'M00 '+text)); s.on_stop(text)
    screen = None; eyes = waited = False; square = False                              # what the Haas shows, for the camera box. square : the spindle is held square to the vises. M00 may let it go, M19 brings it back
    def on_stop(s, text):
        if 'OP 1' in text: s.cutting(1)
        elif 'OP 2' in text: s.cutting(2)
        elif 'RIGHT WINDOW' in text: s.nose[0] > 100 and s.fail('table is on the wrong side for the right window'); s.at_window(TY0+PY/2); s.t += 20; any(o.kind == 'part' and o.p[0] > 300 for o in s.objs) and s.fail('asks for a new right tray while there are blanks left'); s.swapped.append('right')
        elif 'LEFT WINDOW' in text:
            s.nose[0] < 600 and s.fail('table is on the wrong side for the left window'); s.at_window(TYL+PY/2); s.t += 20; s.swapped.append('left'); L = [o for o in s.objs if o.kind == 'part' and o.p[0] < -300]; s.gone += len(L); any(o.stage != 2 for o in L) and s.fail('unfinished parts leave the machine'); s.objs = [o for o in s.objs if o not in L]
            for o in s.objs:
                if o.kind == 'cap' and o.p[0] < -300: o.p[2] = ZB
            if 'right' in s.swapped: raise StopIteration
    def cutting(s, i):
        v = s.vise[i]; s.tool == 20 and s.jaw != 'closed' and s.fail('cuts with the gripper open'); (v['open'] or not v['part']) and s.fail('cuts in vise %d without a clamped part' % i); o = v['part']; o.stage != i-1 and s.fail('wrong part in vise %d' % i)
        open_ = [q for q in s.objs if q.kind == 'part' and not any(c.kind == 'cap' and abs(c.p[0]-q.p[0]) < 2 and abs(c.p[1]-q.p[1]) < 2 for c in s.objs) and q not in (s.vise[1]['part'], s.vise[2]['part']) and (s.caps_on >= 2 or q.p[0] > 0)]
        if open_ and s.caps_on: s.fail('cutting with %d parts uncovered' % len(open_))
        s.ev.append((s.t, 'cut', i)); s.t += 12; o.stage = i; o.h = (BZ, T1, T2)[i]; o.key.append((s.t, 'stage', i)); s.ev.append((s.t, 'cutend', i)); s.cut += 1
    def at_window(s, y): abs(s.nose[1]-y) < .5 or s.fail('middle of the tray is %.1f mm off the middle of the window' % (y-s.nose[1]))      # both windows are taken to sit level with the spindle
    caps_on = 2; gone = 0
    def decode(s):
        e = [q for q in s.ear]; s.ear = []; gaps = [b[0]-a[0] for a, b in zip(e, e[1:])]; min(gaps[:2]+[1]) < .05 and s.fail('relays change too fast'); st = [(a, b) for _, a, b in e]; i = 0
        st[:2] == [(1, 0), (1, 1)] or s.fail('no start'); i = 2
        while st[i] != (0, 0): i += 1
        i += 1; n = 0; k = 0
        while i < len(st): (a, b) = st[i]; (a+b == 1 and st[i+1] == (0, 0)) or s.fail('bad pulse'); n = n*2+b; k += 1; i += 2
        k == 3 or s.fail('%d pulses' % k); return n
    def order(s, c):
        s.orders.append(c); T = EYE[c] if s.eyes else TIME[c]-DIAL; s.frame(); t0 = s.t; s.ev.append((s.t, 'order', c)); P = s.pads()
        if c in (5, 6, 7) and s.tool != 20: s.fail('gripper order without the gripper')
        if c == 5:
            s.jaw == 'open' or s.fail('grips with the jaws '+s.jaw); c_ = [o for o in s.objs if abs(o.p[0]-P[0]) < 2.6 and abs(o.p[1]-P[1]) < 3 and o.p[2]+(3.2 if o.kind == 'cap' else 0) <= P[2]-12.4+.2 and P[2]+12.4 <= o.p[2]+o.h+.01]
            len(c_) == 1 or s.fail('%d things between the jaws at %s : %s' % (len(c_), P.round(1), [(o.kind, o.p.round(1).tolist(), o.h) for o in s.objs if abs(o.p[0]-P[0]) < 20 and abs(o.p[1]-P[1]) < 60])); o = c_[0]; top = [q for q in s.objs if q is not o and abs(q.p[0]-o.p[0]) < 5 and abs(q.p[1]-o.p[1]) < 5 and q.p[2] > o.p[2]]; top and s.fail('something is standing on it')
            s.t += T; s.jaw = 'hold'; s.held = o; s.grab = o.p-P; s.grab[0] = 0.0; o.key.append((s.t, 'held'))
            for i in (1, 2):
                if s.vise[i]['part'] is o: s.from_vise = i
        elif c == 6:
            s.t += T
            if s.held:
                o = s.held; q = s.under(o.p[0], o.p[1], o); (q is not None and -.1 <= o.p[2]-q <= .65) or s.fail('lets go %s mm above anything' % (None if q is None else round(o.p[2]-q, 2))); o.p[2] = q; s.held = None; o.key.append((s.t, 'rest', *o.p.tolist(), int(o.turned)))
                for i in (1, 2):
                    if abs(o.p[0]-XV[i]) < 3 and abs(o.p[2]-ZP) < .1: s.vise[i]['open'] or s.fail('puts a part in a closed vise'); s.vise[i]['part'] = o; o.stage != i-1 and s.fail('part at stage %d in vise %d' % (o.stage, i)); o.turned != (i == 2) and s.fail('part is the wrong way up')
                if o.kind == 'part' and o.p[0] < -300: o.stage != 2 and s.fail('unfinished part in the finished tray')
            s.jaw = 'open'
        elif c == 7: s.held and s.fail('closes for the carousel while holding'); s.t += T; s.jaw = 'closed'
        elif c in (1, 3):
            i = (c+1)//2; v = s.vise[i]; v['part'] or s.fail('clamps an empty vise'); v['open'] or s.fail('clamps twice'); s.t += T; v['open'] = False; s.held is None or s.fail('gripper still holds the part while the vise clamps'); (s.jaw == 'closed' and .3 < s.press < 4) or s.fail('nothing holds the part down'); o = v['part']; o.p[1] = YJ-BY/2; s.ev.append((s.t, 'vise', i, 0)); o.key.append((s.t, 'rest', *o.p.tolist(), int(o.turned)))
        elif c in (2, 4):
            i = c//2; v = s.vise[i]; s.held is v['part'] and s.held is not None or s.fail('opens a vise nobody is holding'); s.t += T; v['open'] = True; v['part'] = None; s.ev.append((s.t, 'vise', i, 1))
        elif c != 0: s.fail('order %d' % c)
        s.ev.append((s.t, 'done', c)); s.frame(); s.take('wait')
def with_setting(folder, a, b):
    """a copy of the programs with one setting changed"""
    import tempfile, shutil; F = tempfile.mkdtemp(); [shutil.copy(f, F) for f in __import__('glob').glob(folder+'/*.nc')]; p = F+'/%s.nc' % N.name(N.SETTINGS); t = open(p, newline='').read(); assert t.count(a) == 1, a; open(p, 'w', newline='').write(t.replace(a, b)); return F
def play(folder, blanks=12, done=0, v1=0, v2=0, main=N.MAIN, caps=2, extra=None, slip=None, probe=True):
    """v1, v2 : 0 empty, 1 loaded, 2 cut.   slip : parts that moved, see Cell.slip.   probe=False runs with the probe check switched off"""
    if not probe: folder = with_setting(folder, '#10027=25.', '#10027=0')
    c = Cell(blanks, done, v1, v2, caps); c.caps_on = caps; c.slip = slip
    if v1 == 2: c.vise[1]['part'].stage = 1; c.vise[1]['part'].h = T1
    if v2 == 2: c.vise[2]['part'].stage = 2; c.vise[2]['part'].h = T2
    if v2: c.vise[2]['part'].turned = True
    V = {10050: float(blanks), 10051: float(done), 10052: float(v1), 10053: float(v2), 10054: 0.0}; V.update(extra or {}); h = Haas(folder, OFFS, LEN, c.out, V); c.h = h; h.pos = list(mach(0, 0, 0)[:2])+[0.0]; h.pos[1] = -10.0; h.pos[0] = -25.0; c.nose = cellp(h.pos); c.kf = []; c.frame()
    try: h.run(main)
    except StopIteration: pass
    return c, h
def tries(folder=GC+'with_macros'):
    """other starting points, and other caps settings"""
    for kw in (dict(), dict(blanks=12, v1=2, v2=2), dict(blanks=0, v1=2, v2=2, done=10), dict(blanks=3, v1=1, v2=0, done=0), dict(blanks=5, v1=0, v2=2, done=6), dict(blanks=1, v1=1, v2=1, done=9), dict(blanks=12, caps=1), dict(blanks=12, caps=0), dict(blanks=7, v1=2, v2=0, done=3, caps=1)):
        F = folder
        if kw.get('caps', 2) != 2:
            F = with_setting(folder, '#10013=2.', '#10013=%d.' % kw['caps'])
        c, h = play(F, **kw); fin = c.gone; tot = kw.get('blanks', 12)+kw.get('done', 0)+(kw.get('v1', 0) > 0)+(kw.get('v2', 0) > 0); assert not any(o.kind == 'part' for o in c.objs); print('%-60s %3d orders %5.1f min  finished %d of %d  %s' % (kw, len(c.orders), c.t/60, fin, tot, c.notes)); assert fin == tot
def slips():
    """parts that moved while they were cut : the program has to stop before the gripper reaches in, and must not start again by itself"""
    for name, sl, want in (('nothing moved', {}, None), ('0.015 in sideways, inside the limit', {1: (.38, 0, 0)}, None), ('vise 1, 0.03 in sideways', {1: (.76, 0, 0)}, 'SIDEWAYS'), ('vise 2, 0.03 in the other way', {2: (-.76, 0, 0)}, 'SIDEWAYS'), ('vise 1, lifted 0.01 in', {1: (0, .254, 0)}, 'LIFTED'), ('vise 2, tilted 0.02 in', {2: (0, 0, .508)}, 'LIFTED'), ('vise 1, sunk 0.01 in', {1: (0, -.254, 0)}, 'LIFTED'), ('vise 1, standing 0.6 in high', {1: (0, 15, 0)}, 'OBSTRUCTED'), ('vise 2, gone', {2: None}, 'NOTHING')):
        c = h = None; hold = []; real = Haas.__init__
        def keep(s, *a, **k): real(s, *a, **k); hold.append(s)
        Haas.__init__ = keep
        try: c, h = play(GC+'with_macros', blanks=8, v1=2, v2=2, slip=sl); got = None
        except Err as e: h = hold[0]; got = str(e)
        finally: Haas.__init__ = real
        if want is None: assert got is None and c.probed > 6, (name, got); print('%-38s ran to the end, %d touches' % (name, c.probed)); continue
        why = got if 'alarm' not in got else ' '.join(h.out.__self__.notes); held = h.common[10054]; cell = h.out.__self__; assert want in why and held == 1 and not cell.orders, (name, why, held, cell.orders)
        try: play(GC+'with_macros', extra=dict(h.common)); raise AssertionError('started again')
        except Err as e: assert 'alarm' in str(e)
        print('%-38s stopped: %s' % (name, why))
if __name__ == '__main__':
    tries(); slips()
    c, h = play(GC+'with_macros', probe=False); print('without the probe check %.1f minutes' % (c.t/60)); c, h = play(GC+'with_macros'); print('%d lines run, %.1f minutes, %d orders, %d cuts' % (h.lines, c.t/60, len(c.orders), c.cut)); print('rough tray left', h.common[10050], 'finished', h.common[10051], 'vises', h.common[10052], h.common[10053]); done = [o for o in c.objs if o.kind == 'part']; print('parts finished and taken out on the left:', c.gone, 'caps on nests:', sum(o.kind == 'cap' and any(abs(o.p[0]-x)+abs(o.p[1]-y) < 1 for x, y in c.nest.values()) for o in c.objs)); t = [e for e in c.ev if e[1] == 'cut']; print('cuts start at', [round(e[0]) for e in t[:8]])
