"""Minimal ISO-10303-21 reader for the Open CASCADE AP214 files in this repo."""
import re, sys

TOK = re.compile(r"""
   (?P<ws>\s+|/\*.*?\*/)
 | (?P<str>'(?:[^']|'')*')
 | (?P<ref>\#\d+)
 | (?P<num>[+-]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?)
 | (?P<enum>\.[A-Za-z0-9_]+\.)
 | (?P<name>[A-Za-z_][A-Za-z0-9_]*)
 | (?P<p>[(),;=$*])
""", re.X | re.S)

class Ref(int):
    __slots__ = ()
    def __repr__(self): return '#%d' % int(self)

def parse(path):
    txt = open(path, encoding='latin-1').read()
    i = txt.index('DATA;') + 5
    j = txt.rindex('ENDSEC;')
    body = txt[i:j]
    toks = []
    pos = 0
    n = len(body)
    m = TOK.match
    while pos < n:
        g = m(body, pos)
        if not g: raise ValueError('bad token at %d: %r' % (pos, body[pos:pos+40]))
        k = g.lastgroup
        pos = g.end()
        if k == 'ws': continue
        s = g.group()
        if k == 'ref': toks.append(('r', Ref(s[1:])))
        elif k == 'num': toks.append(('n', float(s) if any(c in s for c in '.eE') else int(s)))
        elif k == 'str': toks.append(('s', s[1:-1].replace("''", "'")))
        elif k == 'enum': toks.append(('e', s))
        elif k == 'name': toks.append(('N', s.upper()))
        else: toks.append((s, s))
    ents = {}
    p = 0
    def plist(p):
        out = []
        assert toks[p][0] == '('; p += 1
        while toks[p][0] != ')':
            v, p = val(p)
            out.append(v)
            if toks[p][0] == ',': p += 1
        return out, p + 1
    def val(p):
        k, v = toks[p]
        if k in ('r', 'n', 's', 'e'): return v, p + 1
        if k in ('$', '*'): return None, p + 1
        if k == '(': return plist(p)
        if k == 'N':
            a, q = plist(p + 1)
            return (v, a), q
        raise ValueError(toks[p:p+5])
    while p < len(toks):
        assert toks[p][0] == 'r', toks[p:p+5]
        rid = toks[p][1]; p += 2
        if toks[p][0] == '(':            # complex entity
            p += 1; parts = {}
            while toks[p][0] != ')':
                nm = toks[p][1]
                a, p = plist(p + 1)
                parts[nm] = a
            p += 1
            ents[int(rid)] = ('*', parts)
        else:
            nm = toks[p][1]
            a, p = plist(p + 1)
            ents[int(rid)] = (nm, a)
        assert toks[p][0] == ';'; p += 1
    return ents

if __name__ == '__main__':
    E = parse(sys.argv[1])
    print(len(E))
