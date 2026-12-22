#!/bin/sh
# Sets up the Raspberry Pi 4 in the camera box. Once, on the bench, with a network cable plugged in :
#   1. Raspberry Pi Imager : Raspberry Pi OS Lite (64-bit), user dx6, no Wi-Fi.   2. Copy this repository to the Pi.   3. sudo sh firmware/camera_pi/install.sh   4. Take the network cable out for good.
# After that it has no Wi-Fi, no Bluetooth and no service that listens on a network. Everything that belongs in the workshop is on the SD card in the slot, so pulling the plug can't damage the system.
set -eu
[ "$(id -u)" = 0 ] || { echo "Please start it with sudo."; exit 1; }
here=$(cd "$(dirname "$0")" && pwd); to=/opt/dx6
apt-get update
apt-get install -y --no-install-recommends python3-picamera2 python3-opencv python3-pil python3-numpy ffmpeg exfatprogs dosfstools usbguard cage chromium fonts-inter fonts-dejavu-core util-linux-extra curl

# ---- the program
mkdir -p $to/gcode
install -m 644 "$here"/box.py "$here"/picture.py "$here"/settings.py "$here"/stick.py "$here"/video.py "$here"/screen.html $to/
cp -r "$here"/../../gcode/camera_box/with_macros "$here"/../../gcode/camera_box/no_macros $to/gcode/

# ---- which USB port is which. Plug the radio board and the SD card reader in first
radio=$(for f in /dev/serial/by-path/*; do [ -e "$f" ] && basename "$f" && break; done || true)
slot=$(for f in /dev/disk/by-path/*-usb-*; do case "$f" in *-part*|*usbv*) ;; *) [ -e "$f" ] && basename "$f" && break ;; esac; done || true)
[ -n "$radio" ] || { echo "The radio board is not plugged in."; exit 1; }
[ -n "$slot" ] || { echo "The SD card reader is not plugged in, or there is no card in it."; exit 1; }
printf '{"port": "/dev/serial/by-path/%s", "card": "%s", "table_camera": "/dev/dx6-table"}\n' "$radio" "$slot" > /etc/dx6.json
echo 'SUBSYSTEM=="video4linux", ENV{ID_V4L_CAPABILITIES}=="*:capture:*", ENV{ID_V4L_PRODUCT}!="bcm2835*", ENV{ID_BUS}=="usb", ATTR{index}=="2", SYMLINK+="dx6-table"' > /etc/udev/rules.d/90-dx6.rules      # an Arducam H.264 camera sends H.264 on its second stream

# ---- the USB port outside takes things that hold files, and nothing else. A stick that says it is also a keyboard or a network adapter is turned down as a whole
cat > /etc/usbguard/rules.conf <<'R'
allow with-interface equals { 09:00:00 }
allow with-interface equals { 08:06:50 }
allow with-interface equals { 08:06:50 08:06:62 }
R
usbguard generate-policy >> /etc/usbguard/rules.conf             # what is plugged in right now stays allowed : the radio board, the card reader, and the second camera if there is one
chmod 600 /etc/usbguard/rules.conf
systemctl enable usbguard

# ---- the two services : the program, and a browser that shows its page on the touchscreen
cat > /etc/systemd/system/dx6.service <<'U'
[Unit]
Description=DX6 camera box
[Service]
ExecStart=/usr/bin/python3 /opt/dx6/box.py /etc/dx6.json
Restart=always
RestartSec=2
[Install]
WantedBy=multi-user.target
U
cat > /etc/systemd/system/dx6-screen.service <<'U'
[Unit]
Description=DX6 touchscreen
After=dx6.service systemd-user-sessions.service
Conflicts=getty@tty1.service
[Service]
User=dx6
PAMName=login
TTYPath=/dev/tty1
StandardInput=tty
Environment=XDG_RUNTIME_DIR=/run/user/1000
ExecStartPre=/bin/sh -c 'until curl -sf -o /dev/null http://127.0.0.1:8000/; do sleep 1; done'
ExecStart=/usr/bin/cage -s -- /usr/bin/chromium --kiosk --noerrdialogs --disable-infobars --disable-pinch --overscroll-history-navigation=0 --incognito --user-data-dir=/tmp/screen http://127.0.0.1:8000/
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
U
usermod -aG video,render,input dx6
systemctl daemon-reload
systemctl enable dx6 dx6-screen
systemctl disable --now getty@tty1 2>/dev/null || true

# ---- no network
systemctl disable ssh avahi-daemon bluetooth hciuart wpa_supplicant NetworkManager systemd-timesyncd 2>/dev/null || true
conf=/boot/firmware/config.txt
grep -q '# DX6' $conf || cat >> $conf <<'C'

# DX6 camera box
dtoverlay=disable-wifi
dtoverlay=disable-bt
dtoverlay=i2c-rtc,ds3231
dtparam=i2c_arm=on
camera_auto_detect=1
# the box has no fan
arm_freq=1200
C
echo 'vm.dirty_expire_centisecs=300
vm.dirty_writeback_centisecs=100' > /etc/sysctl.d/90-dx6.conf      # video reaches the card within three seconds, so a power cut costs little

# ---- the system card can only be read from now on. To change something : sudo raspi-config nonint disable_overlayfs, then restart
raspi-config nonint enable_overlayfs
echo "Done. Take the network cable out and restart it."
