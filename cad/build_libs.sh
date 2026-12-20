#!/bin/sh
# compiles the three small libraries the Python files call. Needs gcc and g++.
cd "$(dirname "$0")" || exit 1
g++ -O2 -std=c++17 -shared -fPIC -o libcdt.so cdt.cpp && g++ -O2 -std=c++17 -shared -fPIC -o libbool.so bool.cpp && gcc -O3 -ffast-math -shared -fPIC -o libclear.so clear.c -lm && gcc -O3 -ffast-math -shared -fPIC -o parts/libvox.so parts/vox.c -lm && echo built
