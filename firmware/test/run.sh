#!/bin/sh
# Builds the program for a PC and runs it against a simulated joint, vise, gripper, radio and Haas. Needs g++.
#   sh run.sh         the quick set, a few minutes
#   sh run.sh long    adds many more random moves
cd "$(dirname "$0")" || exit 1; mkdir -p build; ok=0
say() { printf '\n== %s\n' "$1"; }
bad() { echo "FAILED: $1"; ok=1; }

say "the folders hold the same shared files"
for f in box box_json cell_link config device dm_joint motion radio sign; do cmp "../drive/$f.h" "../relay_box/$f.h" || bad "$f.h"; done
for f in box box_json cell_link config radio sign; do cmp "../drive/$f.h" "../camera_box/$f.h" || bad "$f.h"; done; cp ../camera_box/eye.h ../camera_box/finger.h ../camera_box/desk.h build/

say "the Arduino files compile against stand-ins for the board's libraries"
for f in drive/drive relay_box/relay_box camera_box/camera_box; do g++ -std=c++17 -fsyntax-only -w -DCELL_TEST -DPRINTED_DRIVE=0 -Istubs -I"../$(dirname $f)" -x c++ "../$f.ino" && echo "$f.ino" || bad "$f.ino"; done

say "drive.ino asks whether the drive is a printed one, and takes all three answers"
if g++ -std=c++17 -fsyntax-only -w -DCELL_TEST -Istubs -I../drive -x c++ ../drive/drive.ino 2>/dev/null; then bad "drive.ino did not ask"; else echo asks; fi; g++ -std=c++17 -fsyntax-only -w -DCELL_TEST -DPRINTED_DRIVE=1 -Istubs -I../drive -x c++ ../drive/drive.ino && echo yes || bad "drive.ino for a printed drive"; g++ -std=c++17 -fsyntax-only -w -DCELL_TEST -DPRINTED_DRIVE=2 -Istubs -I../drive -x c++ ../drive/drive.ino && echo yes || bad "drive.ino for a PLA drive"
g++ -std=c++17 -fsyntax-only -w -DCELL_TEST -DPRINTED_DRIVE=0 -DBUILT_IN_VISE=1 -Istubs -I../drive -x c++ ../drive/drive.ino && echo yes || bad "drive.ino for the vise with the drive inside"; if g++ -std=c++17 -fsyntax-only -w -DCELL_TEST -DPRINTED_DRIVE=1 -DBUILT_IN_VISE=1 -Istubs -I../drive -x c++ ../drive/drive.ino 2>/dev/null; then bad "drive.ino took two kinds of vise at once"; fi
say "the default key and password are refused"
if echo '#include "../drive/config.h"' | g++ -std=c++17 -fsyntax-only -I. -x c++ - 2>/dev/null; then bad "config.h took the default key"; else echo yes; fi

for t in checks light stop_early times strangers camera desk fuzz fuzz_g; do g++ -std=c++17 -O2 -w -DCELL_TEST -I. -I../drive -Ibuild $t.cpp -o build/$t || bad "$t does not build"; done
say "everyday cycles, wiring faults, power cuts, lost radio"; build/checks > build/checks.txt || true; grep FAIL build/checks.txt && bad "checks"; tail -1 build/checks.txt
say "RESET at every moment of the start of a move"; build/stop_early || bad "stop_early"
say "how close the torque lands"; build/light
say "the same on a vise with a screw twice as coarse, 0.25 in a turn"; SCREW=.25 build/light
say "how long each order takes"; build/times
say "a vise drive out of a 3D printer : never harder than 10 ft-lb"; g++ -std=c++17 -O2 -w -DCELL_TEST -DPRINTED_DRIVE=1 -I. -I../drive -Ibuild printed.cpp -o build/printed && build/printed > build/printed.txt || bad "printed"; grep FAIL build/printed.txt; tail -1 build/printed.txt
g++ -std=c++17 -O2 -w -DCELL_TEST -DPRINTED_DRIVE=2 -I. -I../drive -Ibuild printed.cpp -o build/printed_pla && build/printed_pla > build/printed_pla.txt || bad "printed in PLA"; grep FAIL build/printed_pla.txt; tail -1 build/printed_pla.txt
say "the vise with the drive inside : closes only while the button is held in, never harder than 28 ft-lb, and the light in the button tells the truth"; g++ -std=c++17 -O2 -w -DCELL_TEST -DPRINTED_DRIVE=0 -DBUILT_IN_VISE=1 -I. -I../drive -Ibuild built_in.cpp -o build/built_in && build/built_in > build/built_in.txt || bad "built_in"; grep FAIL build/built_in.txt; tail -1 build/built_in.txt
say "strangers on the radio : recordings, made-up orders, a flood"; build/strangers > build/strangers.txt || bad "strangers"; tail -1 build/strangers.txt
n=40; [ "$1" = long ] && n=1500
say "the camera box at a simulated Haas"; build/camera 1 $n > build/camera.txt || bad "camera"; grep FAIL build/camera.txt; tail -1 build/camera.txt
say "the camera box as a whole : finger, light sensor, touchscreen"; build/desk > build/desk.txt || bad "desk"; grep FAIL build/desk.txt; tail -1 build/desk.txt
if python3 -c 'import cv2, PIL' 2>/dev/null && command -v ffmpeg > /dev/null; then say "the computer in the camera box, two minutes"; python3 ../camera_pi/test_pi.py > build/pi.txt 2>&1 || bad "camera_pi"; grep FAIL build/pi.txt; tail -1 build/pi.txt; else say "the computer in the camera box : skipped, it needs OpenCV, Pillow and ffmpeg"; fi
say "random trouble, vise"; build/fuzz 0 $n > build/fuzz.txt || bad "fuzz"; grep "rule breaks" build/fuzz.txt
say "random trouble, gripper"; build/fuzz_g 0 $n > build/fuzz_g.txt || bad "fuzz_g"; grep "rule breaks" build/fuzz_g.txt
[ $ok = 0 ] && printf '\nAll of it passed.\n'; exit $ok
