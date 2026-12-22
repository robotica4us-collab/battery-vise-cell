"""The recorder. Every camera writes one file a minute to the SD card. When the card is nearly full the oldest go first.
Around every fault the minute before and the minute after move to KEPT, where the loop doesn't touch them."""
import os
import re
import shutil
import subprocess
import threading
import time

MINUTE = 60
BEFORE, AFTER = 60, 60                       # seconds kept around a fault
STAMP = '%Y-%m-%d_%H-%M-%S'
NAME = re.compile(r'^(\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d)\.mp4$')
SAFE = re.compile(r'[^A-Za-z0-9]+')


def cut(source, folder):
    """the ffmpeg that writes the files. It doesn't encode anything. Pieces of a file stay readable when the power goes away"""
    return ['ffmpeg', '-hide_banner', '-loglevel', 'error', *source, '-an', '-c:v', 'copy', '-f', 'segment', '-segment_time', str(MINUTE), '-segment_atclocktime', '1',
            '-reset_timestamps', '1', '-strftime', '1', '-segment_format_options', 'movflags=+frag_keyframe+empty_moov+default_base_moof:flush_packets=1', os.path.join(folder, STAMP + '.mp4')]


class Keeper:
    """looks after the files on the card"""

    def __init__(self, root, cameras=('screen', 'table'), spare=.05, kept_part=.25, usage=shutil.disk_usage):
        self.root, self.cameras, self.spare, self.kept_part, self.usage = root, cameras, spare, kept_part, usage
        self.wait, self.lock = [], threading.Lock()
        for c in cameras:
            os.makedirs(self.dir(c), exist_ok=True)
        os.makedirs(self.dir('KEPT'), exist_ok=True)

    def dir(self, name):
        return os.path.join(self.root, 'VIDEO', name)

    def files(self, camera):
        """[(start, path)], oldest first"""
        out = []
        for f in os.listdir(self.dir(camera)):
            m = NAME.match(f)
            if m:
                out.append((time.mktime(time.strptime(m[1], STAMP)), os.path.join(self.dir(camera), f)))
        return sorted(out)

    def trouble(self, what, now=None):
        """something went wrong. Keep what the cameras saw"""
        now = now or time.time()
        with self.lock:
            if self.wait and now - self.wait[-1][0] < BEFORE:     # the same trouble, most likely
                return
            self.wait.append((now, SAFE.sub('-', what).strip('-')[:40] or 'kept'))

    def tick(self, now=None):
        now = now or time.time()
        with self.lock:
            due = [w for w in self.wait if now > w[0] + AFTER + MINUTE + 5]      # that minute has to be finished
            self.wait = [w for w in self.wait if w not in due]
        for t, what in due:
            to = os.path.join(self.dir('KEPT'), time.strftime('%Y-%m-%d_%H-%M', time.localtime(t)) + '_' + what)
            for c in self.cameras:
                F = self.files(c)
                for i, (a, p) in enumerate(F):
                    end = F[i + 1][0] if i + 1 < len(F) else a + MINUTE
                    if a < t + AFTER and end > t - BEFORE:
                        os.makedirs(to, exist_ok=True)
                        os.replace(p, os.path.join(to, c + '_' + os.path.basename(p)))
        self.tidy()

    def tidy(self):
        """throw out the oldest until there is room again. Never the file that is being written"""
        u = self.usage(self.root)
        kept = self.kept()
        size = sum(k['bytes'] for k in kept)
        while kept and size > u.total * self.kept_part:           # too much kept : the oldest of those go too
            k = kept.pop()
            shutil.rmtree(os.path.join(self.dir('KEPT'), k['name']), ignore_errors=True)
            size -= k['bytes']
        F = sorted(f for c in self.cameras for f in self.files(c)[:-1])
        while F and self.usage(self.root).free < u.total * self.spare:
            os.remove(F.pop(0)[1])

    def kept(self):
        """newest first"""
        out = []
        for d in sorted(os.listdir(self.dir('KEPT')), reverse=True):
            p = os.path.join(self.dir('KEPT'), d)
            if os.path.isdir(p):
                f = sorted(x for x in os.listdir(p) if x.endswith('.mp4'))
                out.append({'name': d, 'files': f, 'bytes': sum(os.path.getsize(os.path.join(p, x)) for x in f)})
        return out

    def since(self, seconds, now=None):
        """finished files that hold the last so many seconds"""
        now, out = now or time.time(), []
        for c in self.cameras:
            F = self.files(c)
            out += [p for a, p in (F[:-1] if F and now - F[-1][0] < MINUTE + 5 else F) if a + MINUTE > now - seconds]      # not the one that is being written
        return out

    def hours(self):
        """how far back the recordings go"""
        F = [a for c in self.cameras for a, _ in self.files(c)[:1]]
        return (time.time() - min(F)) / 3600 if F else 0


class Writer:
    """keeps one ffmpeg running, and starts it again if it stops"""

    def __init__(self, keeper, camera, source, pipe=False):
        self.keeper, self.camera, self.source, self.pipe, self.p, self.at = keeper, camera, source, pipe, None, 0

    def tick(self):
        if self.p and self.p.poll() is None:
            return True
        if time.time() - self.at < 5:
            return False
        self.at = time.time()
        self.p = subprocess.Popen(cut(self.source, self.keeper.dir(self.camera)), stdin=subprocess.PIPE if self.pipe else subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True

    # what the camera's encoder writes into
    def write(self, data):
        try:
            if self.p and self.p.poll() is None:
                self.p.stdin.write(data)
        except (BrokenPipeError, OSError):
            pass
        return len(data)

    def flush(self):
        pass

    def stop(self):
        if self.p and self.p.poll() is None:
            if self.pipe:
                self.p.stdin.close()
            else:
                self.p.terminate()
            try:
                self.p.wait(5)
            except subprocess.TimeoutExpired:
                self.p.kill()


def whole(src, dst):
    """a copy that every player opens, for the USB stick. Nothing is encoded again"""
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', src, '-c', 'copy', '-movflags', '+faststart', dst], check=True)
