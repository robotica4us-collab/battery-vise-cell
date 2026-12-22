#!/usr/bin/env python3
"""The computer in the camera box. It reads the codes off the Haas's screen, records video, and runs the touchscreen.
It gives no orders of its own: every code goes to the radio board, which checks the signature and decides.   python3 box.py [settings file]"""
import contextlib
import http.server
import io
import json
import os
import re
import signal
import socketserver
import sys
import termios
import threading
import time
import urllib.parse

import picture
import settings
import stick
import video

HERE = os.path.dirname(os.path.abspath(__file__))
LINES = re.compile(r'^(m [01]|d [1-3] [1-7]|x|a|p [01]|f -?\d{1,2}|fo|fi|t)$')      # all that the touchscreen may say to the radio board. Settings go through settings.order()


FPS = 12
PIPE = ['-probesize', '200000', '-f', 'h264', '-framerate', str(FPS), '-use_wallclock_as_timestamps', '1', '-i', '-']      # the camera's encoder writes into ffmpeg's standard input


class Link:
    """the USB cable to the radio board, one line of text at a time"""

    def __init__(self, path, baud=921600):
        self.path, self.baud, self.fd = path, baud, None
        self.state, self.heard, self.codes, self.notes = {}, 0, {}, []      # state : the last J line
        self.lock = threading.Lock()
        threading.Thread(target=self._run, daemon=True).start()

    def _open(self):
        fd = os.open(self.path, os.O_RDWR | os.O_NOCTTY)
        a = termios.tcgetattr(fd)
        a[0] = a[1] = a[3] = 0                                    # nothing gets translated, echoed or held back
        a[2] = termios.CS8 | termios.CREAD | termios.CLOCAL       # no HUPCL : closing it doesn't restart the board
        a[4] = a[5] = getattr(termios, 'B%d' % self.baud)
        a[6][termios.VMIN], a[6][termios.VTIME] = 1, 0
        termios.tcsetattr(fd, termios.TCSANOW, a)
        return fd

    def _run(self):
        while True:
            try:
                self.fd = self._open()
                rest = b''
                self.send('k')
                while True:
                    b = os.read(self.fd, 8192)
                    if not b:
                        break
                    rest += b
                    *lines, rest = rest.split(b'\n')
                    for l in lines:
                        self._line(l.decode('utf-8', 'replace').strip())
                    rest = rest[-9000:]
            except OSError:
                pass
            if self.fd is not None:
                try:
                    os.close(self.fd)
                except OSError:
                    pass
            self.fd = None
            time.sleep(1)

    def _line(self, l):
        if l.startswith('J '):
            try:
                self.state = json.loads(l[2:])
                self.heard = time.monotonic()
            except ValueError:
                pass
            if len(self.codes) < len(picture.FILES) and int(time.monotonic()) % 5 == 0:
                self.send('k')
        elif l.startswith('K '):
            w = l.split(' ')
            if len(w) == 3 and w[1].isdigit() and int(w[1]) < len(picture.FILES):
                self.codes[int(w[1])] = w[2]
        elif l.startswith('M '):
            self.notes = self.notes[-9:] + [(time.monotonic(), l[2:])]

    def alive(self):
        return time.monotonic() - self.heard < 1.5

    def send(self, line):
        with self.lock:
            try:
                if self.fd is not None:
                    os.write(self.fd, line.encode() + b'\n')
                    return True
            except OSError:
                pass
        return False


class Picam:
    """Camera Module 3 Wide, looking at the Haas's screen. One picture stream for both: the codes and the recorder"""
    SIZE = (1536, 864)

    def __init__(self, writer=None):
        from picamera2 import Picamera2
        from picamera2.encoders import H264Encoder
        from picamera2.outputs import FileOutput
        from libcamera import controls
        self.cam = Picamera2()
        self.cam.configure(self.cam.create_video_configuration(main={'size': self.SIZE, 'format': 'YUV420'}, raw={'size': (2304, 1296)}, controls={'FrameRate': FPS}))      # that sensor size keeps the whole width of the lens
        self.cam.start()
        self.cam.set_controls({'AfMode': controls.AfModeEnum.Auto, 'AfRange': controls.AfRangeEnum.Macro, 'ExposureValue': -.7})
        self.focus()
        self.encoder, self.output = H264Encoder(bitrate=2500000, repeat=True, iperiod=FPS * 2), FileOutput(writer) if writer else None
        self.recording = False

    def focus(self):
        """once at the start, and from the touchscreen. The screen of the Haas doesn't move"""
        self.cam.autofocus_cycle()

    def record(self, on):
        if on and not self.recording and self.output:
            self.cam.start_encoder(self.encoder, self.output)
        if not on and self.recording:
            self.cam.stop_encoder()
        self.recording = on

    def frame(self):
        w, h = self.SIZE
        return self.cam.capture_array('main')[:h, :w]             # the gray part of a YUV picture


class Stream:
    """another camera instead, for tests on the bench : the address of a pet camera (rtsp://...), or the number of a webcam"""

    def __init__(self, source):
        import cv2
        os.environ.setdefault('OPENCV_FFMPEG_CAPTURE_OPTIONS', 'rtsp_transport;tcp|fflags;nobuffer')
        self.cv2, self.source, self.last, self.new = cv2, int(source) if str(source).isdigit() else source, None, threading.Condition()
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        while True:
            c = self.cv2.VideoCapture(self.source)
            while c.isOpened():
                ok, p = c.read()                                  # always take every picture, so that none is waiting
                if not ok:
                    break
                with self.new:
                    self.last = p
                    self.new.notify()
            c.release()
            time.sleep(2)

    def frame(self):
        with self.new:
            if not self.new.wait(3):
                raise OSError('no picture from ' + re.sub(r'//.*@', '//', str(self.source)))      # without the password
            p = self.last
        return self.cv2.cvtColor(p, self.cv2.COLOR_BGR2GRAY)


class Box:
    def __init__(self, link, camera, usb, conf):
        self.link, self.camera, self.usb, self.conf = link, camera, usb, conf
        self.reader, self.keeper, self.writers = picture.Reader(), None, {}
        self.seen, self.seen_at, self.fps, self.job, self.said, self.plan = None, 0, 0, None, ('', 0), None
        self.last_fault, self.logged, self.stick_in = '', None, False
        threading.Thread(target=self._look, daemon=True).start()
        threading.Thread(target=self._keep, daemon=True).start()

    # ---- the eye
    def _look(self):
        t0, n = time.monotonic(), 0
        while True:
            try:
                g = self.camera.frame()
                text = self.reader.read(g)
                self.link.send('c ' + text if text and re.match(r'^[ -~]{1,60}$', text) else 'n')
                if text:
                    self.seen, self.seen_at = text, time.monotonic()
                n += 1
                if n == 20:
                    self.fps, t0, n = 20 / (time.monotonic() - t0), time.monotonic(), 0
            except Exception as e:                                # without pictures the radio board stops trusting the screen by itself
                self.say('The camera has a problem: %s' % str(e)[:80])
                time.sleep(1)

    # ---- once a second : the card, the recorder, the log
    def _keep(self):
        while True:
            try:
                self.keep()
            except Exception as e:
                self.say('Recorder: %s' % str(e)[:90])
            time.sleep(1)

    def keep(self):
        self.stick_in = self.usb.present()
        root = self.usb.card()
        if not root:
            if self.keeper:
                [w.stop() for w in self.writers.values()]
                self.keeper, self.writers = None, {}
                if hasattr(self.camera, 'record'):
                    self.camera.record(False)
            return
        if not self.keeper or self.keeper.root != root:
            self.keeper = video.Keeper(root)
            self.writers = {}
        for name, (source, pipe) in self.conf.get('sources', {}).items():
            if name not in self.writers and (pipe or '://' in source[-1] or os.path.exists(source[source.index('-i') + 1])):
                self.writers[name] = video.Writer(self.keeper, name, source, pipe)
        ok = [w.tick() for w in self.writers.values()]
        if hasattr(self.camera, 'record') and 'screen' in self.writers:
            self.camera.record(ok[list(self.writers).index('screen')])
        self.keeper.tick()
        s = self.link.state
        for t, unit, result in self._log(root, s.get('cell', {}).get('log', [])):
            self.keeper.trouble(unit + ' ' + result, t)
        f = s.get('eye', {}).get('fault', '')                     # what only the radio board's eye knows : the Haas has been stopped, the light sensor is silent
        if f and f != self.last_fault:
            self.keeper.trouble(f)
        self.last_fault = f

    def _log(self, root, events):
        """every order and every fault, as text, one file a day. The radio board always reports its last 24, with their age in seconds. Gives back the faults that are new"""
        now, day = time.time(), time.strftime('%Y-%m-%d')
        file = os.path.join(root, 'LOG', day + '.txt')
        if self.logged is None:                                   # just started : what has been written down today?
            self.logged = []
            with contextlib.suppress(OSError):
                with open(file, encoding='utf-8') as f:
                    self.logged = [(time.mktime(time.strptime(day + l[:8], '%Y-%m-%d%H:%M:%S')), l[10:].strip()) for l in f.readlines()[-60:] if re.match(r'\d\d:\d\d:\d\d  ', l)]
        new, faults = [], []
        for age, unit, action, result, kind in reversed(events):
            e = (now - age, '%s, %s: %s' % (unit, action, result))
            if not any(e[1] == w and abs(e[0] - t) < 3 for t, w in self.logged):
                new.append(e)
                self.logged = self.logged[-60:] + [e]
                if kind == 2:
                    faults.append((e[0], unit, result))
        if new:
            os.makedirs(os.path.dirname(file), exist_ok=True)
            with open(file, 'a', encoding='utf-8', newline='') as f:
                f.writelines('%s  %s\r\n' % (time.strftime('%H:%M:%S', time.localtime(t)), w) for t, w in new)
        return faults

    # ---- the touchscreen
    def say(self, text):
        self.said = (text, time.monotonic())

    def units(self):
        return self.link.state.get('cell', {}).get('units', [])

    def report(self):
        now = time.monotonic()
        note = self.said if self.said[1] >= (self.link.notes[-1][0] if self.link.notes else 0) else (self.link.notes[-1][1], self.link.notes[-1][0])
        k = self.keeper
        return {'alive': self.link.alive(), **self.link.state, 'settings': settings.shown(self.units()) if self.units() else {}, 'say': note[0] if now - note[1] < 8 else '',
                'camera': {'fps': round(self.fps, 1), 'code': self.seen if now - self.seen_at < 1 else ''}, 'stick': self.stick_in, 'job': self.job, 'plan': self.plan,
                'video': {'on': bool(k) and any(w.p and w.p.poll() is None for w in self.writers.values()), 'card': bool(k), 'cameras': sorted(self.writers), 'hours': round(k.hours(), 2) if k else 0},
                'time': time.strftime('%H:%M'), 'date': time.strftime('%a %b %-d'), 'clock': time.time() > 1.75e9}

    def work(self, name, f, *a):
        """something that takes a while, one at a time"""
        if self.job:
            return 'Still busy with the last one.'
        self.job = {'name': name, 'done': 0, 'of': 0}

        def go():
            try:
                self.say(f(*a) or '')
            except (OSError, ValueError) as e:
                self.say(str(e))
            except Exception as e:
                self.say('That did not work: %s' % str(e)[:80])
            self.job = None
        threading.Thread(target=go, daemon=True).start()
        return ''

    def _progress(self, i, n):
        self.job = {**self.job, 'done': i, 'of': n}

    def post(self, path, q):
        """what a touch on the screen does. Gives back a text for the person, or ''"""
        if path == '/send':
            return '' if LINES.match(q.get('l', '')) and self.link.send(q['l']) else 'The radio board does not answer.'
        if path == '/set':
            return '' if self.link.send(settings.order(int(q['u']), int(q['k']), float(q['v']), self.units())) else 'The radio board does not answer.'
        if path == '/clock':
            y = time.strptime(q['t'], '%Y-%m-%d %H:%M')
            time.clock_settime(time.CLOCK_REALTIME, time.mktime(y))
            os.system('hwclock -w 2>/dev/null')
            return 'The clock is set.'
        if path == '/focus' and hasattr(self.camera, 'focus'):
            self.camera.focus()
            return 'The camera has focused again.'
        if path == '/keep' and self.keeper:
            self.keeper.trouble('kept by hand')
            return 'The last minute and the next one will be kept.'
        if path == '/stick':
            d = q.get('do')
            if d == 'kept' and self.keeper:
                return self.work('Copying the kept clips', stick.copy_kept, self.usb, self.keeper, self._progress)
            if d == 'last' and self.keeper:
                return self.work('Copying video', stick.copy_last, self.usb, self.keeper, min(86400, int(q['s'])), self._progress)
            if d == 'save':
                return self.work('Saving the settings', stick.save_settings, self.usb, self.units())
            if d == 'haas':
                return self.work('Writing pictures and programs', stick.write_haas, self.usb, dict(self.link.codes), self.conf['programs'])
            if d == 'load':
                self.plan = None
                return self.work('Reading the settings', self._plan)
            if d == 'yes' and self.plan:
                return self.work('Changing the settings', self._change)
            if d == 'no':
                self.plan = None
                return ''
        return 'That is not possible right now.'

    def _plan(self):
        self.plan = stick.load_settings(self.usb, self.units())
        return 'Nothing would change.' if not self.plan else ''

    def _change(self):
        """one setting after the other. Each one has to come back from its unit before it counts"""
        plan, self.plan, bad = self.plan, None, []
        if not self.link.state.get('cell', {}).get('manual'):
            raise OSError('Turn Manual on first.')
        for i, (u, k, unit, name, old, new, what) in enumerate(plan):
            self._progress(i, len(plan))
            self.link.send(settings.order(u, k, new, self.units()))
            t = time.monotonic()
            while time.monotonic() - t < 5:
                time.sleep(.1)
                v = next((r[3] for r in settings.shown(self.units()).get(u, []) if r[0] == k), None)
                if v is not None and abs(v - new) < 1.5 * 10 ** -next(r[5] for r in settings.UNITS[u][1] if r[0] == k):
                    break
            else:
                bad.append('%s, %s' % (unit, name))
        return '%d settings changed.' % len(plan) if not bad else 'These did not come back from the unit: ' + '; '.join(bad[:3])


def server(box, port):
    """only for the screen on the box itself. It listens on no network"""
    class Page(http.server.BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def log_message(self, *a):
            pass

        def out(self, body, kind='text/plain; charset=utf-8', status=200, extra=()):
            self.send_response(status)
            for h in (('Content-Type', kind), ('Content-Length', str(len(body))), ('Cache-Control', 'no-store'), *extra):
                self.send_header(*h)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            u = urllib.parse.urlsplit(self.path)
            if u.path == '/':
                with open(os.path.join(HERE, 'screen.html'), 'rb') as f:
                    self.out(f.read(), 'text/html; charset=utf-8')
            elif u.path == '/state':
                self.out(json.dumps(box.report()).encode(), 'application/json')
            elif u.path == '/clips':
                self.out(json.dumps(box.keeper.kept()[:60] if box.keeper else []).encode(), 'application/json')
            elif u.path.startswith('/clip/') and box.keeper:
                self.clip(urllib.parse.unquote(u.path[6:]))
            else:
                self.out(b'', status=404)

        def clip(self, name):
            kept = {k['name'] + '/' + f for k in box.keeper.kept() for f in k['files']}
            if name not in kept:                                  # only names from the list, never a path from outside
                return self.out(b'', status=404)
            p = os.path.join(box.keeper.dir('KEPT'), name)
            size, m = os.path.getsize(p), re.match(r'bytes=(\d+)-(\d*)$', self.headers.get('Range', ''))
            a = min(int(m[1]), size - 1) if m else 0
            b = min(int(m[2]) if m and m[2] else size - 1, a + 4000000, size - 1)
            with open(p, 'rb') as f:
                f.seek(a)
                self.out(f.read(b - a + 1), 'video/mp4', 206, (('Accept-Ranges', 'bytes'), ('Content-Range', 'bytes %d-%d/%d' % (a, b, size))))

        def do_POST(self):
            n = min(int(self.headers.get('Content-Length', 0) or 0), 4000)
            q = {k: v[0] for k, v in urllib.parse.parse_qs(self.rfile.read(n).decode()).items()}
            try:
                r = box.post(self.path, q)
            except (KeyError, ValueError, OSError) as e:
                r = str(e) or 'That is not possible.'
            if r:
                box.say(r)
            self.out(r.encode())

    class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads, allow_reuse_address = True, True
    return Server(('127.0.0.1', port), Page)


def main():
    conf = {'port': '/dev/dx6-radio', 'camera': '', 'card': 'none', 'table_camera': '/dev/dx6-table', 'programs': os.path.join(HERE, 'gcode'), 'http': 8000}
    conf.update(stick.load_json(sys.argv[1] if len(sys.argv) > 1 else '/etc/dx6.json', {}))
    os.environ.setdefault('LIBCAMERA_LOG_LEVELS', '*:ERROR')
    table = ['-f', 'v4l2', '-input_format', 'h264', '-video_size', '1280x720', '-framerate', '15', '-i', conf['table_camera']]
    conf['sources'] = {'screen': (PIPE, True), 'table': (table, False)}
    other = str(conf['camera'])
    if other:
        conf['sources']['screen'] = (['-rtsp_transport', 'tcp', '-i', other], False) if other.startswith('rtsp') else (['-i', '/dev/null'], False)

    class Tee(io.BufferedIOBase):                                 # the encoder starts before the first writer is there
        box = None

        def writable(self):
            return True

        def write(self, b):
            w = self.box and self.box.writers.get('screen')
            return w.write(b) if w else len(b)

        def flush(self):
            pass
    tee = Tee()
    box = Box(Link(conf['port']), Stream(other) if other else Picam(tee), stick.Usb(conf['card']), conf)
    tee.box = box
    signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))
    try:
        server(box, conf['http']).serve_forever()
    finally:
        [w.stop() for w in box.writers.values()]


if __name__ == '__main__':
    main()
