// Random parts, random joints, random trouble. The rules below must hold at every moment.
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <string>
#include <deque>
#include <vector>
#include <map>
#define private public
#include "world.h"
static int fails = 0; static long moves = 0, good = 0, resets = 0, jams = 0, crashes = 0, errors = 0, cuts = 0, hands = 0, presses = 0; static std::map<int,int> *why; static double over[2] = {0, 0}, secs[2] = {0, 0};
int main(int argc, char **argv) {
  int a = atoi(argv[1]), b = atoi(argv[2]); std::map<int,int> m; why = &m;
  for (int seed = a; seed < b; seed++) {
    srand(seed); World w; Rig *v = w.add(VISE1); w.start(); SimJoint &j = v->j; auto U = [](double lo, double hi) { return lo+(hi-lo)*rnd(); };
    j.L.J = U(.03, .35); j.L.gear = U(.3, 2); j.L.drag = U(.3, 2); j.L.stiff = exp(U(log(140), log(1400))); j.L.lead = U(.08, .25); j.L.stick = U(1.05, 1.5); j.L.pin = U(.07, .40); v->spikes = rnd() < .3 ? .002 : 0; j.boot = U(.2, 2.0); j.zero = U(-3, 3); j.Rb = U(.05, .25); j.V0 = U(20.5, 25.2); j.scale = U(.92, 1.08); j.canLoss = rnd() < .3 ? .02 : 0; j.th = -U(.6, 2); w.loss = rnd() < .5 ? U(0, .2) : 0; w.dup = 1;
    float ft = rnd() < .35 ? U(2.5, 6) : U(4, 30), target = ft*FTLB; w.run(3000); w.in.manual = true; w.pageOpen = true; w.run(60); w.box.change(VISE1, KEY_TORQUE, target, w.ms()); while (w.box.changing()) w.run(20); w.box.change(VISE1, KEY_SCALE, j.scale*U(.97, 1.03), w.ms()); while (w.box.changing()) w.run(20); w.box.change(VISE1, KEY_DRAG, j.L.gear*U(.7, 1.3), w.ms()); while (w.box.changing()) w.run(20); w.box.request(VISE1, DO_LEARN, w.ms()); while (!w.box.idle()) w.run(50); w.run(600); w.in.manual = false; w.pageOpen = false; w.run(100);
    float most = (target+j.L.gear)*1.6f+12; bool told = false;
    auto rules = [&](const char *when) {
      double t = tight(v); const char *bad = nullptr;
      if (w.box.out.mfin && told && v->d.m.s.state == IS_CLAMPED && t < .80*target-.5) bad = "finish signal while the vise is not tight";
      if (w.box.out.vise1 && t < .78*target-.5) bad = "shown as clamped but not tight"; if (w.box.out.mfin && told && v->d.m.s.state == IS_CLAMPED && !v->clampSensor()) bad = "finish signal while the sensor feels nothing";
      if (!w.in.go && w.box.idle() && j.on && fabs(j.w) > .3 && !v->frozen && v->d.m.fault != F_BUTTON) { static int n; if (++n > 8000) bad = "turning without an order"; }
      if (fabsf(j.motor) > most*1.1f+3 && fabsf(j.motor) > 86) bad = "pushed harder than its limit";
      if (bad) { fails++; printf("seed %d, %s : %s (%.1f of %.1f Nm, state %d, fault %d)\n", seed, when, bad, t, target, v->d.m.s.state, v->d.m.fault); return false; } return true; };
    bool fine = true;
    for (int k = 0; k < 14 && fine; k++) {
      bool clamp = k % 2 == 0 ? false : true; int code = clamp ? 1 : 2; int trouble = rnd() < .5 ? (int)(rnd()*8) : -1; double at = U(0, 5); if (clamp && j.stiffTorque() == 0) { double c = trouble == 6 ? U(-.9, .9) : 0; if (j.th < c-.02 && j.th < j.L.contact-.02) { j.L.contact = c; hands += c != 0; } } w.dial(code); w.in.go = true; told = true; uint64_t t0 = T_us; bool hit = false, seen = false; auto pass = [&](double ms) { for (double q = 0; q < ms; q += 1) { w.run(1); seen |= w.box.out.mfin; } }; moves++;
      while (!w.box.out.mfin && !seen && T_us-t0 < 32000000 && !w.box.out.fault) { w.step(); if (T_us % 2000 == 0) fine = fine && rules("during"); if (!fine) break;
        if (trouble >= 0 && !hit && (T_us-t0) > at*1e6) { hit = true;
          if (trouble == 0) { resets++; break; } if (trouble == 7) { presses++; v->press(U(70, 400)); } if (trouble == 1) { jams++; w.jam = true; pass(U(50, 2500)); w.jam = false; } if (trouble == 2) { crashes++; v->frozen = true; pass(U(5, 3000)); if (rnd() < .5) { v->frozen = false; v->boot(w.ms()); } v->frozen = false; } if (trouble == 3) { errors++; j.err = 8+(int)(rnd()*7); j.on = false; }
          if (trouble == 4) { cuts++; v->powered = false; j.setPower(false); pass(U(100, 4000)); v->powered = true; v->boot(w.ms()); } if (trouble == 5) { cuts++; w.boxOn = false; w.run(U(50, 2000)); MachineInputs keep = w.in; w.start(); w.in = keep; w.boxOn = true; } } }
      if (w.box.out.mfin) { good++; double t = tight(v); if (clamp && t < .80*target-.5 || !clamp && j.stiffTorque() > 0) { fine = false; fails++; printf("seed %d : finish signal but %s (%.1f of %.1f Nm, stiffness %.0f, J %.2f)\n", seed, clamp ? "not tight" : "not loose", t, target, j.L.stiff, j.L.J); } if (clamp) { double o = (t-target)/FTLB; int q = target < 13.5 ? 0 : 1; if (o > over[q]) over[q] = o; secs[q] = fmax(secs[q], trouble < 0 ? (T_us-t0)/1e6 : 0); } if (clamp && t > (v->d.m.sawOff ? 1.1 : 1.35)*target+1.1) { fine = false; fails++; Motion &q = v->d.m; printf("seed %d move %d : too tight, %.1f of %.1f Nm, stiffness %.0f, J %.2f, gear %.1f, scale %.2f | trouble %d sawOff %d lead %.3f pin %.2f idle %.2f s.idle %.2f drift %.2f touch %.2f set scale %.2f drag %.2f\n", seed, k, t, target, j.L.stiff, j.L.J, j.L.gear, j.scale, trouble, q.sawOff, q.s.lead, j.L.pin, q.idle, q.s.idle, q.drift(), q.touchPull, q.s.set[KEY_SCALE], q.s.set[KEY_DRAG]); } } else if (trouble != 0 && !seen) { m[w.box.fault]++; if (w.box.fault == NO_FAULT) { fails++; printf("seed %d : no finish and no fault after %.1f s, trouble %d, box doing %d, unit busy %d fault %d order state %d, boot %.2f\n", seed, (T_us-t0)/1e6, trouble, w.box.doingUnit(), v->d.m.busy(), v->d.m.fault, v->d.m.s.state, j.boot); } }
      w.run(20); w.in.go = false; uint64_t t1 = T_us; while (j.on && fabs(j.w) > .05 && T_us-t1 < 3000000 && v->d.m.fault != F_BUTTON) w.step(); if (v->d.m.fault == F_BUTTON) { w.run(150); if (j.w > .05) { fine = false; fails++; printf("seed %d : still closing after the button was pressed\n", seed); } w.run(4000); } else if (T_us-t1 > 900000) { fine = false; fails++; printf("seed %d : still turning %.2f s after the signal went away\n", seed, (T_us-t1)/1e6); } w.run(50); w.run(U(300, 5000)); j.err = 0; fine = fine && rules("after");
      if (v->d.m.s.place == 0 || v->d.m.s.state == IS_UNKNOWN && rnd() < .5) { w.in.manual = true; w.pageOpen = true; w.run(100); if (!w.box.request(VISE1, DO_LEARN, w.ms())) while (!w.box.idle()) w.run(50); w.run(600); w.in.manual = false; w.pageOpen = false; w.run(100); }
    }
    for (auto r : w.rigs) delete r;
  }
  printf("most over : %.1f ft-lb when set under 10, %.1f ft-lb when set to 10 or more. slowest clamp without trouble %.1f s and %.1f s\n", over[0], over[1], secs[0], secs[1]); printf("%ld moves, %ld finished. trouble: %ld resets, %ld radio gaps, %ld crashes, %ld joint errors, %ld power cuts, %ld wrong parts, %ld presses of the button. %d rule breaks\n", moves, good, resets, jams, crashes, errors, cuts, hands, presses, fails); for (auto &p : m) printf("   %4d  %s\n", p.second, faultText(p.first)); return fails != 0;
}
