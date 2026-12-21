"""every pair of parts whose boxes touch, cut against each other.   python3 check_drive.py drive|gripper"""
import itertools, sys
from model2 import *
import solidkit, clash_fns as cf
P, K = {'drive': make_b, 'gripper': make_g}[sys.argv[1]](); S = {k: (v if isinstance(v, Sol) else v.weld()) for k, v in P.items()}; t = time.time(); n = 0; hits = []; box = {k: s.box() for k, s in S.items()}
SCREWS = ('gcs','gws','gsh','gms','grs','gweld','gAnsc','gBnsc','gAbsc','gBbsc','gAfsc','gBfsc','gArsc','gBrsc','gAplg','gBplg','as','ls','js','hs','jn','jr','ws','es','ps','ss','cs','pn','clamp','height','hset','vsups','vjb','scs','ds','ks','bplug')
for a, b in itertools.combinations(S, 2):
    la, ha = box[a]; lb, hb = box[b]
    if (la >= hb-1e-4).any() or (lb >= ha-1e-4).any() or {a[:4], b[:4]} == {'core','coil'}: continue
    n += 1
    try: v = overlap(S[a], S[b])
    except RuntimeError:
        v = None
        for tol, d in ((3e-4,0),(1e-5,1),(4e-4,2),(1e-3,3)):
            q = S[b].moved(np.array([1.1,.7,.9])*1e-4*d) if d else S[b]
            try: q = solidkit._op(S[a], q, 2, tol); v = abs(q.vol()) if len(q.T) else 0; break
            except RuntimeError: pass
        if v is None: k = max(cf.inside(S[a], S[b]), cf.inside(S[b], S[a])); print('sampled %s x %s : %d of 4000 points inside' % (a, b, k)); continue
    if v > .05: hits.append((v, a, b))
print(n, 'pairs whose boxes touch, %.1f s' % (time.time()-t)); th = [h for h in hits if h[1].startswith(SCREWS) or h[2].startswith(SCREWS)]
print('screw threads in tapped holes:', len(th), 'pairs, largest %.1f mm3' % max([h[0] for h in th] or [0]), ', '.join('%s>%s %.1f' % (h[1], h[2], h[0]) for h in sorted(th, reverse=True)[:14]))
JOIN = [('gscr','gAnut'),('gscr','gBnut'),('gbody','gchg'),('scab','ssw'),('scab','sgl'),('scab','wsa'),('scab','wsb'),('spin','sswp'),('gwa','gfuse'),('gwa','gwh'),('gwb','gwi'),('wb1','fuse'),('wc5','r1k'),('wc3','rterm'),('wc4','rterm'),('wp1','bms'),('wp2','bms'),('wp1','sockp'),('wp2','sockp'),('w9a','b9snap'),('w9b','b9snap'),('w9b','sock'),('w9a','wf1'),('wb1','sock'),('wb2','sock'),('wf1','d2'),('wd1','d1'),('wf1','buck'),('wd6','buck'),('wd6','sens')]+[(w, 'sleeve'+q) for q in 'ab' for w in ('wc1','wc2','wd1','wd2','wd6','wd7')]+[('taba','sleevea'),('tabb','sleeveb')]; rest = [h for h in hits if h not in th]; on = [h for h in rest if (h[1],h[2]) in JOIN or (h[2],h[1]) in JOIN]; print('wires where they join a plug, fuse or resistor, and three more threads:', len(on)); left = sorted([h for h in rest if h not in on], reverse=True); print('anything else:', '' if left else 'nothing'); [print('%10.2f  %s  x  %s' % h) for h in left]
