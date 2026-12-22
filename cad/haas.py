"""A small strict stand-in for a Haas Next Gen mill control : reads the .nc files and turns them into moves, relay changes and waits.
It stops with an error on anything it does not know, so a typing mistake cannot slip through."""
import math, re, os, glob
class Err(Exception): pass
FN = {'SIN': lambda x: math.sin(math.radians(x)), 'COS': lambda x: math.cos(math.radians(x)), 'TAN': lambda x: math.tan(math.radians(x)), 'ATAN': lambda x: math.degrees(math.atan(x)), 'SQRT': math.sqrt, 'ABS': abs, 'ROUND': lambda x: float(math.floor(abs(x)+.5))*(1 if x >= 0 else -1), 'FIX': lambda x: float(int(x)), 'FUP': lambda x: float(math.ceil(x))}
TOK = re.compile(r'\s*(#|\[|\]|\+|-|\*|/|=|\d+\.?\d*|\.\d+|[A-Z]+)')
ARG = {'A':1,'B':2,'C':3,'D':7,'E':8,'F':9,'H':11,'I':4,'J':5,'K':6,'M':13,'Q':17,'R':18,'S':19,'T':20,'U':21,'V':22,'W':23,'X':24,'Y':25,'Z':26}
class Parse:
    def __init__(s, t, var): s.k = TOK.findall(t); s.i = 0; s.var = var; assert ''.join(s.k).replace(' ','') == t.replace(' ',''), t
    def peek(s): return s.k[s.i] if s.i < len(s.k) else None
    def take(s, want=None):
        t = s.peek()
        if t is None or want and t != want: raise Err('expected %s at %s' % (want, s.k[s.i:]))
        s.i += 1; return t
    def unit(s):
        t = s.take()
        if t == '#':
            if s.peek() == '[': s.take(); v = s.expr(); s.take(']'); return s.var(int(round(v)))
            return s.var(int(s.take()))
        if t == '[': v = s.expr(); s.take(']'); return v
        if t in FN: s.take('['); v = s.expr(); s.take(']'); return FN[t](v)
        if t == '-': return -s.unit()
        if t == '+': return s.unit()
        return float(t)
    def mul(s):
        v = s.unit()
        while s.peek() in ('*','/','MOD'): o = s.take(); w = s.unit(); v = v*w if o == '*' else v/w if o == '/' else math.fmod(v, w)
        return v
    def add(s):
        v = s.mul()
        while s.peek() in ('+','-'): o = s.take(); w = s.mul(); v = v+w if o == '+' else v-w
        return v
    def cmp(s):
        v = s.add()
        while s.peek() in ('EQ','NE','GT','LT','GE','LE'): o = s.take(); w = s.add(); v = float({'EQ': v == w, 'NE': v != w, 'GT': v > w, 'LT': v < w, 'GE': v >= w, 'LE': v <= w}[o])
        return v
    def expr(s):
        v = s.cmp()
        while s.peek() in ('AND','OR','XOR'): o = s.take(); w = s.cmp(); a, b = int(v), int(w); v = float(a & b if o == 'AND' else a | b if o == 'OR' else a ^ b)
        return v
class Haas:
    """offsets : {P: (x, y, z)} machine inches. lengths : {tool: inches}. Everything is in inches"""
    HOME = (0.0, 0.0, 0.0); LIM = ((-50, 0), (-20, 0), (-25, 0))
    def __init__(s, folder, offsets, lengths, out, variables=None):
        s.prog = {}; s.off = offsets; s.len = lengths; s.out = out; s.common = dict(variables or {}); s.pos = [0.0, 0.0, 0.0]; s.tool = 0; s.modal = dict(g='G00', plane='G17', wcs=None, h=0, f=None, look=0); s.loc = [{}]; s.lines = 0; s.where = ('', 0); s.depth = 0; s.reads = set()
        for f in sorted(glob.glob(folder+'/*.nc')):
            t = open(f, newline='').read(); assert '\r\n' in t and t.count('\n') == t.count('\r\n'), f+' line ends'; L = t.split('\r\n'); assert L[0] == '%' and L[-2] == '%' and L[-1] == '', f; m = re.match(r'O(\d{5})\b', L[1]); assert m and m.group(0) == os.path.basename(f)[:-3], f
            u = re.sub(r'(?m)^M130 \(\w+\.png\)', '', t); assert u.upper() == u and all(len(l) <= 120 for l in L), f; assert all(c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,:-+*/=#[]()%\r\n'" for c in u), (f, set(u))
            s.prog[int(m.group(1))] = L[1:-2]
    def var(s, n):
        if n == 0: return 0.0
        d = s.loc[-1] if n <= 33 else s.common
        if n not in d:
            if n <= 33: raise Err('#%d was never set' % n)
            raise Err('#%d has no value' % n)
        s.reads.add(n); return d[n]
    def put(s, n, v): (s.loc[-1] if n <= 33 else s.common)[n] = v; s.out('set', n=n, v=v) if n > 33 else None
    def val(s, t): p = Parse(t, s.var); v = p.expr(); assert p.i == len(p.k), t; return v
    def words(s, t):
        o = []; i = 0; t = t.strip()
        while i < len(t):
            if t[i] == ' ': i += 1; continue
            if not t[i].isalpha(): raise Err('odd text '+t[i:])
            L = t[i]; i += 1; j = i; d = 0
            while j < len(t) and (d or not t[j].isalpha() and t[j] != ' ' or t[j] == '['):
                d += (t[j] == '[')-(t[j] == ']'); j += 1
            o.append((L, t[i:j])); i = j
        return o
    def run(s, n, local=None):
        if n in (9810, 9811, 9812, 9832, 9833): return s.probe(n, s.loc[-1])
        if n not in s.prog: raise Err('program O%05d is not there' % n)
        L = s.prog[n]; s.depth += 1; assert s.depth <= 9, 'too deep'; lab = {}
        for i, l in enumerate(L):
            m = re.match(r'N(\d+)\b', l)
            if m: assert int(m.group(1)) not in lab, ('N twice', n, l); lab[int(m.group(1))] = i
        i = 0
        while i < len(L):
            s.where = (n, i+2); s.lines += 1; assert s.lines < 400000, 'never ends'; raw = L[i]; t = re.sub(r'\([^()]*\)', '', raw); assert '(' not in t and ')' not in t, raw; t = re.sub(r'^N\d+\s*', '', t).strip(); i += 1
            if not t or re.match(r'O\d{5}$', t): continue
            try: r = s.block(t, raw)
            except (Err, AssertionError, ZeroDivisionError) as e: raise Err('O%05d line %d: %s  ->  %s' % (n, i+1, raw, e)) from None
            if r is None: continue
            if r[0] == 'goto':
                if r[1] not in lab: raise Err('O%05d line %d: no N%d' % (n, i+1, r[1]))
                i = lab[r[1]]
            elif r[0] == 'end': s.depth -= 1; return r[1]
        raise Err('O%05d ran off its end, no M99' % n)
    def probe(s, n, a):
        """the parts of Renishaw Inspection Plus that the probe check uses. X, Y, Z are in the active offset ; results in #185 and #187, as in the Haas version of its manual"""
        if n in (9832, 9833): s.probing = n == 9832; s.out('probe', do='on' if s.probing else 'off'); return
        assert s.modal['wcs'] and s.modal['h'] == s.tool and s.tool, 'probe without offsets'; assert getattr(s, 'probing', 0), 'probe is not switched on'
        o = s.off[s.modal['wcs']]; z0 = o[2]+s.len[s.tool]
        if n == 9810:
            assert set(a) <= {24, 25, 26, 9} and set(a) & {24, 25, 26}, a
            if 9 in a: s.pf = a[9]
            p = [a.get(24, s.pos[0]-o[0])+o[0], a.get(25, s.pos[1]-o[1])+o[1], a.get(26, s.pos[2]-z0)+z0]; s.out('probe', do='move', a=tuple(s.pos), b=tuple(p), f=s.pf); s.pos = p
        elif n == 9811: assert set(a) == {26}, a; s.common[187] = s.out('probe', do='top', at=tuple(s.pos), z=a[26]+z0)-z0
        else: assert set(a) == {24, 26, 18}, a; s.common[185] = s.out('probe', do='web', at=tuple(s.pos), w=a[24], z=a[26]+z0, r=a[18])-o[0]
    def block(s, t, raw):
        m = re.match(r'IF\s*(\[.*\])\s*GOTO\s*(\d+)$', t)
        if m: return ('goto', int(m.group(2))) if s.val(m.group(1)) else None
        m = re.match(r'IF\s*(\[.*\])\s*THEN\s*(#\d+=.*)$', t)
        if m: return s.block(m.group(2), raw) if s.val(m.group(1)) else None
        m = re.match(r'GOTO\s*(\d+)$', t)
        if m: return ('goto', int(m.group(1)))
        m = re.match(r'#(\d+)\s*=\s*(.*)$', t)
        if m:
            v = s.val(m.group(2)); n = int(m.group(1))
            if n == 3000: s.out('alarm', text=re.search(r'\((.*)\)', raw).group(1)); raise Err('alarm')
            s.put(n, v); return None
        W = s.words(t); G = [int(v) for L, v in W if L == 'G']; Mc = [int(v) for L, v in W if L == 'M']; D = {}
        for L, v in W:
            if L in 'GM': continue
            assert L not in D, L+' twice'; D[L] = v
        assert len(Mc) <= 1, 'one M code a line'
        if 65 in G:
            assert G == [65] and not Mc; P = int(D.pop('P')); a = {}
            for L, v in D.items(): assert L in ARG, L; assert '.' in v or v[0] in '[#' or v in ('0',) or not re.search(r'\d', v) or v.lstrip('-') == '0', 'argument %s%s needs a decimal point' % (L, v); a[ARG[L]] = s.val(v)
            s.loc.append(a); s.run(P); s.loc.pop(); return None
        V = {k: s.val(v) for k, v in D.items()}
        for g in G:
            if g in (0, 1, 2, 3): s.modal['g'] = 'G%02d' % g
            elif g in (17, 18, 19): s.modal['plane'] = 'G%d' % g
            elif g == 154: s.modal['wcs'] = int(V.pop('P')); assert s.modal['wcs'] in s.off, 'offset G154 P%d is not set' % s.modal['wcs']
            elif g == 43: s.modal['h'] = int(V.pop('H')); assert s.modal['h'] == s.tool, 'H%d with tool %d' % (s.modal['h'], s.tool)
            elif g == 49: s.modal['h'] = 0
            elif g == 103: s.modal['look'] = int(V.pop('P', 0)); s.out('look', p=s.modal['look'])
            elif g == 4: s.out('dwell', sec=V.pop('P')); assert '.' in D['P'], 'G04 P without a decimal point is milliseconds'
            elif g in (20, 40, 80, 90, 94, 53): pass
            else: raise Err('G%d?' % g)
        if 'F' in V: s.modal['f'] = V.pop('F')
        sp = V.pop('S', None); tl = V.pop('T', None); ax = {k: V.pop(k) for k in 'XYZ' if k in V}; arc = {k: V.pop(k) for k in 'JK' if k in V}
        if ax:
            g = s.modal['g']; p = list(s.pos); mach = 53 in G
            if not mach: assert s.modal['wcs'], 'no work offset yet'
            for k, q in zip('XYZ', range(3)):
                if k in ax: p[q] = ax[k] if mach else ax[k]+s.off[s.modal['wcs']][q]+((s.len[s.modal['h']] if s.modal['h'] else 0) if q == 2 else 0)
            if not mach and 'Z' in ax: assert s.modal['h'] == s.tool and s.tool, 'Z move without tool length'
            if mach: assert g in ('G00',), 'G53 only with G00 here'
            if g != 'G00': assert s.modal['f'], 'no feed'
            if g in ('G02', 'G03'):
                assert s.modal['plane'] == 'G19' and set(arc) == {'J','K'}, 'arc'; cy, cz = s.pos[1]+arc['J'], s.pos[2]+arc['K']; r0, r1 = math.hypot(s.pos[1]-cy, s.pos[2]-cz), math.hypot(p[1]-cy, p[2]-cz); assert abs(r0-r1) < .0005, 'arc ends do not match : %.4f %.4f' % (r0, r1)
                a0, a1 = math.atan2(s.pos[2]-cz, s.pos[1]-cy), math.atan2(p[2]-cz, p[1]-cy); d = (a1-a0) % (2*math.pi) if g == 'G03' else -((a0-a1) % (2*math.pi)); s.out('arc', a=tuple(s.pos), b=tuple(p), c=(cy, cz), r=r0, a0=a0, d=d, f=s.modal['f'])
            else: s.out('move', g=g, a=tuple(s.pos), b=tuple(p), f=s.modal['f'] if g == 'G01' else None)
            for q, (lo, hi) in enumerate(s.LIM): assert lo-1e-6 <= p[q] <= hi+1e-6, 'over travel %s %.3f' % ('XYZ'[q], p[q])
            s.pos = p
        else: assert not arc
        if Mc:
            m = Mc[0]
            if m == 6: assert tl, 'T?'; s.tool = int(tl); tl = None; s.modal['h'] = 0; s.pos = [s.pos[0], s.pos[1], 0.0]; s.out('tool', n=s.tool)
            elif m in (98, 97):
                P = int(V.pop('P')); s.run(P)
            elif m == 99: return ('end', None)
            elif m in (29, 59, 69): s.out('m', m=m, p=int(V.pop('P')))
            elif m == 3: assert sp, 'S?'; s.out('spin', rpm=sp); sp = None
            elif m in (5, 9, 19, 0): s.out('m', m=m, p=None, text=(re.search(r'\((.*)\)', raw) or [0, ''])[1])
            elif m == 130: s.out('m', m=130, p=None, text=re.fullmatch(r'M130 \((\w+\.png)\)', raw).group(1))
            elif m == 30: s.out('m', m=30, p=None); raise StopIteration
            else: raise Err('M%d?' % m)
        assert not V and sp is None and tl is None, ('left over', V, sp, tl); return None
