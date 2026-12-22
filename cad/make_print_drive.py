"""Files of the vise drive for a 10 in FDM printer.   python3 make_print_drive.py
  ../print/8_vise_drive_for_a_10_inch_printer/   one STL a part, standing the way it prints
  ../step/vise_drive_print/                      the same parts as STEP, where they sit in the drive"""
import os, sys
from model2 import *
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'parts'))
import make_print as mp, stepwrite, brep as _br
from stepwrite import Step, brep
REPO = os.path.dirname(HERE); STL = REPO+'/print/8_vise_drive_for_a_10_inch_printer'; STEP = REPO+'/step/vise_drive_print'
def fname(k, name, q): return '%s_%s' % (k, mp.slug(name))
def one(path, name, s, col):
    f = Step(name); f.head(); f.part(name, [brep(s, name)], col); f.save(path); m = _br.StepModel(path); v = 0
    for nm, c, sols in m.parts():
        for s_ in sols: V, N, T = _br.mesh_solid(m.solid(s_)); assert _br.check_watertight(V, T) == 0, name; v += _br.volume(V, T)
    assert abs(v/s.vol()-1) < .003, (name, v, s.vol()); return v
def run():
    for go in range(12):                                        # the solid cutter nudges things a hair differently each time, so build again until every part writes
        try: P, K = make_p(); [brep(s, k) for k, (s, *_) in K['PRINT'].items()]; break
        except Exception as e: print('build', go+1, type(e).__name__, str(e)[:80])
    for d, e in ((STL, '.stl'), (STEP, '.step')):
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            if f.endswith(e): os.remove(os.path.join(d, f))
    R = []
    for k, (s, q, name, up) in sorted(K['PRINT'].items()):
        V = mp.turned(s.V, *up); assert mp.tight(V, s.T), k; mp.write('%s/%s_x%d.stl' % (STL, fname(k, name, q), q), V, s.T, 'DX6 vise drive for FDM, %s %s, mm' % (k, name)); one('%s/%s.step' % (STEP, fname(k, name, q)), fname(k, name, q), s, (.95,.55,.2)); R.append((k, name, q, V.max(0)))
    return P, K, R
if __name__ == '__main__':
    P, K, R = run()
    for k, n, q, d in R: print('%-3s %-28s x%d  %.1f x %.1f x %.1f mm' % (k, n, q, *d))
