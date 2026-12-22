// eye.h : how the camera box reads the Haas, and when it may press CYCLE START. No pins in here, so it also runs against a simulated Haas on a PC.
//
// For an order the Haas shows a picture with a QR code (M130) and stops (M00). The light on top of its control then flashes green.
//   1. The camera reads the same signed code three times within a second, and the light goes dark : the Haas has stopped.
//   2. The box sends the order by radio, and the vise or the gripper reports when it is done.
//   3. The same code is still on the screen, and the light flashes green : the finger presses CYCLE START, while the light is on. If the light goes out before the finger gets there, it turns back.
//   4. The light stays on instead of going out on time, or READY comes up. Either one proves that the press worked.
// If anything is missing the finger stays out, and the Haas stays stopped.
// One code counts once. READY or another order has to be on the screen before it counts again, so an old picture does nothing after RESET, or after the box had no power.
#pragma once
#include "cell_link.h"

// ---------------------------------------------------------------- the codes : one character for the order, nine for the signature
enum Seen : int8_t { NOTHING = -1, READY = 8, FOREIGN = 9 };          // what the camera reads. 0 to 7 is an order, FOREIGN a QR code that is not from this box
const int CODES = 9, CODE_LEN = 10;

class Codes {
public:
  void begin(const char *secret, uint8_t cellNumber) { s.key(secret, "pictures"); cell = cellNumber; }
  void text(int n, char out[CODE_LEN + 1]) const {
    static const char abc[] = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"; uint8_t m[2] = {cell, (uint8_t)n}, t[6]; s.sign(m, 2, t, 6); uint64_t v = 0; for (uint8_t x : t) v = v << 8 | x;
    out[0] = n == READY ? 'R' : (char)('0' + n); for (int i = 1; i < CODE_LEN; i++) out[i] = abc[v >> (48 - 5 * i) & 31]; out[CODE_LEN] = 0;
  }
  int8_t read(const char *t) const { char x[CODE_LEN + 1]; int n = *t == 'R' ? READY : *t >= '0' && *t <= '7' ? *t - '0' : -1; if (n < 0 || strlen(t) != CODE_LEN) return FOREIGN; text(n, x); return memcmp(x, t, CODE_LEN) ? (int8_t)FOREIGN : (int8_t)n; }
private:
  Signer s; uint8_t cell = 1;
};

// ---------------------------------------------------------------- the light on top of the Haas's control
class Beacon {
public:
  enum Color : uint8_t { DARK, GREEN, RED };
  uint16_t slow = 1500;                                            // ms. A light that stays the same for longer than this is not flashing
  uint16_t glow = 0, gap = 0;                                      // ms on and ms off while it flashes. Learned once
  uint32_t greens = 0, odd = 0;                                    // how often it has turned green, and how often it was out of step
  void see(Color c, uint32_t now) {
    heard = now; ever = true; if (c != raw) { raw = c; rawAt = now; }
    if (raw != level && since(now, rawAt, 60)) { if (!late && now - changed + 150 < usual()) { odd++; oddAt = now; } level = raw; changed = now; late = false; if (level == GREEN) greens++; }
    if (now - changed > usual() + 120u) { if (!late) odd++; late = true; oddAt = now; }
    if (level == GREEN) { greenAt = now; wasGreen = true; } if (level == RED) { redAt = now; wasRed = true; }
  }
  bool known() const { return glow && gap; }
  bool even(uint32_t now, uint32_t ms) const { return known() && ever && !blind(now) && !red(now) && since(now, oddAt, ms); }             // it has been flashing in step for that long : the Haas has been waiting at the same place
  bool dark() const { return level == DARK; }
  bool green() const { return level == GREEN; }
  bool staysOn(uint32_t now, uint32_t ms) const { return level == GREEN && now - changed + ms < glow; }       // going by the last flash, it will still be on that much later
  bool off(uint32_t now) const { return level == DARK && since(now, changed, slow); }                         // idle : RESET, or no program running
  bool on(uint32_t now) const { return level == GREEN && since(now, changed, slow); }                         // a program is running
  bool red(uint32_t now) const { return level == RED || (wasRed && !since(now, redAt, slow)); }               // a fault, or E-STOP
  bool justGreen(uint32_t now) const { return wasGreen && !since(now, greenAt, slow); }
  bool blind(uint32_t now) const { return !ever || since(now, heard, 600); }                                  // the sensor has stopped talking
  const char *name(uint32_t now) const { return blind(now) ? "blind" : red(now) ? "red" : off(now) ? "off" : on(now) ? "on" : "flashing"; }
private:
  uint32_t usual() const { return level == GREEN ? glow : gap; }
  bool late = false; Color raw = DARK, level = DARK; uint32_t rawAt = 0, changed = 0, heard = 0, greenAt = 0, redAt = 0, oddAt = 0; bool ever = false, wasGreen = false, wasRed = false;
};

// ---------------------------------------------------------------- one order after the other
class Eye {
public:
  enum Step : uint8_t { WATCHING, SEEN, WORKING, PRESSING, CHECKING, STUCK };
  Step step = WATCHING; int8_t order = NOTHING;                    // the order being done, or the last one
  int8_t code = NOTHING;                                           // what is on the screen, read three times within a second. It stays when the view is blocked
  uint8_t fault = NO_FAULT;
  bool go = false;                                                 // to box.h : the Haas is waiting with this order
  bool push = false;                                               // to the finger
  bool speak = false;                                              // true for one tick : tell box.h the number, so it can wake the unit
  bool press = true;                                               // false : leave CYCLE START to the operator
  uint16_t pushMs = 180;                                           // how long the finger is told to stay in
  uint8_t tries = 0;

  // every picture the camera has looked at, 8 a second or more
  void look(int8_t what, uint32_t now) {
    if (what == NOTHING) return; if (what == code) codeAt = now;
    if (what != last) { last = what; run = 0; } if (run && since(now, first, 1000)) { first = second; second = third; run--; if (run && since(now, first, 1000)) run = 0; }
    (run == 0 ? first : run == 1 ? second : third) = now; if (++run >= 3) { run = 2; first = second; second = now; if (code != what) { code = what; fresh = true; newAt = now; } codeAt = now; }
  }
  bool visible(uint32_t now) const { return code != NOTHING && !since(now, codeAt, 400); }

  // free, done, failed : what box.h says.  stop : the red button.  manual : somebody is working from the touchscreen.  finger : it is out, and it answers
  void tick(uint32_t now, const Beacon &light, bool stop, bool manual, bool free, bool done, bool failed, uint8_t boxFault, bool finger) {
    speak = false; bool other = false;                             // something else came up on the screen
    ripe = light.even(now, 3000) && code >= 0 && code <= 7 && visible(now) && since(now, newAt, 3000);        // the Haas has been waiting with this picture for a while, so it isn't an old one
    if (fresh) { fresh = false; if (code == READY) armed = true; else if (code <= 7) { if (used == NOTHING) used = code; else if (code != used) armed = true; } other = code != order && code != FOREIGN; }   // the very first code after power-up may be an old one
    if (push && since(now, pushAt, pushMs)) push = false;
    if (stop && step != WATCHING && step != STUCK) { give(F_BOX_STOP); return; }
    if (stop || manual) { armed = false; if (code <= 7 && code != NOTHING) used = code; if (step == STUCK && manual) step = WATCHING; if (step == WATCHING) return; }
    switch (step) {
      case WATCHING:
        if (armed && code >= 0 && code <= 7 && visible(now)) { order = code; step = SEEN; at = now; speak = true; tries = 0; } break;
      case SEEN:
        if (other) { step = WATCHING; break; } if (since(now, codeAt, 1500)) { step = WATCHING; break; }        // nothing has been done yet, so it still counts
        if (light.blind(now)) { give(F_LIGHT); break; } if (!finger) { if (since(now, at, 1500)) give(F_FINGER); break; }
        if (free && light.dark() && light.justGreen(now) && !light.red(now)) { step = WORKING; go = true; armed = false; used = order; mark = light.greens; fault = NO_FAULT; } break;
      case WORKING:
        if (light.blind(now)) { give(F_LIGHT); break; } if (light.red(now) || light.off(now)) { give(F_HAAS_STOPPED); break; } if (other || light.on(now)) { give(F_WENT_ON); break; }
        if (failed) { give(boxFault); break; } if (done) { step = PRESSING; at = now; } break;
      case PRESSING:
        if (other || light.on(now)) { leave(); break; }                                                          // the operator was faster
        if (light.red(now) || light.off(now)) { give(F_HAAS_STOPPED); break; }
        if (press && finger && visible(now) && light.greens != mark && light.staysOn(now, 160) && !light.blind(now)) { push = true; pushAt = now; tries++; hidden = false; odd = light.odd; step = CHECKING; } break;
      case CHECKING:
        if (other || light.on(now)) { leave(); break; } if (light.red(now) || light.off(now)) { give(F_HAAS_STOPPED); break; }
        if (push && !light.green() && !since(now, pushAt, 90)) { push = false; tries--; step = PRESSING; break; }     // the light went out while the finger was on its way : that may be RESET
        if (light.odd != odd) { leave(); break; }                                                                // out of step : the Haas has gone on. Whatever is on the screen now, don't press again
        if (!visible(now)) hidden = true;                                                                        // after a gap it could be the same order for the second time, so don't press again
        if (since(now, pushAt, 2500) && visible(now)) { if (tries < 3 && !hidden) step = PRESSING; else give(F_NO_START); } break;
      case STUCK: if (other) step = WATCHING; break;
    }
  }
  bool again() { if (!ripe || step != STUCK && step != WATCHING) return false; armed = true; step = WATCHING; return true; }      // the operator has put it right : do the order on the screen
  bool asks() const { return ripe && (step == STUCK || step == WATCHING && !armed); }                                // an order is on the screen, and it will not start by itself
  bool waiting() const { return step == PRESSING && !press; }                                                       // done, and it is the operator's turn

private:
  int8_t last = NOTHING, used = NOTHING; uint8_t run = 0; uint32_t first = 0, second = 0, third = 0; bool armed = false, fresh = false, hidden = false, ripe = false; uint32_t codeAt = 0, newAt = 0, at = 0, pushAt = 0, mark = 0, odd = 0;
  void give(uint8_t f) { fault = f; go = push = armed = false; if (code >= 0 && code <= 7) used = code; step = STUCK; }
  void leave() { go = push = false; step = WATCHING; }
};
