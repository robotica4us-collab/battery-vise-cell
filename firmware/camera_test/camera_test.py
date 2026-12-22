#!/usr/bin/env python3
"""Tries out any cheap camera on the Haas : can it read the QR codes on the screen, and how does the green light flash?
It only watches. It sends nothing to the Haas, the vises or the gripper.

    python camera_test.py rtsp://USER:PASSWORD@192.168.1.50:554/av_stream/ch0     a pet camera (Sonoff CAM-PT2)
    python camera_test.py 0                                                       a webcam
    python camera_test.py clip.mp4                                                a video file, from a phone for example

Click on the light on top of the Haas in the picture, so it gets timed too. Q ends it. Every run saves a text file and a picture, with the time in their names.
Two cameras : open a second command window and start it there as well.
Needs Python 3 and once :  python -m pip install opencv-python"""
import argparse
import os
import re
import sys
import time

try:
    import cv2
    import numpy as np
except ImportError:
    sys.exit('OpenCV is missing. Type this once, then start it again:\n    python -m pip install opencv-python')


class Reader:
    """looks through the whole picture until it finds a code, then only at that place. The same as in the camera box (camera_pi/picture.py)"""

    def __init__(self):
        self.det, self.at, self.missed, self.box = cv2.QRCodeDetector(), None, 0, None

    def _try(self, g, scale):
        s = cv2.resize(g, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale < 1 else g
        try:
            text, box, _ = self.det.detectAndDecode(s)
        except cv2.error:
            return None, None
        return (text, box.reshape(-1, 2) / scale) if text and box is not None else (None, None)

    def read(self, g):
        h, w = g.shape
        if self.at:
            x0, y0, x1, y1 = self.at
            text, box = self._try(g[y0:y1, x0:x1], min(1, 360 / max(x1 - x0, y1 - y0)))
            if text:
                self.missed, self.box = 0, box + (x0, y0)
                return text
            self.missed += 1
            if self.missed < 3:
                return None
        text, box = self._try(g, min(1, 800 / w))
        if not text and self.missed % 2:
            text, box = self._try(g, 1)
        self.missed += 1
        if not text:
            return None
        lo, hi = box.min(0), box.max(0)
        m = (hi - lo) * .3 + 8
        self.at = (max(0, int(lo[0] - m[0])), max(0, int(lo[1] - m[1])), min(w, int(hi[0] + m[0])), min(h, int(hi[1] + m[1])))
        self.missed, self.box = 0, box
        return text


class Light:
    """one spot in the picture : when does it go on, and when does it go off?"""

    def __init__(self, x, y, r):
        self.x, self.y, self.r, self.v, self.on, self.at, self.turns, self.said = x, y, r, [], None, 0, [], ''

    def see(self, picture, t):
        """gives back a text when it starts to flash, to stay on or to stay off"""
        p = picture[max(0, self.y - self.r):self.y + self.r + 1, max(0, self.x - self.r):self.x + self.r + 1].reshape(-1, 3).mean(0)
        self.v = [q for q in self.v if t - q[0] < 8] + [(t, float(p.max()))]
        lo, hi = min(q[1] for q in self.v), max(q[1] for q in self.v)
        if hi - lo < 25:                                          # nothing has changed for eight seconds, or it was always like that
            return ''
        mid, now = (lo + hi) / 2, float(p.max())
        on = now > mid + (hi - lo) * .12 if not self.on else now > mid - (hi - lo) * .12
        if on != self.on:
            if self.on is not None and self.at:
                self.turns.append((self.on, (t - self.at) * 1000))
            self.on, self.at = on, t
        n = 'flashing' if len(self.turns) > 2 and t - self.at < 1.5 else 'steady' if self.on and t - self.at > 1.5 else 'off' if self.on is False and t - self.at > 1.5 else self.said
        if n == self.said:
            return ''
        self.said = n
        return 'The light is ' + {'flashing': 'flashing', 'steady': 'on and stays on', 'off': 'off'}[n]

    def rhythm(self):
        out = []
        for want in (True, False):
            x = [ms for on, ms in self.turns if on is want and 120 < ms < 1500]
            if len(x) < 3:
                return 'The light: not enough flashes seen to time it. ' + ('It has to flash for five seconds or more.' if self.turns else 'The ring in the picture has to sit on the light. Click again to move it.')
            m = np.median(x)
            x = [v for v in x if abs(v - m) < .35 * m]                # one that was cut short doesn't count. The mean of many is finer than the time between two pictures
            out.append((np.mean(x), min(x), max(x), len(x)))
        a, b = out
        return 'The light flashes: %.0f ms on (%.0f to %.0f), %.0f ms off (%.0f to %.0f), %d flashes timed.' % (*a[:3], *b[:3], a[3])


def clock(t):
    return '%d:%04.1f' % (t // 60, t % 60)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('source')
    a.add_argument('--light', help='place of the light in the picture, X,Y, instead of a click')
    a.add_argument('--no-window', action='store_true')
    a = a.parse_args()
    live = a.source.isdigit() or '://' in a.source
    if '://' in a.source:
        os.environ.setdefault('OPENCV_FFMPEG_CAPTURE_OPTIONS', 'rtsp_transport;tcp|fflags;nobuffer')
    cap = cv2.VideoCapture(int(a.source) if a.source.isdigit() else a.source)
    if a.source.isdigit():
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    ok, p = cap.read()
    if not ok:
        sys.exit('No picture from ' + re.sub(r'//.*@', '//', a.source) + '\nIs the address right, with user and password? Is RTSP turned on in the camera\'s app? Is the PC on the same network?')
    h, w = p.shape[:2]
    lines, codes, reader, light, saved, n, t, t0 = [], {}, Reader(), None, False, 0, 0, time.monotonic()
    first, file = cap.get(cv2.CAP_PROP_POS_MSEC), time.strftime('camera_test_%Y-%m-%d_%H-%M-%S')

    def say(s):
        lines.append(clock(t) + '  ' + s)
        print(lines[-1], flush=True)

    def spot(x, y):
        nonlocal light
        light = Light(int(x), int(y), max(2, w // 400))
        say('Timing the light at %d, %d' % (x, y))
    name = 'Camera test. Click on the light on top of the Haas. Q ends it'
    if not a.no_window:
        cv2.namedWindow(name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(name, 1280, 1280 * h // w)
        cv2.setMouseCallback(name, lambda e, x, y, f, d: spot(x, y) if e == cv2.EVENT_LBUTTONDOWN else None)
    print('%d x %d pixels. ' % (w, h) + ('Q in the picture ends it.' if not a.no_window else ''))
    if a.light:
        spot(*(float(x) for x in a.light.split(',')))
    showing = None
    while ok:
        ms = cap.get(cv2.CAP_PROP_POS_MSEC) - first               # the camera's own time is steadier than the time the picture arrives
        wall = time.monotonic() - t0
        t = ms / 1000 if ms > 0 and (not live or abs(ms / 1000 - wall) < 5) else wall
        n += 1
        text = reader.read(cv2.cvtColor(p, cv2.COLOR_BGR2GRAY))
        if text:
            side = float(np.linalg.norm(reader.box - np.roll(reader.box, 1, 0), axis=1).mean())
            c = codes.setdefault(text, {'n': 0, 'miss': 0, 'px': side / 21, 'last': n})
            if showing == text:
                c['miss'] += n - c['last'] - 1
            else:
                say('Reads  %s   (%.1f pixels for each small square, 3 is the least)' % (text, side / 21))
            c['n'], c['last'], showing = c['n'] + 1, n, text
        elif showing and n - codes[showing]['last'] > 25:
            say('No code in the picture')
            showing = None
        s = light.see(p, t) if light else ''
        if s:
            say(s)
        q = p
        if text:
            q = p.copy()
            cv2.polylines(q, [reader.box.astype(np.int32)], True, (60, 200, 60), max(2, w // 500))
            cv2.putText(q, text, (int(reader.box[:, 0].min()), int(reader.box[:, 1].min()) - 12), cv2.FONT_HERSHEY_SIMPLEX, w / 1500, (60, 200, 60), max(1, w // 800))
        if light:
            q = q.copy() if q is p else q
            cv2.circle(q, (light.x, light.y), light.r * 4, (0, 190, 255) if light.on else (120, 120, 120), max(2, w // 700))
        if text and not saved:
            cv2.imwrite(file + '.jpg', q)
            saved = True
        if not a.no_window:
            cv2.imshow(name, q)
            k = cv2.waitKey(1) & 255
            if k in (ord('q'), ord('Q'), 27) or cv2.getWindowProperty(name, cv2.WND_PROP_VISIBLE) < 1:
                break
        ok, p = cap.read()
    if not saved:
        cv2.imwrite(file + '.jpg', p if p is not None else np.zeros((h, w, 3), np.uint8))
    out = ['', '%d x %d pixels, %.1f pictures a second, %s long' % (w, h, n / max(t, .1), clock(t))]
    out += ['%s: read in %.0f%% of the pictures while it was up, %.1f pixels a square' % (k, 100 * c['n'] / (c['n'] + c['miss']), c['px']) for k, c in codes.items()] or ['No QR code read. Move the camera closer, or make the picture darker']
    if light:
        out.append(light.rhythm())
    with open(file + '.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(['Source: ' + re.sub(r'//.*@', '//', a.source)] + lines + out) + '\n')
    print('\n'.join(out) + '\n\nSaved: %s.txt and .jpg' % file)


if __name__ == '__main__':
    main()
