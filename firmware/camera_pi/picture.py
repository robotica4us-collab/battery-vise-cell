"""The QR codes: finding them in the camera's picture, and drawing the pictures that the Haas shows."""
import os
import cv2
import numpy as np

NAMES = ['TEST', 'VISE 1 CLAMP', 'VISE 1 OPEN', 'VISE 2 CLAMP', 'VISE 2 OPEN', 'GRIP', 'LET GO', 'CLOSE THE GRIPPER', 'READY']
FILES = ['C%d.png' % n for n in range(8)] + ['READY.png']


class Reader:
    """Looks through the whole picture until it finds a code, then only at that place. That way one look takes a few milliseconds."""

    def __init__(self):
        self.det = cv2.QRCodeDetector()
        self.at = None
        self.missed = 0

    def _try(self, g, scale):
        s = cv2.resize(g, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale < 1 else g
        try:
            text, box, _ = self.det.detectAndDecode(s)
        except cv2.error:                                        # it gives up on some pictures. The next one is 80 ms away
            return None, None
        return (text, box.reshape(-1, 2) / scale) if text and box is not None else (None, None)

    def read(self, g):
        """g: gray picture. Gives back the text of the code, or None"""
        h, w = g.shape
        if self.at:
            x0, y0, x1, y1 = self.at
            text, box = self._try(g[y0:y1, x0:x1], min(1, 360 / max(x1 - x0, y1 - y0)))
            if text:
                self.missed = 0
                return text
            self.missed += 1
            if self.missed < 3:
                return None
        text, box = self._try(g, min(1, 800 / w))
        if not text and self.missed % 2:                         # every other time in full, for a small or blurred code
            text, box = self._try(g, 1)
        self.missed += 1
        if not text:
            return None
        lo, hi = box.min(0), box.max(0)
        m = (hi - lo) * .3 + 8
        self.at = (max(0, int(lo[0] - m[0])), max(0, int(lo[1] - m[1])), min(w, int(hi[0] + m[0])), min(h, int(hi[1] + m[1])))
        self.missed = 0
        return text


def code(text):
    """the code as a field of 0 and 255, one pixel a square, without a border. Ten letters and digits fit the smallest size at the highest error correction"""
    p = cv2.QRCodeEncoder_Params()
    p.version, p.correction_level, p.mode = 1, cv2.QRCodeEncoder_CORRECT_LEVEL_H, cv2.QRCodeEncoder_MODE_ALPHANUMERIC
    q = cv2.QRCodeEncoder.create(p).encode(text)
    dark = np.argwhere(q == 0)
    a, b = dark.min(0), dark.max(0) + 1
    q = q[a[0]:b[0], a[1]:b[1]]
    assert q.shape == (21, 21), q.shape
    return q


def draw(text, name, size=(768, 512)):
    """one picture for the Haas: the code on the left, and in words on the right, so a person can read it too"""
    from PIL import Image, ImageDraw, ImageFont
    w, h = size
    s = h // 29                                                  # 21 squares and the white border of 4 that the standard asks for
    q = cv2.resize(code(text), None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST)
    im = Image.new('RGB', size, 'white')
    im.paste(Image.fromarray(q).convert('RGB'), (4 * s, (h - 21 * s) // 2))
    d, x = ImageDraw.Draw(im), 29 * s
    words = name.split(' ')
    rows = [' '.join(words[:2]), ' '.join(words[2:])] if len(words) > 2 else words
    rows = [r for r in rows if r]
    for px in range(96, 20, -4):
        f = _font(px)
        if max(d.textlength(r, font=f) for r in rows) < w - x - 20:
            break
    y = h // 2 - len(rows) * px * 6 // 10
    for r in rows:
        d.text((x, y), r, font=f, fill='black')
        y += px * 12 // 10
    return im


def _font(px):
    from PIL import ImageFont
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',):
        if os.path.exists(p):
            return ImageFont.truetype(p, px)
    return ImageFont.load_default(px)


def write_all(folder, codes):
    """codes: number -> text, from the radio board. Reads every picture back before it counts"""
    os.makedirs(folder, exist_ok=True)
    det = cv2.QRCodeDetector()
    for n, text in sorted(codes.items()):
        p = os.path.join(folder, FILES[n])
        draw(text, NAMES[n]).save(p)
        if det.detectAndDecode(cv2.imread(p, cv2.IMREAD_GRAYSCALE))[0] != text:
            raise ValueError(FILES[n] + ' does not read back')
