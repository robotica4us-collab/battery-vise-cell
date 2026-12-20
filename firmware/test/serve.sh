#!/bin/sh
# The real phone page with a simulated vise cell behind it. Open http://127.0.0.1:8123 in a browser. Ctrl-C stops it.
cd "$(dirname "$0")" && mkdir -p build && g++ -std=c++17 -O2 -w -DCELL_TEST -I. -I../drive serve.cpp -o build/serve && exec build/serve
