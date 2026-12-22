"""USB stick and SD card. The card in the slot has a fixed place on the USB bus, everything else that holds files is a stick.
A stick is only mounted while something is copied, so it can be pulled out as soon as the screen says so. No program is ever read from it."""
import contextlib
import json
import os
import shutil
import subprocess
import time

import picture
import settings
import video

FOLDER = 'DX6'


class Usb:
    """the real thing, through lsblk and mount"""

    def __init__(self, card_place, at='/run/dx6'):
        self.card_place, self.at = card_place, at      # card_place : what udev calls the SD slot, for example platform-fd500000.pcie-pci-0000:01:00.0-usb-0:1.3:1.0-scsi-0:0:0:0

    def _find(self):
        """{'card': '/dev/sda1', 'stick': '/dev/sdb1'}"""
        out, base = {}, '/dev/disk/by-path'
        for f in sorted(os.listdir(base)) if os.path.isdir(base) else []:
            if '-usb' not in f or 'usbv' in f:
                continue
            dev = os.path.realpath(os.path.join(base, f))
            what = 'card' if f.startswith(self.card_place) else 'stick'
            if '-part' in f and what not in out:
                out[what] = dev
        return out

    def present(self):
        return 'stick' in self._find()

    def card(self):
        """mounts the SD card for good. Gives back its folder, or None"""
        to, dev = self.at + '/card', self._find().get('card')
        if os.path.ismount(to):
            if dev:
                return to
            subprocess.run(['umount', '-l', to], check=False)
        if not dev:
            return None
        os.makedirs(to, exist_ok=True)
        subprocess.run(['fsck', '-y', dev], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return to if subprocess.run(['mount', '-o', 'noatime,nosuid,nodev,noexec', dev, to], check=False).returncode == 0 else None

    @contextlib.contextmanager
    def stick(self):
        to, dev = self.at + '/stick', self._find().get('stick')
        if not dev:
            raise OSError('There is no USB stick')
        os.makedirs(to, exist_ok=True)
        if subprocess.run(['mount', '-o', 'nosuid,nodev,noexec', dev, to], check=False).returncode:
            raise OSError('The stick could not be opened. Format it as exFAT or FAT32')
        try:
            yield to
        finally:
            subprocess.run(['sync'], check=False)
            subprocess.run(['umount', to], check=False)


class Folder:
    """the same with plain folders, for the tests"""

    def __init__(self, card, stick):
        self._card, self._stick, self.there = card, stick, True

    def present(self):
        return self.there

    def card(self):
        return self._card

    @contextlib.contextmanager
    def stick(self):
        if not self.there:
            raise OSError('There is no USB stick')
        yield self._stick


def _room(folder, need):
    if shutil.disk_usage(folder).free < need * 1.05 + 1e6:
        raise OSError('Not enough room on the stick. It takes %.1f GB' % (need / 1e9))


def copy_kept(usb, keeper, say):
    """the clips around faults that are not on the stick yet"""
    with usb.stick() as s:
        todo = []
        for k in keeper.kept():
            for f in k['files']:
                a, b = os.path.join(keeper.dir('KEPT'), k['name'], f), os.path.join(s, FOLDER, 'VIDEO', 'KEPT', k['name'], f)
                if not os.path.exists(b):
                    todo.append((a, b))
        return _copy(s, todo, say)


def copy_last(usb, keeper, seconds, say):
    """the last minutes or hours of every camera"""
    with usb.stick() as s:
        to = os.path.join(s, FOLDER, 'VIDEO')
        return _copy(s, [(p, os.path.join(to, os.path.basename(os.path.dirname(p)), os.path.basename(p))) for p in keeper.since(seconds)], say)


def _copy(s, todo, say):
    if not todo:
        return 'Nothing new to copy.'
    _room(s, sum(os.path.getsize(a) for a, _ in todo))
    n = 0
    for i, (a, b) in enumerate(todo):
        say(i, len(todo))
        os.makedirs(os.path.dirname(b), exist_ok=True)
        t = b + '.part.mp4'
        try:
            video.whole(a, t)
            os.replace(t, b)
            n += 1
        except (subprocess.CalledProcessError, FileNotFoundError):       # a file that was cut off, or that the loop has just thrown out
            with contextlib.suppress(OSError):
                os.remove(t)
    return '%d %s copied. You can pull the stick out.' % (n, 'clip' if n == 1 else 'clips')


def save_settings(usb, units):
    with usb.stick() as s:
        os.makedirs(os.path.join(s, FOLDER), exist_ok=True)
        p = os.path.join(s, FOLDER, 'SETTINGS.txt')
        if os.path.exists(p):
            os.replace(p, os.path.join(s, FOLDER, 'SETTINGS_before.txt'))
        with open(p, 'w', newline='') as f:
            f.write(settings.write(units, time.strftime('%b %d, %Y, %H:%M')))
    return 'Settings saved as DX6/SETTINGS.txt. You can pull the stick out.'


def load_settings(usb, units):
    """only says what would change"""
    with usb.stick() as s:
        p = os.path.join(s, FOLDER, 'SETTINGS.txt')
        if not os.path.exists(p):
            raise OSError('There is no DX6/SETTINGS.txt on the stick')
        with open(p, encoding='utf-8', errors='replace') as f:
            text = f.read(20000)
    return settings.read(text, units)


def write_haas(usb, codes, programs):
    """the pictures, signed with this cell's key, and the programs that go with them"""
    if len(codes) != len(picture.FILES):
        raise OSError('The radio board has not sent its codes yet')
    with usb.stick() as s:
        for kind in ('with_macros', 'no_macros'):
            to = os.path.join(s, FOLDER + '_HAAS', kind)
            picture.write_all(to, codes)
            for f in sorted(os.listdir(os.path.join(programs, kind))):
                if f.endswith('.nc'):
                    shutil.copyfile(os.path.join(programs, kind, f), os.path.join(to, f))
    return 'Pictures and programs are in DX6_HAAS. You can pull the stick out.'


def load_json(p, other):
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError):
        return other
