// how long each order takes in the cell : half an inch... no, a quarter inch of vise opening, Op 1 at 12 ft-lb, Op 2 at 40 in-lb
#include "world.h"
int main() { srand(5); double t[8] = {0}; int n[8] = {0}; for (int r = 0; r < 12; r++) { World w; Rig *a = w.add(VISE1), *b = w.add(VISE2), *g = w.add(GRIPPER); w.start(); a->j.th = b->j.th = -1.25; g->j.th = -5; for (auto v : {a, b}) { v->j.L.J = .2+.1*rnd(); v->j.L.gear = .6+.6*rnd(); v->j.L.drag = .4+.4*rnd(); } w.run(3000); float part = -1.91; g->j.L.contact = 50; w.in.manual = true; w.pageOpen = true; w.run(100);
    auto set = [&](int u, int k, float v) { w.box.change(u, k, v, w.ms()); while (w.box.changing()) w.run(20); }; set(1, KEY_TORQUE, 12*FTLB); set(2, KEY_TORQUE, 40/12.*FTLB); for (int u : {1, 2}) { set(u, KEY_OPEN, 2.0f); set(u, KEY_DRAG, (u == 1 ? a : b)->j.L.gear); }
    for (auto v : {g, a, b}) { w.box.request(v->unit, v == g ? DO_HOME : DO_LEARN, w.ms()); while (!w.box.idle()) w.run(50); w.run(2500); } w.in.manual = false; w.pageOpen = false; w.run(100);
    for (int c : {6, 5, 2, 6, 7, 3, 6, 5, 4, 6, 7, 1, 6, 5, 6, 7}) { }
    for (int k = 0; k < 3; k++) for (int c : {2, 6, 5, 6, 7, 1, 4, 6, 5, 6, 7, 3}) { if (c == 5) g->j.L.contact = part; if (c == 7) g->j.L.contact = 50; double s = w.haas(c, 30); if (s > 0) { t[c] += s; n[c]++; } else printf("order %d: %s\n", c, faultText(w.box.fault)); w.run(500+rnd()*4000); } for (auto x : w.rigs) delete x; }
  for (int c = 1; c < 8; c++) printf("order %d : %.2f s on average, %d times\n", c, t[c]/n[c], n[c]); }
