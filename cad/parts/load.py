"""the 35 made parts, read back from the STEP files in ../../step"""
import sys, os, glob, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.dirname(HERE))
import brep_setup
from solidkit import *
import brep as _br
ROOT = REPO+'/step/'
FILES = {os.path.basename(p).split('_')[0]: p for p in glob.glob(ROOT+'*/machined/*.step')}
ORDER = ['B%d' % i for i in (1,2,3,6,7)]+['S%d' % i for i in range(1,5)]+['G%d' % i for i in range(1,13)]+['C%d' % i for i in (*range(1,11),14,11,12,13)]     # in the order of the parts page
CAMERA = ['E%d' % i for i in range(1, 13)]                    # the camera box. Not in the parts list of the cell
def load(k):
    m = _br.StepModel(FILES[k]); nm, col, sols = m.parts()[0]; assert len(m.parts()) == 1 and len(sols) == 1; S = m.solid(sols[0]); V, N, T = _br.mesh_solid(S); assert _br.check_watertight(V, T) == 0, k; return S, V, N, T
if __name__ == '__main__':
    assert sorted(FILES) == sorted(ORDER+CAMERA), set(FILES) ^ set(ORDER+CAMERA)
    for k in ORDER:
        S, V, N, T = load(k); lo, hi = V.min(0), V.max(0); d = hi-lo; ks = {}
        for f in S.faces: ks[f.surf.k] = ks.get(f.surf.k, 0)+1
        print('%-4s %-42s %7.2f %7.2f %7.2f mm  %s in  vol %9.1f  faces %3d %s tris %d' % (k, os.path.basename(FILES[k])[:-5], *d, ' x '.join('%.3f' % (x/25.4) for x in d), _br.volume(V, T), len(S.faces), ks, len(T)))
