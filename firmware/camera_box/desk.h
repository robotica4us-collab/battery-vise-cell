// desk.h : what the computer in the camera box and its radio board say to each other over the USB cable, one line of text at a time.
//
//   to the board    c TEXT    this QR code is in the picture       n         no code in this picture
//                   m 0|1     manual off, on                       d U A     do action A with unit U
//                   s U K V   change a setting of a unit           x         stop
//                   a         do the order that is on the screen   p 0|1     press CYCLE START by itself, or leave it to the operator
//                   f N       finger : move by N steps             fo, fi    finger : this is out, this is in
//                   t         teach the light. The Haas has to be waiting at an M00, so that it flashes
//                   k         send the codes
//   from the board  J {...}   everything the touchscreen shows     K n TEXT  one line for each code       M text   an answer for the operator
#pragma once
#include <stdio.h>
#include <stdlib.h>
#include "box.h"
#include "box_json.h"
#include "eye.h"
#include "finger.h"

struct Kept { uint32_t layout; int32_t fingerOut, fingerIn; uint16_t lightMid, glow, gap; uint8_t press, taught, gain; };          // what the board remembers without power
const uint32_t KEPT_LAYOUT = 0x43420001;

class Desk {
public:
  Box &box; Eye &eye; Beacon &light; Finger &finger; Codes &codes; bool manual = false, stop = false; uint16_t mid = 0; uint16_t level[3] = {0, 0, 0}; bool dirty = false; int8_t signalOf[UNITS] = {0};
  uint8_t gain = 2;                                               // 0 to 3 : how far the color sensor turns up its signal
  Desk(Box &b, Eye &e, Beacon &l, Finger &f, Codes &c) : box(b), eye(e), light(l), finger(f), codes(c) {}
  virtual void say(const char *line) = 0;

  void load(const Kept &k) { finger.outAt = k.fingerOut; finger.inAt = k.fingerIn; finger.learned = k.taught & 3; mid = k.lightMid; light.glow = k.glow; light.gap = k.gap; eye.press = k.press; gain = k.gain & 3; }
  Kept keep() const { return {KEPT_LAYOUT, finger.outAt, finger.inAt, mid, light.glow, light.gap, (uint8_t)eye.press, finger.learned, gain}; }

  // the color sensor : red, green, and all the light together
  void color(uint16_t r, uint16_t g, uint16_t all, uint32_t now) {
    level[0] = r; level[1] = g; level[2] = all;
    if (teaching == 1) {                                            // four seconds : how bright is it when it is on, and when it is off
      if (g < low) low = g; if (g > high) high = g; if (all > most) most = all;
      if (most > 9000 && gain > 0) { gain--; learn(now); } else if (since(now, teachAt, 4000) && high < 300 && gain < 3) { gain++; learn(now); }                    // too bright or too dark for the sensor : turn it down or up and start over
      else if (since(now, teachAt, 4000)) { if (high > 2 * low + 20) { mid = low + (high - low) / 2; teaching = 2; teachAt = turnAt = now; was = g > mid; ons = offs = 0; onMs = offMs = 0; } else { teaching = 0; say("M It didn't see the light go on and off. Is the Haas waiting at an M00, with the light flashing green? Is the sensor aimed at it?"); } }
    } else if (teaching == 2) {                                     // then : how long is it on, and how long is it off
      bool on = g > mid; if (on != was && since(now, turnAt, 60)) { if (first) first = false; else if (was) { onMs += now - turnAt; ons++; } else { offMs += now - turnAt; offs++; } was = on; turnAt = now; }
      if (ons >= 3 && offs >= 3) { light.glow = onMs / ons; light.gap = offMs / offs; teaching = 0; dirty = true; char t[80]; snprintf(t, sizeof t, "M The light is learned: %d ms on, %d ms off.", light.glow, light.gap); say(t); }
      else if (since(now, teachAt, 12000)) { teaching = 0; mid = 0; say("M The light didn't flash evenly. Try again while the Haas waits at an M00."); }
    }
    if (mid && light.known() && !teaching) light.see(g > mid && g > r ? Beacon::GREEN : r > mid && r > g + g / 3 ? Beacon::RED : Beacon::DARK, now);
  }
  // one line from the computer. True if the computer is alive
  void line(const char *s, uint32_t now) {
    box.pageSeen = now; int a = 0, b = 0; float v = 0; char w = s[0]; const char *no = nullptr;
    if (w == 'c' && s[1] == ' ') eye.look(codes.read(s + 2), now); else if (w == 'n') eye.look(NOTHING, now);
    else if (w == 'm' && sscanf(s + 1, "%d", &a) == 1) { if (a && !quiet()) no = "Not while an order is running."; else manual = a; }
    else if (w == 'd' && sscanf(s + 1, "%d %d", &a, &b) == 2) no = stop ? "The STOP button is pressed." : box.request((uint8_t)a, (uint8_t)b, now);
    else if (w == 's' && sscanf(s + 1, "%d %d %f", &a, &b, &v) == 3) no = box.change((uint8_t)a, (uint8_t)b, v, now);
    else if (w == 'x') box.cancel(now); else if (w == 'a') { if (!eye.again()) no = "Wait until the Haas has been stopped with that picture for three seconds."; }
    else if (w == 'p' && sscanf(s + 1, "%d", &a) == 1) { eye.press = a; dirty = true; }
    else if (w == 'f' && (s[1] == 'o' || s[1] == 'i')) { if (!quiet()) no = "Not while an order is running."; else { finger.here(s[1] == 'i'); dirty = true; } }
    else if (w == 'f' && sscanf(s + 1, "%d", &a) == 1) { if (!quiet()) no = "Not while an order is running."; else finger.nudge(a < -60 ? -60 : a > 60 ? 60 : a); }
    else if (w == 't') { gain = 2; learn(now); }
    else if (w == 'k') for (int i = 0; i < CODES; i++) { char x[CODE_LEN + 1], t[24]; codes.text(i, x); snprintf(t, sizeof t, "K %d %s", i, x); say(t); }
    if (no) { char t[90]; snprintf(t, sizeof t, "M %s", no); say(t); }
  }
  // the order of these three lines matters : the eye reads what the box said last time, and the box gets what the eye makes of it
  void tick(uint32_t now) {
    eye.tick(now, light, stop, manual, box.free(), box.did(eye.order), box.failed(), box.fault, finger.out(now));
    if (eye.speak) box.spoken((uint8_t)eye.order, now); if (stop && manual) box.cancel(now);
    MachineInputs in = {eye.go, false, false, true, manual}; box.tick(now, in);
  }
  int json(char *buf, int size, uint32_t now) {
    int n = snprintf(buf, size, "J {\"cell\":"); n += boxJson(box, signalOf, manual, true, buf + n, size - n, now); Text t(buf + n, size - n);
    t.add(",\"eye\":{\"step\":%d,\"order\":%d,\"code\":%d,\"seen\":%d,\"asks\":%d,\"turn\":%d,\"tries\":%d,\"fault\":\"%s\",\"stop\":%d,\"press\":%d,\"light\":\"%s\",\"taught\":%d,\"teaching\":%d,\"level\":[%d,%d,%d],\"ms\":[%d,%d]}", eye.step, eye.order, eye.code, eye.visible(now), eye.asks(), eye.waiting(), eye.tries, faultText(eye.fault), stop, eye.press, light.name(now), mid && light.known(), teaching, level[0], level[1], level[2], light.glow, light.gap);
    t.add(",\"finger\":{\"alive\":%d,\"taught\":%d,\"at\":%ld,\"out\":%ld,\"in\":%ld,\"ma\":%d,\"reached\":%d}}", finger.alive(now), finger.learned, (long)finger.at, (long)finger.outAt, (long)finger.inAt, finger.load, finger.reached); return n + t.length();
  }
  bool quiet() const { return eye.step == Eye::WATCHING || eye.step == Eye::STUCK; }
private:
  void learn(uint32_t now) { teaching = 1; teachAt = now; low = 65535; high = most = 0; first = true; }
  uint8_t teaching = 0; bool was = false, first = true; uint32_t teachAt = 0, turnAt = 0, onMs = 0, offMs = 0; uint16_t low = 0, high = 0, most = 0; int ons = 0, offs = 0;
};
