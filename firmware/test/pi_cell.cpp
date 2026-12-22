// The radio board's real program with a simulated Haas, vises and gripper behind it, in real time, for the test of the computer in the camera box (camera_pi/test_pi.py).
//   standard input and output   the USB cable to the computer
//   file 3                      out : what can be seen, 50 times a second : W ms, picture, light, state of the Haas, orders done, presses, vise 1 clamped, vise 2 clamped, gripper holds
//   file 4                      in  : what people do : start 6 5 1,  reset,  estop,  door 0,  stop 1,  part 0
#include <cstdio>
#include <chrono>
#include <sstream>
#include <fcntl.h>
#include <unistd.h>
#include <poll.h>
#define private public
#include "whole.h"
static void lines(int fd, std::string &rest, std::function<void(const std::string &)> f) { char b[4096]; int n = read(fd, b, sizeof b); if (n > 0) rest.append(b, n); size_t i; while ((i = rest.find('\n')) != std::string::npos) { std::string l = rest.substr(0, i); rest.erase(0, i+1); if (!l.empty() && l.back() == '\r') l.pop_back(); f(l); } }
int main(int argc, char **argv) {
  srand(5); double speed = argc > 1 ? atof(argv[1]) : 1; Whole c(true); c.pi = false; c.servo.button = 2250; c.finger.outAt = 1990; c.finger.inAt = 2310; c.finger.learned = 3; c.light.glow = c.light.gap = 500; c.desk.mid = 600; float part = -1.91f;
  c.run(3000); auto hand = [&](int u, int a) { char l[20]; c.type("m 1"); c.run(200); snprintf(l, sizeof l, "d %d %d", u, a); c.type(l); while (!c.w.box.idle()) { c.type("n"); c.run(50); } c.run(1500); }; hand(3, DO_HOME); hand(1, DO_LEARN); hand(2, DO_LEARN); hand(1, DO_OPEN); hand(2, DO_OPEN); hand(3, DO_OPEN); c.type("m 0"); c.run(300);
  fcntl(0, F_SETFL, O_NONBLOCK); fcntl(4, F_SETFL, O_NONBLOCK); std::string in, cmd; bool there = true; uint64_t t0 = T_us, nextW = 0, nextJ = 0; auto wall = std::chrono::steady_clock::now();
  for (;;) {
    double real = std::chrono::duration<double>(std::chrono::steady_clock::now()-wall).count()*speed; if (real > 900) return 0;
    lines(0, in, [&](const std::string &l) { c.desk.line(l.c_str(), c.w.ms()); }); lines(4, cmd, [&](const std::string &l) { std::istringstream s(l); std::string w; s >> w; int x = 0; std::vector<int> v; while (s >> x) v.push_back(x); if (w == "start") c.h.start(v); if (w == "reset") c.h.reset(); if (w == "estop") c.h.estop(); if (w == "door") c.h.door = v[0]; if (w == "stop") c.stop = v[0]; if (w == "part") there = v[0]; if (w == "quit") exit(0); });
    while (T_us-t0 < real*1e6) { if (c.h.at < c.h.list.size() && c.h.part >= 1 && c.h.part <= 2) { int o = c.h.list[c.h.at]; if (o == 5) c.w.rigs[2]->j.L.contact = there ? part : 50; if (o == 7) c.w.rigs[2]->j.L.contact = 50; } c.step(); }
    for (auto &s : c.desk.said) { fputs(s.c_str(), stdout); fputc('\n', stdout); } c.desk.said.clear();
    if (T_us >= nextJ) { nextJ = T_us+200000; printf("J %s\n", c.json().c_str()); } fflush(stdout);
    if (T_us >= nextW) { nextW = T_us+20000; auto tq = [&](int i) { return c.w.rigs[i]->j.stiffTorque(); }; dprintf(3, "W %u %d %d %d %d %d %d %d %d\n", c.w.ms(), c.h.shown, (int)c.h.light(), (int)c.h.state, c.h.orders, c.presses, tq(0) > 9, tq(1) > 9, tq(2) > .5); }
    pollfd p[2] = {{0, POLLIN, 0}, {4, POLLIN, 0}}; poll(p, 2, 4); if (p[0].revents & POLLHUP) return 0;
  }
}
