#!/bin/sh
# Builds the program for a PC and runs it against a simulated joint, vise, gripper, radio and Haas. Needs g++.
#   sh run.sh         the quick set, a few minutes
#   sh run.sh long    adds many more random moves
cd "$(dirname "$0")" || exit 1; mkdir -p build; ok=0
say() { printf '\n== %s\n' "$1"; }
bad() { echo "FAILED: $1"; ok=1; }

say "both folders hold the same shared files"
for f in box box_json cell_link config device dm_joint motion radio; do cmp "../drive/$f.h" "../relay_box/$f.h" || bad "$f.h"; done

say "the Arduino files compile against stand-ins for the board's libraries"
for f in drive/drive relay_box/relay_box; do g++ -std=c++17 -fsyntax-only -w -DCELL_TEST -Istubs -I"../$(dirname $f)" -x c++ "../$f.ino" && echo "$f.ino" || bad "$f.ino"; done

say "the default key and password are refused"
if echo '#include "../drive/config.h"' | g++ -std=c++17 -fsyntax-only -I. -x c++ - 2>/dev/null; then bad "config.h took the default key"; else echo yes; fi

for t in checks light stop_early times fuzz fuzz_g; do g++ -std=c++17 -O2 -w -DCELL_TEST -I. -I../drive $t.cpp -o build/$t || bad "$t does not build"; done
say "everyday cycles, wiring faults, power cuts, lost radio"; build/checks > build/checks.txt || true; grep FAIL build/checks.txt && bad "checks"; tail -1 build/checks.txt
say "RESET at every moment of the start of a move"; build/stop_early || bad "stop_early"
say "how close the torque lands"; build/light
say "the same on a vise with a screw twice as coarse, 0.25 in a turn"; SCREW=.25 build/light
say "how long each order takes"; build/times
n=40; [ "$1" = long ] && n=1500
say "random trouble, vise"; build/fuzz 0 $n > build/fuzz.txt || bad "fuzz"; grep "rule breaks" build/fuzz.txt
say "random trouble, gripper"; build/fuzz_g 0 $n > build/fuzz_g.txt || bad "fuzz_g"; grep "rule breaks" build/fuzz_g.txt
[ $ok = 0 ] && printf '\nAll of it passed.\n'; exit $ok
