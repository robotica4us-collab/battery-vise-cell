// The whole camera box on a PC : a finger servo that talks the real protocol, a color sensor, a Haas, vises and a gripper by radio.
#pragma once
#include <deque>
#include <functional>
#include <vector>
#include <string>
#include <cmath>
#include "world.h"
#include "haas.h"
#include "desk.h"

// ---------------------------------------------------------------- the servo : registers, a motor with a limited current, and a push button in its way
struct Servo : OneWire {
  bool power = true; uint8_t reg[160] = {0}; std::deque<std::pair<uint64_t, uint8_t>> line; std::vector<uint8_t> in; double pos = 2050, button = 1e9, free_ = 1e9; int refused = 0, bad = 0; bool noise = false;
  int32_t i32(int a) const { int32_t v; memcpy(&v, reg+a, 4); return v; } uint16_t u16(int a) const { uint16_t v; memcpy(&v, reg+a, 2); return v; }
  void off() { memset(reg, 0, sizeof reg); reg[11] = 3; in.clear(); } Servo() { off(); }
  void put(const uint8_t *p, int n) override { for (int i = 0; i < n; i++) line.push_back({T_us+174*(i+1), p[i]}); if (!power) return; in.insert(in.end(), p, p+n); parse(n); }      // the box hears itself, it's the same wire
  int get() override { if (line.empty() || line.front().first > T_us) return -1; int b = line.front().second; line.pop_front(); if (noise && rnd() < .01) b ^= 1 << (rand() & 7); return b; }
  void answer(const std::vector<uint8_t> &d, uint8_t err, int sent) { uint8_t o[64], x[40]; x[0] = err; for (size_t i = 0; i < d.size(); i++) x[1+i] = d[i]; int n = dxlPack(o, 1, 0x55, x, d.size()+1); for (int i = 0; i < n; i++) line.push_back({T_us+174*sent+500+174*(i+1), o[i]}); }
  void parse(int sent) {
    while (in.size() >= 10) { if (in[0] != 0xFF || in[1] != 0xFF || in[2] != 0xFD) { in.erase(in.begin()); continue; } int len = in[5] | in[6] << 8; if ((int)in.size() < 7+len) return; std::vector<uint8_t> m(in.begin(), in.begin()+7+len); in.erase(in.begin(), in.begin()+7+len);
      if (dxlCrc(m.data(), 5+len) != (m[5+len] | m[6+len] << 8)) { bad++; continue; } if (m[4] != 1) continue; int a = m[8] | m[9] << 8;
      if (m[7] == 3) { int k = len-5; if (a < 64 && reg[64]) { refused++; answer({}, 7, sent); continue; } memcpy(reg+a, &m[10], k); if (a == 11 || a == 64 && reg[64]) { int32_t p = lround(pos); if (a == 64) memcpy(reg+116, &p, 4); } answer({}, 0, sent); }       // switching the torque on sets the goal to where it is
      else if (m[7] == 2) { int k = m[10] | m[11] << 8; int32_t p = lround(pos); memcpy(reg+132, &p, 4); answer(std::vector<uint8_t>(reg+a, reg+a+k), 0, sent); } else answer({}, 2, sent); }
  }
  void step(double dt) { if (!power || !reg[64]) return; double g = i32(116), d = g-pos, v = 7000*dt; double to = fabs(d) < v ? g : pos+(d > 0 ? v : -v); int16_t ma = 40; if (free_ < 1e8 && (free_ < button ? false : to > free_)) { to = free_; ma = u16(102); } if (to > button) { ma = 40+(to-button)*6; if (ma > u16(102)) { ma = u16(102); to = button+(ma-40)/6.; } } pos = to; if (d < 0) ma = -ma; if (fabs(d) < 1) ma = 10; memcpy(reg+126, &ma, 2); }
};
struct Cable : Desk { using Desk::Desk; std::vector<std::string> said; void say(const char *l) override { said.push_back(l); } bool told(const char *w) { for (auto &s : said) if (s.find(w) != std::string::npos) return true; return false; } };

// ---------------------------------------------------------------- everything together
struct Whole {
  World w; Haas h; Eye eye; Beacon light; Codes codes; Servo servo; Finger finger; Cable desk; bool pi = true, sensor = true; double bright = 1500, dim = 60; uint64_t nextLook = 0; int seen[2] = {NOTHING, NOTHING}; bool stop = false, was = false; int presses = 0; double sensorGain[4] = {1, 4, 16, 60}; int32_t farther = 260; bool contact = false;
  Whole(bool all = false) : desk(w.box, eye, light, finger, codes) { codes.begin("a key for testing", 1); w.ticks = false; w.add(VISE1); w.rigs[0]->j.th = -1.25; if (all) { w.add(VISE2)->j.th = -1.25; w.add(GRIPPER)->j.th = -5; w.rigs[2]->j.L.contact = 50; } w.start(); finger.begin(&servo); }
  ~Whole() { for (auto r : w.rigs) delete r; }
  void step() {
    w.step(); h.step(); if (T_us % 2000) return; uint32_t t = w.ms();
    if (pi && T_us >= nextLook) { nextLook = T_us+80000; int c = seen[1]; seen[1] = seen[0]; seen[0] = h.shown; char x[CODE_LEN+1], l[40]; if (c >= 0 && c <= READY && rnd() > .1) { codes.text(c, x); snprintf(l, sizeof l, "c %s", x); desk.line(l, t); } else desk.line("n", t); }
    if (sensor && t % 24 == 0) { Beacon::Color c = h.light(); double g = sensorGain[desk.gain]/16; auto v = [&](double x) { x = x*g*(1+.03*(rnd()-.5)); return (uint16_t)(x > 10240 ? 10240 : x); }; double G = c == Beacon::GREEN ? bright : dim, R = c == Beacon::RED ? bright : dim*1.1; desk.color(v(R), v(G), v(R+G+dim), t); }
    desk.stop = stop; desk.tick(t); servo.step(.002); finger.tick(eye.push, t); w.talk(); contact = servo.pos > servo.button+20; h.button(contact); if (contact && !was) presses++; was = contact;
  }
  void run(double ms) { uint64_t e = T_us+(uint64_t)(ms*1000); while (T_us < e) step(); }
  bool until(std::function<bool()> f, double ms) { uint64_t e = T_us+(uint64_t)(ms*1000); while (T_us < e) { if (f()) return true; step(); } return f(); }
  void type(const char *l) { desk.line(l, w.ms()); }
  std::string json() { static char b[8000]; desk.json(b, sizeof b, w.ms()); return b+2; }
};
