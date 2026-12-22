#!/usr/bin/env python3
"""Tests of the computer's program on a PC, with the radio board's real program and a simulated Haas behind it.   python3 test_pi.py
Needs g++, ffmpeg, OpenCV, Pillow. With --serve it keeps running, and the touchscreen is at http://127.0.0.1:8000"""
import collections
import json
import math
import os
import pty
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tty
import urllib.error
import urllib.parse
import urllib.request

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import box                                                       # noqa: E402
import picture                                                   # noqa: E402
import settings                                                  # noqa: E402
import stick                                                     # noqa: E402
import video                                                     # noqa: E402

TEST = os.path.join(os.path.dirname(HERE), 'test')
video.MINUTE, video.BEFORE, video.AFTER = 2, 3, 3                 # a minute takes two seconds here
KEY = 'a key for testing'
bad = total = 0


def check(ok, what, more=''):
    global bad, total
    total += 1
    bad += not ok
    print('%s  %s%s' % ('pass' if ok else 'FAIL', what, ' : ' + str(more) if more != '' else ''), flush=True)


# ---------------------------------------------------------------- the Haas's screen from where the camera sits. Sizes as in cad/camera_box.py
_px, _pz, _TH = (lambda u: (u - 9) * 25.4), (lambda v: -7.62 - v * 25.4), math.radians(43.5)
_N, _U, _C = np.array([0, math.cos(_TH), -math.sin(_TH)]), np.array([0, math.sin(_TH), math.cos(_TH)]), np.array([72, -106.2, .5])


def view(pic, size=(1536, 864), shift=(0, 0, 0), turn=0.0, window=(9.55, 16.9, 1.1, 6.0)):
    w, h = size
    f = w / 2 / math.tan(math.radians(51))
    n = _N * math.cos(turn) + np.array([math.sin(turn), 0, 0])
    x = np.cross(_U, n) * -1
    P = [[_px(window[a]), 1, _pz(window[b])] for a, b in ((0, 2), (1, 2), (1, 3), (0, 3))]
    d = [np.array(p) - _C - np.array(shift) for p in P]
    dst = np.float32([[w / 2 + f * (v @ x) / (v @ n), h / 2 - f * (v @ _U) / (v @ n)] for v in d])
    a, b = pic.shape[:2]
    return cv2.warpPerspective(pic, cv2.getPerspectiveTransform(np.float32([[0, 0], [b, 0], [b, a], [0, a]]), dst), size, flags=cv2.INTER_AREA, borderValue=62)


class Cell:
    """starts test/pi_cell.cpp and talks to it"""

    def __init__(self):
        exe = os.path.join(TEST, 'build', 'pi_cell')
        self.master, slave = pty.openpty()
        tty.setraw(self.master)
        tty.setraw(slave)
        self.port = os.ttyname(slave)
        see, tell = os.pipe(), os.pipe()

        def fds():
            os.dup2(see[1], 13)
            os.dup2(tell[0], 14)
            os.dup2(13, 3)
            os.dup2(14, 4)
        self.p = subprocess.Popen([exe], stdin=self.master, stdout=self.master, preexec_fn=fds, close_fds=False)
        self.tell, self.w = tell[1], [0] * 9
        threading.Thread(target=self._read, args=(os.fdopen(see[0]),), daemon=True).start()

    def _read(self, f):
        for l in f:
            if l.startswith('W '):
                self.w = [int(x) for x in l.split()[1:]]

    shown = property(lambda s: s.w[1])
    light = property(lambda s: s.w[2])
    state = property(lambda s: s.w[3])
    orders = property(lambda s: s.w[4])
    presses = property(lambda s: s.w[5])

    def do(self, line):
        os.write(self.tell, line.encode() + b'\n')


AUD = b'\0\0\0\1\x09'


class Feed:
    """the camera's encoder : one picture after the other goes into the recorder"""

    def __init__(self, to):
        with open(os.path.join(TEST, 'build', 'test.h264'), 'rb') as f:
            self.p = [AUD + x for x in f.read().split(AUD)[1:]]
        self.to, self.on = to, False
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        i, t = 0, time.monotonic()
        while True:
            t += 1 / 12
            time.sleep(max(0, t - time.monotonic()))
            if self.on:
                self.to(self.p[i % len(self.p)])
            i = i + 1 if self.on else 0                          # it starts with a whole picture


class Camera:
    """what the camera would see of it, 12 times a second, 100 ms late, with noise"""

    def __init__(self, cell, link):
        self.cell, self.link, self.cache, self.late, self.dark, self.box = cell, link, {}, collections.deque(maxlen=2), False, None
        self.noise = np.random.default_rng(1).normal(0, 5, (864, 1536)).astype(np.int16)
        self.feed = Feed(lambda x: self.box.writers['screen'].write(x) if self.box and 'screen' in self.box.writers else 0)

    def record(self, on):
        self.feed.on = on

    def frame(self):
        time.sleep(1 / 12)
        self.late.append(self.cell.shown)
        n = self.late[0]
        if self.dark or n < 0 or n not in self.link.codes:
            return np.full((864, 1536), 60, np.uint8)
        if n not in self.cache:
            self.cache[n] = np.clip(view(np.array(picture.draw(self.link.codes[n], picture.NAMES[n]).convert('L'))).astype(np.int16) + self.noise, 0, 255).astype(np.uint8)
        return self.cache[n]


def until(f, seconds):
    t = time.time()
    while time.time() - t < seconds:
        if f():
            return True
        time.sleep(.05)
    return bool(f())


def get(path, headers={}, port=8000):
    try:
        with urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:%d%s' % (port, path), headers=headers), timeout=10) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b''


def post(path, **q):
    with urllib.request.urlopen('http://127.0.0.1:8000' + path, urllib.parse.urlencode(q).encode(), timeout=10) as r:
        return r.read().decode()


def reading():
    print('--- reading codes')
    text, rng = '1C8W4Y7KQ2', np.random.default_rng(2)
    pic = np.array(picture.draw(text, 'VISE 1 CLAMP').convert('L'))
    good, wrong, t, looks = {'': 0, 'beside': 0, 'on': 0}, 0, 0, 0
    for i in range(300):                                         # the box a little off its place, turned, out of focus, dim or glaring, a noisy picture
        g = view(pic, shift=rng.uniform(-12, 12, 3), turn=math.radians(rng.uniform(-8, 8)))
        g = cv2.GaussianBlur(g, (0, 0), rng.uniform(.3, 2.2)).astype(np.float32) * rng.uniform(.35, 1.2) + rng.uniform(0, 40)
        where = ('', 'beside', 'on')[i % 3]                      # a lamp mirrored in the glass, as wide as a seventh of the code
        if where:
            cv2.circle(g, (int(rng.uniform(1160, 1300) if where == 'beside' else rng.uniform(560, 1000)), int(rng.uniform(200, 560))), 34, 255, -1)
        r, got = picture.Reader(), set()
        for _ in range(4):                                       # a third of a second
            x = np.clip(g + rng.normal(0, 5, g.shape), 0, 255).astype(np.uint8)
            a = time.perf_counter()
            got.add(r.read(x))
            t, looks = t + time.perf_counter() - a, looks + 1
        good[where] += text in got
        wrong += bool(got - {None, text})
    check(wrong == 0 and good[''] >= 98 and good['beside'] >= 98, 'the code in 300 poor pictures, none read wrong', 'clear %d of 100, with a lamp mirrored beside it %d, on top of it %d. %.0f ms a look here' % (good[''], good['beside'], good['on'], 1000 * t / looks))
    r = picture.Reader()
    check(all(r.read(np.clip(rng.normal(120, 60, (864, 1536)), 0, 255).astype(np.uint8)) is None for _ in range(5)), 'nothing in noise')
    other = view(np.array(picture.draw('HELLO12345', 'X').convert('L')))
    check(r.read(other) == 'HELLO12345', 'a strange code is read, and the radio board turns it down')
    d = tempfile.mkdtemp()
    picture.write_all(d, {n: ('R' if n == 8 else str(n)) + 'C8W4Y7KQ2' for n in range(9)})
    check(sorted(os.listdir(d)) == sorted(picture.FILES) and all(cv2.imread(os.path.join(d, f)).shape == (512, 768, 3) for f in picture.FILES), 'nine pictures for the Haas, and all read back')


def settings_():
    print('--- settings as text')
    vise = [0, 13.56, 2.0, .4, 1.2, .15, 1, 0, 1, 46, 1, 0]
    grip = [0, 1.2, 3.6, 0, 1.2, .15, 1, 0, -1, 150, 0, 90.5 - 3.175 * 7]
    U = [{'u': 1, 'set': vise}, {'u': 2, 'set': vise}, {'u': 3, 'set': grip}]
    t = settings.write(U, 'today')
    check('Torque = 10   (ft-lb)' in t and 'Finger tooth = 7' in t and 'Opens by = 0.25' in t, 'readable', t.split('\r\n')[3:6])
    check(settings.read(t, U) == [], 'loading it back unchanged changes nothing')
    p = settings.read(t.replace('Torque = 10 ', 'Torque = 15.5 ', 1).replace('Finger tooth = 7', 'Finger tooth = 0'), U)
    check([x[2:6] for x in p] == [['Vise 1', 'Torque', 10.0, 15.5], ['Gripper', 'Finger tooth', 7.0, 0.0]], 'only the changes', p)
    check(abs(float(settings.order(1, 1, 15.5, U).split()[3]) - 15.5 * 1.3558) < 1e-3, 'torque goes out in Nm', settings.order(1, 1, 15.5, U))
    for wrong, why in (('Torque = 99', 'goes from'), ('Torque = lots', 'not a number'), ('Torqe = 9', 'no setting called'), ('Torque = nan', 'goes from')):
        try:
            settings.read(t.replace('Torque = 10', wrong, 1), U)
            check(False, wrong)
        except ValueError as e:
            check(why in str(e) and 'Line 5' in str(e), wrong, e)


def recorder():
    print('--- the recorder')
    d = tempfile.mkdtemp()
    k = video.Keeper(d)
    w = video.Writer(k, 'screen', box.PIPE, True)
    w.tick()
    Feed(w.write).on = True
    ok = until(lambda: len(k.files('screen')) >= 5, 25)
    check(ok, 'a new file every minute (2 s here)', [os.path.basename(p) for _, p in k.files('screen')][:3])
    now = time.time()
    k.trouble('Vise 1 No part found. The jaws...', now)
    k.trouble('Vise 1 again', now + 1)
    until(lambda: time.time() > now + video.AFTER + video.MINUTE + 6, 30)
    k.tick()
    c = k.kept()
    check(len(c) == 1 and 2 <= len(c[0]['files']) <= 5, 'kept what lies around the trouble, once', c)
    p = os.path.join(k.dir('KEPT'), c[0]['name'], c[0]['files'][0]) if c else ''
    until(lambda: os.path.getsize(k.files('screen')[-1][1]) > 200000, 6)      # not in the first half second of a new file
    w.p.kill()
    w.p.wait()
    last = k.files('screen')[-1][1]
    n = [subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() for f in (p, last)]
    check(all(x.isdigit() and int(x) > 5 for x in n), 'the files play, also the one that was cut off', n)
    before = len(k.files('screen'))
    left = [0]
    k.usage = lambda r: collections.namedtuple('U', 'total used free')(1000, 0, left[0])
    F = k.files('screen')
    k.usage = lambda r: collections.namedtuple('U', 'total used free')(1000, 0, 100 if len(k.files('screen')) <= before - 2 else 10)
    k.tidy()
    check([p for _, p in k.files('screen')] == [p for _, p in F[2:]], 'card full : the two oldest go')
    k.usage = lambda r: collections.namedtuple('U', 'total used free')(1000, 0, 0)
    k.tidy()
    check(len(k.files('screen')) == 1 and len(k.kept()) == 0, 'the newest file always stays')
    shutil.rmtree(d)


def whole():
    print('--- all of it together')
    card, st = tempfile.mkdtemp(), tempfile.mkdtemp()
    c = Cell()
    link = box.Link(c.port)
    cam = Camera(c, link)
    usb = stick.Folder(card, st)
    b = box.Box(link, cam, usb, {'sources': {'screen': (box.PIPE, True)}, 'programs': os.path.join(HERE, '..', '..', 'gcode', 'camera_box')})
    cam.box = b
    threading.Thread(target=box.server(b, 8000).serve_forever, daemon=True).start()
    check(until(lambda: link.alive() and len(link.codes) == 9 and link.state['cell']['units'][2]['seen'], 15), 'the radio board answers and hands out nine codes')
    if '--serve' in sys.argv:
        print('http://127.0.0.1:8000   type  start 6 5 1 6 7,  reset,  door 1,  part 0 ...')
        for l in sys.stdin:
            c.do(l.strip())
        while True:
            time.sleep(1)
    c.do('start 6 5 1 6 7')
    seen = set()
    ok = until(lambda: seen.add(link.state.get('eye', {}).get('step')) or c.orders == 5 and c.state == 0, 60)
    check(ok and c.presses == 5 and c.w[6] == 1, 'five orders : read off the screen, done, and CYCLE START pressed', 'orders %d, presses %d, steps seen %s, %.1f pictures a second' % (c.orders, c.presses, sorted(x for x in seen if x is not None), b.fps))
    s = json.loads(get('/state')[1])
    check(s['cell']['units'][0]['state'] == 1 and s['settings']['1'][0][1] == 'Torque' and s['video']['on'], 'the touchscreen hears about it', s['settings']['1'][0])
    check(b'<!DOCTYPE html>' in get('/')[1], 'and gets its page')
    check(all(post('/send', l=x) == 'The radio board does not answer.' for x in ('c 1C8W4Y7KQ2', 's 1 1 40', 'd 1 1\nd 2 1', 'd 9 1', 'zz', '')), 'the touchscreen can\'t say just anything')
    check(all(get(x)[0] == 404 for x in ('/clip/..%2F..%2Fetc%2Fpasswd', '/clip//etc/passwd', '/box.py', '/clip/x')), 'and no file but the kept clips can be read')
    c.do('part 0')
    c.do('start 6 5')
    ok = until(lambda: 'No part' in link.state['eye']['fault'], 40)
    check(ok and c.state == 2, 'the gripper finds nothing : the Haas stays stopped', link.state['eye']['fault'])
    p = c.presses
    post('/send', l='m 1')                                       # the jaws have closed on nothing : open them by hand, put the part in
    until(lambda: link.state['cell']['manual'] and not link.state['cell']['doing'][0], 3)
    post('/send', l='d 3 2')
    until(lambda: link.state['cell']['units'][2]['state'] == 2 and not link.state['cell']['doing'][0], 10)
    c.do('part 1')
    post('/send', l='m 0')
    ok = until(lambda: link.state['eye']['asks'], 8)
    post('/send', l='a')
    check(ok and until(lambda: c.state == 0 and c.w[8] == 1, 30) and c.presses == p + 1, 'opened by hand, part put in, Do it : goes on')
    check(until(lambda: any('Gripper' in k['name'] for k in b.keeper.kept()), 20), 'the video around it is kept', [k['name'] for k in b.keeper.kept()])
    k = b.keeper.kept()[0]
    u = '/clip/' + urllib.parse.quote(k['name'] + '/' + k['files'][0])
    r = get(u, {'Range': 'bytes=0-99'})
    check(r[0] == 206 and len(r[1]) == 100 and b'ftyp' in r[1], 'and the touchscreen can play it')
    log = open(os.path.join(card, 'LOG', os.listdir(os.path.join(card, 'LOG'))[0]), newline='').read()
    L = log.strip().split('\r\n')
    check('Vise 1, clamp: done' in log and log.count('Gripper, clamp: No part found') == 1 and L == sorted(L, key=lambda x: x[:8]) and len(set(L)) == len(L), 'written down in the log, each once', '%d lines, for example  %s' % (len(L), L[-3]))
    b.logged = None                                              # as if the computer had just been started
    time.sleep(1.5)
    with open(os.path.join(card, 'LOG', os.listdir(os.path.join(card, 'LOG'))[0]), newline='') as f:
        check(f.read().strip().split('\r\n') == L, 'and not again after a restart')
    # the stick
    busy = lambda: until(lambda: not b.job, 40)
    post('/stick', do='save'); busy()
    t = open(os.path.join(st, 'DX6', 'SETTINGS.txt'), newline='').read()
    check('[Vise 2]' in t and 'Torque = 10 ' in t, 'settings saved on the stick')
    open(os.path.join(st, 'DX6', 'SETTINGS.txt'), 'w').write(t.replace('Torque = 10 ', 'Torque = 12 ', 1))
    post('/stick', do='load'); busy()
    check(b.plan and b.plan[0][2:6] == ['Vise 1', 'Torque', 10.0, 12.0], 'changed on a PC and loaded : it asks first', b.plan)
    post('/stick', do='yes'); busy()
    check('Manual' in b.said[0], 'not without Manual', b.said[0])
    post('/send', l='m 1'); until(lambda: link.state['cell']['manual'], 3)
    post('/stick', do='load'); busy()
    post('/stick', do='yes'); busy()
    check(until(lambda: settings.shown(b.units())[1][0][3] == 12, 5), 'with Manual on : the vise has the new torque', settings.shown(b.units())[1][0])
    check(post('/set', u=1, k=1, v=99).startswith('Torque goes from'), 'too much torque is turned down')
    post('/send', l='m 0')
    post('/stick', do='haas'); busy()
    F = sorted(os.listdir(os.path.join(st, 'DX6_HAAS', 'no_macros')))
    check('READY.png' in F and 'O04322.nc' in F and 'O04341.nc' in F, 'pictures and programs for the Haas', len(F))
    post('/stick', do='kept'); busy()
    post('/stick', do='last', s=20); busy()
    V = [os.path.join(a, x) for a, _, f in os.walk(os.path.join(st, 'DX6', 'VIDEO')) for x in f]
    n = sum(len(k['files']) for k in b.keeper.kept())
    check(len(V) >= n + 5 and not any('.part' in v for v in V), 'video copied', '%d kept, and %d of the last 20 s. %s' % (n, len(V) - n, b.said[0]))
    usb.there = False
    time.sleep(1.2)
    post('/stick', do='kept'); busy()
    check('no USB stick' in b.said[0], 'stick gone', b.said[0])
    # trouble
    cam.dark = True
    p = c.presses
    c.do('start 2')
    time.sleep(7)
    check(c.presses == p and c.state == 2, 'camera sees nothing : nothing happens')
    cam.dark = False
    check(until(lambda: c.state == 0, 20) and c.presses == p + 1, 'it sees again : goes on')
    c.do('quit')
    check(until(lambda: not link.alive(), 5) and json.loads(get('/state')[1])['alive'] is False, 'radio board gone : the page says so')
    [w.stop() for w in b.writers.values()]
    shutil.rmtree(card, ignore_errors=True)
    shutil.rmtree(st, ignore_errors=True)


if __name__ == '__main__':
    os.makedirs(os.path.join(TEST, 'build'), exist_ok=True)
    for f in ('eye.h', 'finger.h', 'desk.h'):
        shutil.copy(os.path.join(HERE, '..', 'camera_box', f), os.path.join(TEST, 'build'))
    subprocess.run(['g++', '-std=c++17', '-O2', '-w', '-DCELL_TEST', '-I.', '-I../drive', '-Ibuild', 'pi_cell.cpp', '-o', 'build/pi_cell'], cwd=TEST, check=True)
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc2=size=1280x720:rate=12,noise=alls=30:allf=t', '-t', '10', '-c:v', 'libx264', '-preset', 'ultrafast', '-b:v', '2.5M',
                    '-g', '12', '-bf', '0', '-x264-params', 'aud=1:repeat-headers=1', '-pix_fmt', 'yuv420p', os.path.join(TEST, 'build', 'test.h264')], check=True)
    if '--serve' not in sys.argv:
        reading()
        settings_()
        recorder()
    whole()
    print('\n%d checks, %d failed' % (total, bad))
    os._exit(bad != 0)
