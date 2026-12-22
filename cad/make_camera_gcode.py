"""Writes the Haas programs for the camera box, from the ones for the relay box. Two folders again, with and without macros.   python3 make_camera_gcode.py

What is different :
  O08130 to O08137  an order is a picture with a QR code (M130) and a stop (M00). The camera box reads it, does it, and presses CYCLE START
  O08110            only picks the right one of those
  O08111            M19 at the top of every travel, because M00 may let go of the spindle
  O08100, O08150    show READY first, then stop once for a person. The camera box never presses CYCLE START with READY on the screen"""
import os, glob, shutil
import cellsim as cs, make_no_macros as plain
OUT = cs.GC+'camera_box/'
STOP = 'M00 (THE CAMERA BOX PRESSES CYCLE START WHEN IT IS DONE)'
def order(n): return ['%', 'O0813%d (%s)' % (n, plain.ORD[n] if n else 'TRIES OUT THE CAMERA BOX. NOTHING MOVES'), 'M130 (C%d.png)' % n, STOP, 'M130 (READY.png)', 'G04 P0.3 (THE FINGER LETS GO)', 'M99', '%']
def write(p, L): open(p, 'w', newline='').write('\r\n'.join(L)+'\r\n')
def edit(p, *pairs):
    t = open(p, newline='').read()
    for a, b in pairs: a = a.replace('\n', '\r\n'); assert t.count(a) == 1, (p, a); t = t.replace(a, b.replace('\n', '\r\n'))
    open(p, 'w', newline='').write(t)
def macros(out):
    shutil.copytree(cs.GC+'with_macros', out); [write(out+'/O0813%d.nc' % n, order(n)) for n in range(8)]
    write(out+'/O08110.nc', ['%', 'O08110 (SHOW AN ORDER TO THE CAMERA BOX. G65 P8110 C NUMBER)', '(C1. VISE 1 CLAMP    C2. VISE 1 OPEN)', '(C3. VISE 2 CLAMP    C4. VISE 2 OPEN)', '(C5. GRIP    C6. LET GO    C7. CLOSE FOR THE CAROUSEL)', '(C0. TRIES OUT THE CAMERA BOX. NOTHING MOVES)', '(THE PICTURES COME FROM THE CAMERA BOX TOO, ON A USB STICK)', '#1=ROUND[#3]', 'M98 P[8130+#1]', 'M99', '%'])
    edit(out+'/O08111.nc', ('G53 G00 Z#10024\n', 'G53 G00 Z#10024\nM19 (SQUARE TO THE VISES AGAIN. M00 MAY LET GO OF THE SPINDLE)\n'))
    edit(out+'/O08100.nc', ('G20 G17 G40 G49 G80 G90 G94\nG65 P8101', 'M130 (READY.png)\nM00 (PRESS CYCLE START YOURSELF THIS TIME. THE CAMERA BOX WAITS FOR ORDERS)\nG20 G17 G40 G49 G80 G90 G94\nG65 P8101'))
def simple(src, out):
    plain.build(out, src, order); edit(out+'/O08150.nc', ('M00 (CHECK: VISES EMPTY, RIGHT TRAY FULL, LEFT TRAY EMPTY, CAPS ON)', 'M130 (READY.png)\nM00 (CHECK: VISES EMPTY, RIGHT TRAY FULL, LEFT TRAY EMPTY, CAPS ON)'))
if __name__ == '__main__':
    for k in ('with_macros', 'no_macros'): shutil.rmtree(OUT+k, ignore_errors=True)
    macros(OUT+'with_macros'); simple(OUT+'with_macros', OUT+'no_macros')
    cs.tries(OUT+'with_macros')
    for k, f, m in (('relays', 'with_macros', 8100), ('camera box', 'camera_box/with_macros', 8100), ('relays, no macros', 'no_macros', 8150), ('camera box, no macros', 'camera_box/no_macros', 8150)):
        c, h = cs.play(cs.GC+f, main=m, probe=False) if m == 8100 else cs.play(cs.GC+f, main=m); print('%-22s %3d orders, %d cuts, %.1f minutes' % (k, len(c.orders), c.cut, c.t/60))
