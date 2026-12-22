"""The program numbers on the Haas, all in one place : 28 in a row, from START.
   python3 onumbers.py            lists them
   python3 onumbers.py 6001       moves the whole set, programs and documents, so that it starts there. Then run make_no_macros.py, make_camera_gcode.py and cellsim.py
Pick a START that ends in 1 : then the last digit of an order program is the number of the order. Stay out of the 9000s, where the probe's own programs are."""
import glob, os, re, sys
START = 4321
MAIN, PLAIN, SETTINGS, OP1, OP2, ORDER, TRAVEL, PICK, PUT, CAP_OFF, CAP_ON, LOAD, UNLOAD, FLIP, FAN, SWAP, INTO_LEFT, TAKE, PROBE = range(START, START+19)
ORDERS = START+19                                               # eight of them, for the orders 0 to 7
PROBE_ONE = START+27
WHAT = ['main program', 'main program, no macros', 'settings', 'your Op 1', 'your Op 2', 'send an order', 'travel', 'pick up', 'put down', 'cap off', 'cap back on', 'load a vise', 'unload a vise', 'flip', 'chip fan', 'tray swap',
        'into the left tray', 'take a blank', 'probe check', *('order %d, %s' % x for x in enumerate(['try out', 'vise 1 clamp', 'vise 1 open', 'vise 2 clamp', 'vise 2 open', 'grip', 'let go', 'close for the carousel'])), 'probe one part']
def name(n): return 'O%05d' % n
def swap(text, new):
    """new : old number -> new number. Changes O04321 and P4321, also P[4340+#1], and leaves every other number alone"""
    f = lambda m: m[1]+'%0*d' % (len(m[2]), new[int(m[2])]) if int(m[2]) in new else m[0]
    return re.sub(r'(\bP\[?)(\d{4,5})(?!\d)', f, re.sub(r'(\bO)(\d{5})(?!\d)', f, text))
def move(new, repo):
    """the hand-written programs, with their file names, and the documents. The rest is written by the scripts"""
    old = {p: open(p, newline='', encoding='utf-8').read() for p in glob.glob(repo+'/gcode/with_macros/*.nc')}; [os.remove(p) for p in old]
    for p, t in old.items(): n = int(os.path.basename(p)[1:6]); open(os.path.join(os.path.dirname(p), name(new[n])+'.nc'), 'w', newline='', encoding='utf-8').write(swap(t, new))
    for p in ('gcode/README.md', 'firmware/README.md', 'docs/manual.md', 'web/index.html', 'firmware/test/world.h', 'firmware/camera_pi/test_pi.py'):
        t = open(repo+'/'+p, newline='', encoding='utf-8').read(); open(repo+'/'+p, 'w', newline='', encoding='utf-8').write(swap(t, new))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        a = int(sys.argv[1]); assert 1 <= a <= 99999-27 and not (a < 10000 and a+27 >= 9000), 'not in the 9000s'; move({START+i: a+i for i in range(28)}, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        t = open(__file__).read(); open(__file__, 'w').write(t.replace('\nSTART = %d\n' % START, '\nSTART = %d\n' % a, 1)); START = a
    for i, w in enumerate(WHAT): print(name(START+i), w)
