"""The whole model.  make_b() : one vise drive with the clamp sensor, on its vise.   make_p() : the same drive for a 3D printer.   make_g() : the gripper in its tool holder.   make_c() : the camera box on the Haas's control.   All give back (solids by name, the names and sizes they were drawn with).
python3 model2.py builds all three and says whether every solid is closed."""
import math, os, time
import meshkit
from meshkit import *
D_ = os.path.dirname(os.path.abspath(__file__))
def _ns(*files):
    ns = {k: getattr(meshkit, k) for k in dir(meshkit) if not k.startswith('__')}
    for f in files: exec(compile(open(os.path.join(D_, f)).read(), f, 'exec'), ns)
    return ns
def make_b():
    K = _ns('vise.py', 'drive_b.py', 'wires_b.py', 'sensor_b.py'); K['build_b'](); K['wires_b'](); K['sensor_b'](); return {k: v for k, v in K['P'].items() if v is not None}, K
def make_p():
    """the vise drive again, drawn for a 10 in FDM printer"""
    K = _ns('vise.py', 'drive_b.py', 'wires_b.py', 'sensor_b.py', 'print_b.py'); K['build_b'](); K['wires_b'](); K['sensor_b'](); K['build_p'](); return {k: v for k, v in K['P'].items() if v is not None}, K
def make_g(n=0):
    """n : how many teeth in from the outer end the fingers sit, 0 to 28"""
    K = _ns('vise.py', 'wires_b.py', 'gripper.py'); K['build_g'](n); return {k: v for k, v in K['P'].items() if v is not None}, K
def make_c():
    K = _ns('vise.py', 'wires_b.py', 'camera_box.py'); K['build_c'](); return {k: v for k, v in K['P'].items() if v is not None}, K
if __name__ == '__main__':
    for nm, f in (('vise drive', make_b), ('gripper', make_g), ('camera box', make_c)):
        t = time.time(); P, K = f(); bad = [(k, o) for k, s in P.items() for o in [s.open() if isinstance(s, Sol) else s.weld().open()] if o]
        print('%s : %d solids in %.1f s, not closed : %s' % (nm, len(P), time.time()-t, bad or 'none'))
