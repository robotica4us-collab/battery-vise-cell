// The camera box as a whole : the lines from the touchscreen, a simulated finger servo that talks the real protocol, a simulated color sensor, a simulated Haas.
#include <cstdio>
#include <deque>
#include <functional>
#include <vector>
#include <string>
#include <cmath>
#define private public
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
  Whole() : desk(w.box, eye, light, finger, codes) { codes.begin("a key for testing", 1); w.ticks = false; w.add(VISE1); w.start(); w.rigs[0]->j.th = -1.25; finger.begin(&servo); }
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
// a small reader, to see that what goes to the touchscreen is proper JSON
struct Json { const char *p; void sp() { while (*p == ' ') p++; } bool lit(const char *w) { size_t n = strlen(w); if (strncmp(p, w, n)) return false; p += n; return true; }
  bool str() { if (*p++ != '"') return false; while (*p && *p != '"') { if (*p == '\\') p++; p++; } return *p++ == '"'; }
  bool val() { sp(); if (*p == '{') { p++; sp(); if (*p == '}') { p++; return true; } for (;;) { sp(); if (!str()) return false; sp(); if (*p++ != ':') return false; if (!val()) return false; sp(); if (*p == ',') { p++; continue; } return *p++ == '}'; } } if (*p == '[') { p++; sp(); if (*p == ']') { p++; return true; } for (;;) { if (!val()) return false; sp(); if (*p == ',') { p++; continue; } return *p++ == ']'; } } if (*p == '"') return str(); if (lit("null") || lit("true") || lit("false")) return true; char *e; strtod(p, &e); if (e == p) return false; p = e; return true; } };
static int bad = 0, total = 0; static void check(bool ok, const char *what, const std::string &more = "") { total++; if (!ok) bad++; printf("%s  %s%s%s\n", ok ? "pass" : "FAIL", what, more.empty() ? "" : " : ", more.c_str()); }

int main() {
  setvbuf(stdout, nullptr, _IOLBF, 0); srand(3);
  { puts("--- the first day : teach the finger and the light"); Whole c; c.run(3000); check(c.finger.setup == Finger::READY_ || c.finger.setup == 3, "the servo answers and is set up", F("step %.0f, mode %.0f, limit %.0f mA", c.finger.setup, c.servo.reg[11], c.servo.u16(102))); c.run(500); check(c.servo.reg[11] == 5 && c.servo.u16(102) == 600 && !c.servo.refused, "in the mode with a current limit"); check(!c.finger.out(c.w.ms()), "not taught yet, so it doesn't count as ready");
    double p0 = c.servo.pos; c.run(2000); check(fabs(c.servo.pos-p0) < 2, "and it holds still");
    c.servo.button = p0+200; for (int i = 0; i < 2; i++) { c.type("f -30"); c.run(300); } check(fabs(c.servo.pos-(p0-60)) < 4, "the arrows on the touchscreen move it", F("%.0f steps", c.servo.pos-p0)); c.type("fo"); for (int i = 0; i < 6; i++) { c.type("f 50"); c.run(300); } check(c.contact, "up to the button"); c.type("fi"); c.run(500); check(c.finger.taught(), "both ends are learned"); check(c.until([&] { return c.finger.out(c.w.ms()); }, 1000), "it goes back out by itself");
    c.type("t"); c.run(10000); check(c.desk.told("didn't see the light"), "light off : it can't learn it, and says why", ""); c.desk.said.clear(); c.h.start({2}); c.until([&] { return c.h.state == Haas::STOPPED; }, 5000); c.type("t"); c.run(14000); check(c.light.known() && c.desk.mid && abs(c.light.glow-500) < 40 && abs(c.light.gap-500) < 40, "waiting at an M00 : learned", F("%.0f ms on, %.0f ms off. ", c.light.glow, c.light.gap)+(c.desk.said.empty() ? "" : c.desk.said.back())); check(c.eye.asks() || c.eye.step != Eye::WATCHING, "then the order on the screen can go ahead");
    c.type("m 1"); c.run(300); c.type("d 1 99"); c.run(100); check(c.desk.manual, "manual is on"); c.type("d 1 4"); int n = 0; while (c.w.box.idle() == false && n++ < 400) c.run(50); c.run(1000); c.type("m 0"); c.run(500);
    Kept k = c.desk.keep(); Finger f2; Eye e2; Beacon l2; Box b2; Cable d2(b2, e2, l2, f2, c.codes); d2.load(k); check(!memcmp(&k, &c.desk.dirty, 0) && f2.outAt == c.finger.outAt && f2.inAt == c.finger.inAt && f2.taught() && l2.glow == c.light.glow && d2.mid == c.desk.mid && d2.gain == c.desk.gain, "it all survives a power cut"); }
  { puts("--- lights of all kinds"); struct { double on, off; const char *name; } v[] = {{1500, 60, "normal"}, {9000, 300, "very bright"}, {60, 6, "very dim"}, {700, 250, "shop light on it"}}; for (auto &x : v) { Whole c; c.bright = x.on; c.dim = x.off; c.h.moveMin = c.h.moveMax = 30; c.h.start({2}); c.run(4000); c.type("t"); c.run(26000); bool ok = c.light.known() && abs(c.light.glow-500) < 45; check(ok, x.name, F("gain %.0f, %.0f ms on, threshold %.0f, levels up to %.0f", c.desk.gain, c.light.glow, c.desk.mid, x.on*c.sensorGain[c.desk.gain]/16)); if (ok) { c.h.go(); c.run(2500); check(!strcmp(c.light.name(c.w.ms()), "on"), "   steady green is read as on", c.light.name(c.w.ms())); c.h.reset(); c.run(2500); check(!strcmp(c.light.name(c.w.ms()), "off"), "   dark is read as off"); c.h.estop(); c.run(1200); check(!strcmp(c.light.name(c.w.ms()), "red"), "   red is read as red", c.light.name(c.w.ms())); } } }
  auto taught = [](Whole &c) { c.servo.button = 2050+200; c.finger.outAt = 1990; c.finger.inAt = 2050+260; c.finger.learned = 3; c.light.glow = c.light.gap = 500; c.desk.mid = 600; c.run(1500); c.type("m 1"); c.run(200); c.type(F("d 1 %.0f", (double)DO_LEARN).c_str()); while (!c.w.box.idle()) c.run(50); c.run(1200); c.type("m 0"); c.run(200); };
  { puts("--- orders from the screen"); Whole c; taught(c); int p = c.presses; c.h.start({1, 2, 1, 2}); bool ok = c.until([&] { return c.h.finished; }, 60000); check(ok && c.h.orders == 4 && c.presses-p == 4, "clamp, open, clamp, open", F("%.0f orders, %.0f presses, %.2f s an order", c.h.orders, c.presses-p, c.h.total/fmax(1, c.h.orders))); check(c.finger.reached, "the finger reports that it got to the button");
    c.h.start({1}); c.until([&] { return c.w.rigs[0]->j.on && fabs(c.w.rigs[0]->j.w) > .5; }, 20000); c.stop = true; uint64_t t = T_us; c.until([&] { return fabs(c.w.rigs[0]->j.w) < .05; }, 3000); check(T_us-t < 250000, "VISE STOP", F("%.2f s", (T_us-t)/1e6)); c.stop = false; c.run(1500); check(c.eye.fault == F_BOX_STOP && c.h.state == Haas::STOPPED, "the Haas stays stopped"); c.run(3500); c.type("a"); check(c.until([&] { return c.h.finished; }, 30000), "Do it : goes on"); }
  { puts("--- the finger in trouble"); Whole c; taught(c); int p = c.presses; c.servo.power = false; c.h.start({2}); c.run(9000); check(c.eye.fault == F_FINGER && c.presses == p, "servo unplugged : nothing moves, and the box says so", faultText(c.eye.fault)); c.servo.power = true; c.servo.off(); c.run(3000); check(c.finger.out(c.w.ms()), "plugged in again : it sets itself up"); c.type("a"); check(c.until([&] { return c.h.finished; }, 30000), "Do it : goes on");
    c.servo.button = 1e9; c.servo.free_ = 2100; c.h.start({1}); c.run(24000); check(c.eye.fault == F_NO_START && c.finger.load <= 600, "something blocks the finger : three tries at the current limit, then it says so"); c.servo.free_ = 1e9; c.servo.button = 2250; c.run(3000); c.type("a"); check(c.until([&] { return c.h.finished; }, 30000), "cleared, Do it : goes on");
    c.servo.noise = true; c.h.start({2, 1, 2, 1}); check(c.until([&] { return c.h.finished || c.eye.step == Eye::STUCK; }, 90000) && c.h.finished, "noise on the finger's wire : still works", faultText(c.eye.fault)); }
  { puts("--- the computer in trouble"); Whole c; taught(c); c.h.start({2}); c.until([&] { return c.h.finished; }, 30000); c.run(800); c.h.start({1}); c.until([&] { return c.w.rigs[0]->j.on && fabs(c.w.rigs[0]->j.w) > .5; }, 20000); c.pi = false; int p = c.presses; c.run(12000); check(c.presses == p && c.h.state == Haas::STOPPED, "it hangs in the middle of an order : the vise finishes, but no press without a picture", F("%.0f presses, Haas %.0f, step %.0f, fault %.0f", c.presses-p, c.h.state, c.eye.step, c.eye.fault)); c.pi = true; check(c.until([&] { return c.h.finished; }, 30000), "it comes back : goes on by itself");
    c.type("m 1"); c.run(200); c.type(F("d 1 %.0f", (double)DO_OPEN).c_str()); c.until([&] { return c.w.rigs[0]->j.on && fabs(c.w.rigs[0]->j.w) > .5; }, 5000); c.pi = false; uint64_t t = T_us; c.until([&] { return fabs(c.w.rigs[0]->j.w) < .05; }, 5000); check(T_us-t < 1900000, "it hangs during a move from the touchscreen : the vise stops", F("%.2f s", (T_us-t)/1e6)); c.pi = true; c.run(1500);
    for (const char *l : {"", "c", "c ", "d", "d 9 9", "d -1 300", "s 1 99 1e9", "f 99999999", "f -99999999", "zzz", "c 1AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA", "p", "m", "k k k"}) c.type(l); c.run(500); check(true, "nonsense on the cable does no harm"); c.desk.said.clear(); c.type("k"); int n = 0; for (auto &s : c.desk.said) n += s[0] == 'K' && s.size() == 14; check(n == 9, "it hands out the nine codes"); }
  { puts("--- what goes to the touchscreen"); Whole c; taught(c); std::string s = c.json(); Json j{s.c_str()}; check(j.val() && !*j.p, "proper JSON", F("%.0f characters", s.size())); c.h.start({1}); c.run(3500); c.stop = true; c.run(100); s = c.json(); Json k{s.c_str()}; check(k.val() && !*k.p && s.size() < 6800, "also in the middle of trouble", F("%.0f characters", s.size())); FILE *f = fopen("build/desk.json", "w"); if (f) { fputs(s.c_str(), f); fclose(f); } }
  printf("\n%d checks, %d failed\n", total, bad); return bad != 0;
}
