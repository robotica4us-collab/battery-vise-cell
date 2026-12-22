// finger.h : the finger on CYCLE START, a DYNAMIXEL XL330-M288-T. It answers with its position, so the box knows whether it is out of the way and whether it got to the button.
// Protocol 2.0 at 57600 baud, one wire both ways. No pins in here, so it also runs against a simulated servo on a PC.
#pragma once
#include "cell_link.h"

struct OneWire { virtual void put(const uint8_t *p, int n) = 0; virtual int get() = 0; };        // get : one byte, or -1

inline uint16_t dxlCrc(const uint8_t *p, int n) { uint16_t c = 0; while (n--) { c ^= (uint16_t)*p++ << 8; for (int i = 0; i < 8; i++) c = c & 0x8000 ? c << 1 ^ 0x8005 : c << 1; } return c; }
inline int dxlPack(uint8_t *out, uint8_t id, uint8_t what, const uint8_t *data, int n) {       // returns the length
  const uint8_t head[8] = {0xFF, 0xFF, 0xFD, 0x00, id, (uint8_t)(n + 3), 0, what}; memcpy(out, head, 8); memcpy(out + 8, data, n); uint16_t c = dxlCrc(out, 8 + n); out[8 + n] = c; out[9 + n] = c >> 8; return 10 + n;
}

class Finger {
public:
  int32_t outAt = 0, inAt = 0; uint8_t learned = 0;               // steps, 4096 a turn. Taught once from the touchscreen. learned : 1 = out, 2 = in, 3 = both
  uint16_t force = 600;                                           // mA, about 2 lb at the button. It pushes no harder than this
  int32_t at = 0; int16_t load = 0; bool reached = false;         // where it is, mA, and whether the last push got to the button

  void begin(OneWire *w) { wire = w; }
  bool alive(uint32_t now) const { return ever && !since(now, heard, 400); }
  bool taught() const { return learned == 3 && !near_(inAt, outAt); }
  bool out(uint32_t now) const { return taught() && alive(now) && setup == READY_ && near_(at, outAt); }
  void nudge(int steps) { goal = at + steps; byHand = true; }
  void here(bool in) { (in ? inAt : outAt) = at; learned |= in ? 2 : 1; if (taught()) byHand = false; }                  // once it knows both ends, it goes back out by itself
  void tick(bool push, uint32_t now) {
    for (int b; (b = wire->get()) >= 0;) byte_((uint8_t)b, now);
    if (push) byHand = false; if (!byHand && taught()) goal = push ? inAt : outAt;
    if (push && !was) reached = false; was = push; if (push && (near_(at, inAt) || load >= force * 9 / 10 || load <= -(force * 9 / 10))) reached = true;
    if (!alive(now) && setup == READY_) setup = 0;                 // it has lost its power : start again
    if (!since(now, sent, 12)) return; sent = now; uint8_t v[4];
    if (setup == 0) one(64, 0);                                    // torque off, so the next line is allowed
    else if (setup == 1) one(11, 5);                               // position, with a limit on the current
    else if (setup == 2) { v[0] = force; v[1] = force >> 8; write(102, v, 2); }
    else if (setup == 3) { if (!taught() && !byHand) { ask(); if (alive(now)) { goal = at; byHand = true; } return; } place(); }
    else if (setup == 4) one(64, 1);
    else if (goal != told || since(now, toldAt, 250)) { place(); toldAt = now; } else ask();
  }
private:
  enum { READY_ = 5 }; OneWire *wire = nullptr; uint8_t setup = 0, b[40]; int n = 0; bool ever = false, was = false, byHand = false; uint32_t heard = 0, sent = 0, toldAt = 0; int32_t goal = 0, told = 0;
  static bool near_(int32_t a, int32_t x) { int32_t d = a - x; return d < 28 && d > -28; }     // 2.5 degrees, less than 1 mm at the button
  void write(uint16_t reg, const uint8_t *v, int k) { uint8_t p[8] = {(uint8_t)reg, (uint8_t)(reg >> 8)}, o[24]; memcpy(p + 2, v, k); wire->put(o, dxlPack(o, 1, 3, p, k + 2)); asked = 1; }
  void one(uint16_t reg, uint8_t v) { write(reg, &v, 1); }
  void place() { uint8_t v[4] = {(uint8_t)goal, (uint8_t)(goal >> 8), (uint8_t)(goal >> 16), (uint8_t)(goal >> 24)}; told = goal; write(116, v, 4); }
  void ask() { const uint8_t p[4] = {126, 0, 10, 0}; uint8_t o[24]; wire->put(o, dxlPack(o, 1, 2, p, 4)); asked = 2; }        // current, speed, position
  uint8_t asked = 0;
  void byte_(uint8_t x, uint32_t now) {
    b[n++] = x; const uint8_t head[4] = {0xFF, 0xFF, 0xFD, 0x00};
    while (n && memcmp(b, head, n < 4 ? n : 4)) memmove(b, b + 1, --n);                                                      // look for the start of a message
    if (n < 7) return; int len = b[5] | b[6] << 8; if (len < 3 || len > 28) { memmove(b, b + 1, --n); return; } if (n < 7 + len) return;
    bool good = dxlCrc(b, 5 + len) == (uint16_t)(b[5 + len] | b[6 + len] << 8) && b[4] == 1 && b[7] == 0x55; uint8_t err = b[8]; n = 0; if (!good) return;       // our own words come back on the same wire. They are not a 0x55
    heard = now; ever = true;
    if (asked == 2 && len == 14 && !(err & 0x7F)) { load = (int16_t)(b[9] | b[10] << 8); at = (int32_t)((uint32_t)b[15] | (uint32_t)b[16] << 8 | (uint32_t)b[17] << 16 | (uint32_t)b[18] << 24); } else if (asked == 1 && setup < READY_ && !(err & 0x7F)) setup++;
    asked = 0;
  }
};
