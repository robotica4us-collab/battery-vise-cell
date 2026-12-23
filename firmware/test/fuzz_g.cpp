// The gripper under random trouble : lost radio, RESET, power cuts, missing parts, something too wide between the jaws. The rules below must hold at every moment.
#include "world.h"
int main(int argc, char **argv) {
  int a = atoi(argv[1]), b = atoi(argv[2]); long moves = 0, good = 0, fails = 0, trouble = 0, dropped = 0;
  for (int seed = a; seed < b; seed++) {
    srand(seed); World w; Rig *g = w.add(GRIPPER); w.start(); SimJoint &j = g->j; auto U = [](double lo, double hi) { return lo+(hi-lo)*rnd(); };
    j.L.stiff = U(2.5, 8); j.L.gear = U(.02, .08); j.L.drag = U(.02, .08); j.L.lead = U(.15, .35); j.boot = U(.2, 2); j.zero = U(-3, 3); j.V0 = U(21, 25); float part = -U(.8, 3.2), none = 50, nm = U(.6, 1.8); j.L.contact = none; j.th = -U(.5, 6);
    w.run(3000); w.in.manual = true; w.pageOpen = true; w.run(100); auto setk = [&](uint8_t k, float v) { w.box.change(GRIPPER, k, v, w.ms()); while (w.box.changing()) w.run(20); }; setk(KEY_TORQUE, nm); setk(KEY_OPEN, -part+1.7f); setk(KEY_END, -part-.6f); setk(KEY_WINDOW, -part+.6f);
    auto zero = [&] { w.in.manual = true; w.pageOpen = true; w.run(100); for (int i = 0; i < 6 && !(g->d.m.s.place && g->d.m.s.state == IS_PARKED); i++) { w.box.request(GRIPPER, DO_HOME, w.ms()); while (!w.box.idle()) w.run(50); w.run(3000); } w.in.manual = false; w.pageOpen = false; w.run(100); }; zero();
    bool holding = false, ordered = false; double grip = 0;
    auto rules = [&](const char *when) { double t = j.stiffTorque(); const char *bad = nullptr; bool tightNow = j.L.contact < 10 && t > .72*nm-.1;
      if (w.box.out.part && !tightNow) bad = "shown as holding, but it is not"; if (w.box.out.mfin && g->d.m.s.state == IS_CLAMPED && !tightNow) bad = "finish signal without a grip"; if (holding && !ordered && t < grip-.12) bad = "let go without an order";
      if (bad) { fails++; printf("seed %d %s: %s (%.2f of %.2f Nm)\n", seed, when, bad, t, nm); return false; } return true; };
    bool fine = true; for (int k = 0; k < 24 && fine; k++) {
      if (!g->d.m.s.place || w.box.unit[GRIPPER].lost) { w.loss = 0; w.jam = false; w.run(3000); if (!holding || j.stiffTorque() < .05) { j.L.contact = none; holding = false; zero(); } else { w.in.manual = true; w.pageOpen = true; w.run(100); for (int q = 0; q < 40 && j.stiffTorque() > .02; q++) { w.box.request(GRIPPER, DO_JOG_OPEN, w.ms()); while (!w.box.idle()) w.run(20); w.run(100); } holding = false; ordered = true; j.L.contact = none; zero(); ordered = false; } }
      int st = g->d.m.s.state; int code = st == IS_CLAMPED ? 6 : st == IS_OPEN ? (rnd() < .8 ? 5 : 7) : 6; bool there = rnd() < .85, wide = !there && rnd() < .5; if (code == 5) { j.L.contact = there && j.th < part-.05 ? part : wide && j.th < part-1.05 ? part-1 : none; } int tr = rnd() < .4 ? (int)(rnd()*5) : -1; w.loss = rnd() < .3 ? U(0, .4) : 0;
      ordered = code != 5; moves++; w.in.go = false; w.dial(code); w.in.go = true; double at = U(0, 4), t0 = T_us/1e6; bool done = false, hit = false;
      while (T_us/1e6-t0 < 12 && !done && fine) { w.run(4); if (tr >= 0 && !hit && T_us/1e6-t0 > at) { hit = true; trouble++; if (tr == 0) { w.in.go = false; } if (tr == 1) w.jam = true; if (tr == 2) { g->boot(w.ms()); } if (tr == 3) { j.err = 0xC; j.on = false; } if (tr == 4) { w.boxOn = false; w.run(200); w.start(); w.boxOn = true; } } done = w.box.out.mfin || (hit && T_us/1e6-t0 > at+3); fine = rules("in a move"); }
      if (w.box.out.mfin) good++; if (w.box.out.mfin && code == 5 && !there) { printf("seed %d: finish with %s\n", seed, wide ? "something too wide" : "no part"); fails++; fine = false; } w.run(30); w.in.go = false; w.run(40); w.jam = false; j.err = 0; for (int i = 0; i < 100 && fine; i++) { w.run(30); fine = rules("after"); }
      ordered = false; holding = g->d.m.s.state == IS_CLAMPED; grip = j.stiffTorque(); if (g->d.m.s.state != IS_CLAMPED && code != 5) j.L.contact = none;
    }
    for (auto r : w.rigs) delete r;
  }
  printf("seeds %d to %d : %ld moves, %ld finished, %ld troubles, %ld rule breaks\n", a, b, moves, good, trouble, fails); return fails != 0;
}
