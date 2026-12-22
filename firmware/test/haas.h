// A simulated Haas, as far as the camera box can tell : its screen, the light on top, CYCLE START, RESET, E-STOP, the door, and pictures that come up late.
#pragma once
#include <vector>
#include "world.h"
#include "eye.h"

static double U(double a, double b) { return a+(b-a)*rnd(); }
struct Haas {                                                     // runs one order after the other, the way the programs in gcode/camera do : picture, M00, READY, G04 P0.3, some motion
  enum State { IDLE, RUN, STOPPED, FAULT } state = IDLE; int shown = NOTHING; std::vector<int> list; size_t at = 0; int part = 0; uint64_t until = 0, showAt = 0; int showWhat = NOTHING; uint32_t flashFrom = 0; bool door = false, single = false, holds = false, clears = false; bool was = false; int skipped = 0; double drawMin = .05, drawMax = .5, moveMin = .1, moveMax = 3; uint32_t period = 1000; bool finished = false; uint64_t endAt = 0; uint64_t stopAt = 0, startAt = 0; double total = 0; int orders = 0;
  uint32_t ms() const { return (uint32_t)(T_us/1000); }
  void draw(int w) { showWhat = w; showAt = T_us+(uint64_t)(U(drawMin, drawMax)*1e6); }
  void start(const std::vector<int> &l) { list = l; at = 0; part = 0; state = RUN; until = T_us+1500000; draw(READY); finished = false; }        // READY, then G04 P1.5
  void reset() { endAt = T_us; if (state == RUN || state == STOPPED) { state = IDLE; list.clear(); finished = true; if (clears) draw(NOTHING); else { showAt = 0; } } }
  void estop() { endAt = T_us; state = FAULT; flashFrom = ms(); list.clear(); finished = true; }
  void halt() { state = STOPPED; flashFrom = ms(); stopAt = T_us; if (holds && was) { skipped++; go(); } }           // 'holds' : a control that takes a button which is still held down for a new press
  void go() { if (door) return; state = RUN; }
  Beacon::Color light() const { if (state == RUN) return Beacon::GREEN; if (state == IDLE) return Beacon::DARK; bool on = (ms()-flashFrom) % period >= period/2; return !on ? Beacon::DARK : state == FAULT ? Beacon::RED : Beacon::GREEN; }
  void button(bool down) { if (down && !was && state == STOPPED) go(); was = down; }
  void step() {
    if (showAt && T_us >= showAt) { shown = showWhat; showAt = 0; }
    if (state != RUN || T_us < until) return;
    if (at >= list.size()) { state = IDLE; finished = true; return; }
    if (part == 0) { draw(list[at]); startAt = T_us; part = 1; if (single) { halt(); return; } }                              // M130
    if (part == 1) { part = 2; halt(); return; }                                                                               // M00
    if (part == 2) { draw(READY); part = 3; total += (T_us-startAt)/1e6; orders++; if (single) { halt(); return; } }           // READY
    if (part == 3) { part = 4; until = T_us+300000; if (single) halt(); return; }                                              // G04 P0.3
    if (part == 4) { part = 5; until = T_us+(uint64_t)(U(moveMin, moveMax)*1e6); return; }                                      // then the machine moves
    part = 0; at++;
  }
};
