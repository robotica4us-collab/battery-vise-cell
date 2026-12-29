#pragma once
// A simulated joint, vise, radio and Haas, to run the real program against. Physics at 10 kHz, the program at its real pace.
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <vector>
#include <string>
#include <map>
#include "../drive/device.h"
#include "../drive/box.h"
static int KEYED = (linkKey().key("a key for testing", "radio"), 0);
static double rnd() { return rand() / (RAND_MAX + 1.0); }
static uint64_t T_us = 0;                                                        // the world's clock
struct Load { float J = .20f, gear = 1.0f, drag = 1.0f, contact = 0, stiff = 440, lead = .15f, stick = 1.35f, closedEnd = 9, openEnd = -60, boost = 1, pin = .16f; };   // the vise screw moves the jaw 1/8 in a turn. pin : turns before the jaw face meets the part where the clamp sensor trips, 0.02 in   // turns, Nm, Nm per turn
struct SimJoint {                                                                // flip : the motor sits at the other end of the screw, so it sees everything turned round
  Load L; bool small = false; float V0 = 23.5f, Rb = .16f; double th = 0, w = 0; float zero = 0; bool flip = false; bool power = false, stuckOn = false, dead = false, on = false; uint64_t upAt = 0, lastCmd = 0; uint8_t err = 0; float kd = 0, vd = 0, ff = 0, motor = 0, peak = 0, top = 0, volts = 23.5f; uint8_t hot = 38;
  float pmax = 12.5f, vmax = 20, tmax = 120; uint32_t timeout = 0, mode = 1; bool fixedPmax = false, saturate = false; float boot = .8f; double sess = 0; float scale = 1.0f; double canLoss = 0; std::deque<Frame> out; double J_E = 0; int enables = 0;
  float tpk() const { return small ? 7 : 97; } float w0() const { return (small ? 200 : 60)*RPM*volts/24; } float Kt() const { return small ? 1.2f : 2.58f; } float Rph() const { return small ? .35f : .17f; }
  void setPower(bool p) { if (p && !power) { upAt = T_us+(uint64_t)(boot*1e6); on = false; err = 0; timeout = 0; pmax = small ? 12.5f : 12.5f; kd = vd = ff = 0; double a = fmod(th*TURN+zero, TURN); if (a > TURN/2) a -= TURN; if (a < -TURN/2) a += TURN; sess = a-th*TURN; } power = p || stuckOn; if (!power) { on = false; motor = 0; } }
  bool up() const { return power && !dead && T_us >= upAt; }
  float angle() const { return (float)(th*TURN+sess); }
  Frame news() { float a = angle(), z = flip ? -1 : 1; a *= z; if (saturate) a = a > pmax ? pmax : a < -pmax ? -pmax : a; else while (a > pmax) a -= 2*pmax; if (!saturate) while (a < -pmax) a += 2*pmax; uint32_t p = Joint::pack(a, pmax, 16), v = Joint::pack(z*(float)w, vmax, 12), t = Joint::pack(on ? z*motor/scale : 0, tmax, 12); Frame f; f.id = 0x11; f.len = 8; f.d[0] = (err ? err : on ? 1 : 0) << 4 | 1; f.d[1] = p >> 8; f.d[2] = p; f.d[3] = v >> 4; f.d[4] = (v & 15) << 4 | t >> 8; f.d[5] = t; f.d[6] = 35; f.d[7] = hot; return f; }
  void reply(const Frame &f) { if (rnd() >= canLoss) out.push_back(f); }
  void can(const Frame &f) {
    if (!up() || rnd() < canLoss) return;
    if (f.id == 0x7FF) { uint8_t r = f.d[3]; Frame a = f; a.id = 0x11; float x; uint32_t u; memcpy(&x, f.d+4, 4); memcpy(&u, f.d+4, 4); if (f.d[2] == 0x55) { if (r == R_MODE) mode = u; else if (r == R_TIMEOUT) timeout = u; else if (r == R_PMAX && !fixedPmax) pmax = x; } if (f.d[2] == 0x33) { if (r == R_MODE) memcpy(a.d+4, &mode, 4); else if (r == R_TIMEOUT) memcpy(a.d+4, &timeout, 4); else { x = r == R_PMAX ? pmax : r == R_VMAX ? vmax : tmax; memcpy(a.d+4, &x, 4); } } reply(a); return; }
    if (f.id != 1) return; lastCmd = T_us; bool sp = true; for (int i = 0; i < 7; i++) sp = sp && f.d[i] == 0xFF;
    if (sp && f.d[7] >= 0xFB) { if (f.d[7] == JOINT_ON && !err) { if (!on) enables++; on = true; kd = vd = ff = 0; } if (f.d[7] == JOINT_OFF) on = false; if (f.d[7] == JOINT_CLEAR) { err = 0; } reply(news()); return; }
    vd = Joint::unpack((uint32_t)f.d[2] << 4 | f.d[3] >> 4, vmax, 12); kd = ((uint32_t)f.d[5] << 4 | f.d[6] >> 4)/4095.f*KD_TOP; ff = Joint::unpack((uint32_t)(f.d[6] & 15) << 8 | f.d[7], tmax, 12); if (flip) { vd = -vd; ff = -ff; } reply(news());
  }
  float stiffTorque() const { double x = th-L.contact, y = th-L.closedEnd; return (float)((x > 0 ? L.stiff*x : 0)+(y > 0 ? 400*y : 0)); }
  void step(double dt) {
    if (!power && w == 0) { volts = V0; return; }                                  // asleep : nothing moves
    if (on && timeout && T_us-lastCmd > timeout*50) { err = 0xD; on = false; }
    if (!power) on = false; float t = on ? kd*(vd-(float)w)+ff : 0, cap = tpk()*fmaxf(0, fminf(1, (w0()-fabsf((float)w))/(.55f*w0()))); if (t*w > 0) t = fmaxf(-cap, fminf(cap, t)); t = fmaxf(-tpk(), fminf(tpk(), t)); motor = t*scale; if (fabsf(motor) > top) top = fabsf(motor);
    float Tc = stiffTorque(), back = L.lead*Tc, fr = L.gear+L.drag+(1-L.lead)*Tc; double net = motor-back; if (th < L.openEnd) net += 400*(L.openEnd-th);
    if (fabs(w) < 1e-4) { if (fabs(net) > fr*(net < 0 ? L.stick : 1)) w = (net-(net > 0 ? fr : -fr))/L.J*dt; else w = 0; } else { double s = w > 0 ? 1 : -1, nw = w+(net-s*fr)/L.J*dt; w = nw*s < 0 ? 0 : nw; }
    th += w*dt/TURN; if (Tc+0 > peak) peak = Tc; float i = fabsf(motor)/Kt(), P = power ? fmaxf(0, (float)(motor*w))+1.5f*i*i*Rph()+(on ? 4 : 1.5f) : 0; volts = V0-P/V0*Rb; J_E += P*dt;
  }
};
struct Rig : Board { virtual ~Rig() {}
  Device d; SimJoint j; uint8_t unit; Saved flash; bool hasFlash = false, powered = true, frozen = false; uint32_t napUntil = 0, earsUntil = 0; bool asleep = false; int stores = 0; double napMs = 0, upMs = 0;
  void jointPower(bool on) override { j.setPower(on); if (!on) j.out.clear(); }
  void canSend(const Frame &f) override { j.can(f); }
  bool canRead(Frame &f) override { if (j.out.empty()) return false; f = j.out.front(); j.out.pop_front(); return true; }
  float battery() override { return j.volts; }
  double spikes = 0;                                                              // how many of its readings are wrong while the joint is on, 0.002 = 1 in 500
  int sensor = 0; bool chip = false;                                              // sensor 0 = works, 1 = stuck on, -1 = cable cut. chip : the screw gets tight on a chip, not on the part
  bool clampSensor() override { bool x = sensor ? sensor > 0 : !chip && j.L.contact < 10 && j.th > j.L.contact-j.L.pin; return spikes > 0 && j.on && rnd() < spikes ? !x : x; }
  void store(const Saved &s) override { flash = s; hasFlash = true; stores++; }
  uint32_t random() override { return (uint32_t)rand() << 16 ^ (uint32_t)rand(); }
  void boot(uint32_t ms) { d = Device(); j.setPower(false); d.begin(this, hasFlash ? &flash : nullptr, unit, 1, ms); asleep = false; }
  Tap wire; uint64_t inFrom = 0, inTo = 0; bool cut = false, pinched = false;     // the push button, pressed from one time to another. cut : its wire is broken, which looks the same as pressed, but not on a BUILT_IN_VISE. pinched : its wire touches ground
  void press(double ms) { inFrom = T_us; inTo = T_us+(uint64_t)(ms*1000); }
  void button(uint32_t t, bool napping) { wire.see(cut && !BUILT_IN_VISE || pinched || T_us >= inFrom && T_us < inTo, t, napping); bool a = wire.down(t), b = wire.up(), c = wire.held(t); if (a) d.down(t); if (b) d.tap(t); d.holds(wire.in(), t); if (c) d.stayUp(t, 100); if (a || b || c) asleep = false; }   // the same steps as in drive.ino
  bool ears(uint32_t ms) const { return powered && !frozen && (!asleep || (int32_t)(earsUntil-ms) > 0); }
};
struct Air { uint64_t at; bool toBox; uint8_t unit; std::vector<uint8_t> b; };
struct World {
  Box box; std::vector<Rig*> rigs; std::deque<Air> air; double loss = 0; bool jam = false, boxOn = true; MachineInputs in = {false, false, false, true, false}; double beat = 60; int dup = 0; std::vector<std::string> ev; int lastLog = 0; bool pageOpen = false;
  uint32_t ms() const { return (uint32_t)(T_us/1000); }
  Rig *add(uint8_t unit) { Rig *r = new Rig; r->unit = unit; if (unit == GRIPPER) { r->j.small = true; r->j.vmax = 30; r->j.tmax = 10; r->j.L.J = .0022f; r->j.L.gear = .05f; r->j.L.drag = .05f; r->j.L.stiff = 4.0f; r->j.L.contact = -1.91f; r->j.L.closedEnd = 0; r->j.L.openEnd = -6.95f; r->j.L.lead = .25f; } r->boot(ms()); rigs.push_back(r); return r; }
  void start(bool needOk = false) { uint8_t u = 0; for (auto r : rigs) u |= 1 << r->unit; box = Box(); box.begin(u, 1, needOk, (uint32_t)rand() << 16 ^ (uint32_t)rand(), ms()); lastLog = 0; }
  std::vector<Air> *tape = nullptr;                                              // somebody with a recorder
  void play(const Air &a) { Air b = a; b.at = T_us+300; air.push_back(b); }      // and a transmitter
  void send(bool toBox, uint8_t unit, const void *p, int n) { if (tape) { Air a; a.at = T_us; a.toBox = toBox; a.unit = unit; a.b.assign((const uint8_t*)p, (const uint8_t*)p+n); tape->push_back(a); } if (jam || rnd() < loss) return; int k = 1+(dup && rnd() < .3 ? 1 : 0); while (k--) { Air a; a.at = T_us+800+(uint32_t)(rnd()*2500); a.toBox = toBox; a.unit = unit; a.b.assign((const uint8_t*)p, (const uint8_t*)p+n); air.push_back(a); } }
  bool ticks = true; void talk() { Command c; if (box.talk(c, ms())) send(false, c.to, &c, sizeof c); }                              // ticks = false : somebody else runs the box
  void step() {                                                                  // 100 us
    for (auto r : rigs) r->j.step(1e-4);
    if (T_us % 2000 == 0) {
      uint32_t t = ms();
      for (size_t i = 0; i < air.size();) { if (T_us >= air[i].at) { Air a = air[i]; air.erase(air.begin()+i); if (a.toBox) { Status s; if (boxOn && (int)a.b.size() == sizeof s) { memcpy(&s, a.b.data(), sizeof s); if (sound(s, (int)a.b.size())) box.hear(s, t); } } else for (auto r : rigs) if (r->unit == a.unit && r->ears(t)) { Command c; memcpy(&c, a.b.data(), sizeof c); if (sound(c, (int)a.b.size())) { r->asleep = false; r->d.hear(c, t); } } } else i++; }
      for (auto r : rigs) if (r->powered && !r->frozen) {
        bool nap = r->asleep && !r->ears(t); if (nap ? (r->napUntil-t) % 65 < 2 : t % 4 == 0) r->button(t, nap);                                    // asleep it looks at the button every 65 ms
        if (r->asleep) { r->napMs += 2; if ((int32_t)(t-r->napUntil) >= 0) { r->earsUntil = t+30; r->napUntil = t+500; } if (!r->ears(t)) continue; r->d.tick(t); Status s; if (r->d.talk(s, t)) send(true, 0, &s, sizeof s); if (!r->d.mayNap(t)) r->asleep = false; continue; }   // 470 ms of sleep, 30 ms of listening
        r->upMs += 2; r->d.tick(t); Status s; if (r->d.talk(s, t)) send(true, 0, &s, sizeof s); if (r->d.mayNap(t)) { r->asleep = true; r->earsUntil = t; r->napUntil = t+470; }
      }
      if (boxOn && ticks) { if (pageOpen) box.pageSeen = t; box.tick(t, in); talk(); }
    }
    T_us += 100;
  }
  void run(double milli) { uint64_t e = T_us+(uint64_t)(milli*1000); while (T_us < e) step(); }
  void until(Rig *r, double speed) { uint64_t t = T_us; while (!(r->j.on && (speed > 0 ? r->j.w > speed : r->j.w < speed)) && T_us-t < 8000000) step(); if (T_us-t >= 8000000) puts("   (never started turning)"); }
  // what O04326 does on the Haas : a start, then the number in three pulses
  int cutA = 0, cutB = 0; bool swap = false, shorted = false, stuckA = false, stuckB = false; int skip = -1, extra = -1;      // wiring faults to try
  void wires(bool a, bool b) { if (cutA) a = false; if (cutB) b = false; if (stuckA) a = true; if (stuckB) b = true; if (shorted) a = b = a || b; in.zero = swap ? b : a; in.one = swap ? a : b; run(beat); }
  void dial(int n) { wires(false, false); wires(true, false); wires(true, true); wires(false, false); for (int k = 2; k >= 0; k--) { bool one = n >> k & 1; if (skip != k) { wires(!one, one); wires(false, false); } if (extra == k) { wires(!one, one); wires(false, false); } } }
  // what the Haas does for one command. returns seconds until the finish signal, or -1
  double haas(uint8_t code, double limit = 12) {
    in.go = false; uint64_t t = T_us; dial(code); in.go = true; uint64_t g = T_us; while (!box.out.mfin && (T_us-g) < limit*1e6) step(); bool ok = box.out.mfin; double s = (T_us-t)/1e6; run(20); in.go = false; run(40); if (!ok) run(300); return ok ? s : -1;
  }
};
static std::string F(const char *f, double a, double b = 0, double c = 0, double d = 0) { char s[200]; snprintf(s, sizeof s, f, a, b, c, d); return s; }
static double tight(Rig *r) { return r->j.stiffTorque()+r->j.L.drag; }           // what a torque wrench on the screw would read, Nm
