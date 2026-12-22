// device.h : what a vise or the gripper does with the orders it hears. The moves themselves are in motion.h
#pragma once
#include "motion.h"

// The push button's wire, read every few ms. It bounces, and when the wire breaks it looks like a button that is held in for ever
class Tap {
public:
  void see(bool in, uint32_t now, bool napping = false) {
    if (in && !was) { if (dead && !since(now, outAt, 60)) return; dead = was = true; told = false; inAt = napping ? now - 20 : now; }              // just let go : still bouncing.  Between two naps it has been in for a while already
    else if (!in && was) { was = false; dead = told || since(now, inAt, 20); if (!dead) return; outAt = now; if (!told) first = true; if (!since(now, inAt, 5000)) out = true; }
  }
  bool down(uint32_t now) { if (first) { first = false; return true; } if (was && !told && since(now, inAt, 20)) return told = true; return false; }    // it has gone in
  bool up() { bool x = out; out = false; return x; }                                    // it came out again, within 5 seconds
  bool in() const { return was; }
  bool held(uint32_t now) const { return was && !since(now, inAt, 5000); }
  bool stuck(uint32_t now) const { return was && since(now, inAt, 5000); }
private:
  bool was = false, told = false, first = false, out = false, dead = false; uint32_t inAt = 0, outAt = 0;
};

class Device {
public:
  Motion m; uint8_t me = VISE1, cell = 1;

  void begin(Board *b, const Saved *old, uint8_t unit, uint8_t cellNumber, uint32_t now) { me = unit; cell = cellNumber; ticket = b->random(); count = 0; m.begin(b, old, unit == GRIPPER); awakeUntil = now + 3000; }

  void hear(const Command &c, uint32_t now) {
    if (c.cell != cell || c.to != me) return;
    reply = true; stayUp(now, 200);
    if (c.ticket != ticket || (int32_t)(c.count - count) <= 0) return;               // a recording, a repeat, or a box that does not know our number yet. Answer, and do nothing
    count = c.count; heard = now; everHeard = true; shout = false; keep = c.flags & C_KEEP; stayUp(now, c.order || c.flags & C_SOON ? 2500 : 200); if (c.order) pressed = false; else if (pressed && !told) { told = true; toldAt = now; }   // the button : the box knows now, so go on saying it a moment longer and then stop
    if (c.key) { m.change(c.key, c.value); shown = c.key < KEYS ? c.key : (uint8_t)KEY_TORQUE; return; }
    if (!c.order) { if (++shown >= KEYS) shown = KEY_TORQUE; return; }               // a plain question. Each answer carries the next setting
    if (c.order == order || m.busy() || !keep) return;                               // already done, or still finishing the last one. The box asks again
    order = c.order; alone = false; m.start(c.action, now);
  }
  // The push button on a vise : one press clamps, the next unclamps, and that is all it does. At rest it only asks : the box decides, because it knows whether the machine is running.
  //   down : it went in. Jaws that are closing turn round at once, and jaws that stopped before it was a clamp let go again. For that it asks nobody : there may be a finger in them, and nobody cuts in a vise that isn't clamped
  //   tap  : it came out again. Only then does a move start, because a broken wire looks like a button that stays in
  void down(uint32_t now) { bool back = m.turnBack(now); if (back) alone = true; else if (m.caught()) back = letOut = true; used = back; if (back) { pressed = false; quiet = now | 1; stayUp(now, 2500); } }
  void tap(uint32_t now) {
    if (me == GRIPPER) return;
    if (!used) down(now); if (used || m.working() || quiet && !since(now, quiet, 1000)) { used = false; quiet = now | 1; return; }      // the jaws are on their way out. Somebody who keeps on pressing wants them to stay there
    quiet = 0; if (!pressed) { pressed = true; told = false; pressedAt = now; } stayUp(now, 2500);
  }

  // straight from the USB cable, for testing on the bench without the relay box
  void bench(uint8_t action, uint32_t now) { if (m.busy()) return; alone = true; order = 0; m.start(action, now); stayUp(now, 2500); }
  void benchStop(uint32_t now) { m.stop(F_STOPPED, now); }

  void tick(uint32_t now) {
    if (m.working() && !alone) { if (since(now, heard, 300)) m.stop(F_LOST_BOX, now); else if (!keep) m.stop(F_STOPPED, now); }
    if (letOut && !m.busy()) { letOut = false; if (m.caught()) { alone = true; m.start(DO_BACK, now); if (m.busy()) m.fault = F_BUTTON; } }
    if (pressed && told && since(now, toldAt, 150)) pressed = false;
    if (pressed && !told && since(now, pressedAt, everHeard ? 1500 : 500) && !m.busy()) {     // no box in reach
      pressed = false; uint8_t a = m.other(); if (a == DO_CLAMP && !everHeard) a = DO_LEARN;                          // a vise that has not heard a box since it got power works by itself, on any part
      if (!(everHeard && m.s.state == IS_CLAMPED)) { alone = true; order = 0; m.start(a, now); }                       // one that has must not let go of a part. The machine may be cutting
    }
    m.look(); bool out = me != GRIPPER && m.volts < PACK_GONE; if (out != packOut) { packOut = out; shout = true; shoutAt = now; }       // a pack went in or out
    if (m.sense(now)) { shout = true; shoutAt = now; } if (shout && since(now, shoutAt, 30000)) shout = false; if (shout) stayUp(now, 300);      // the part came loose. Say such things until the box answers, but not so long that it empties the battery
    m.rest(now); m.tick(now); if (m.busy() || m.isWarm()) stayUp(now, 300);
  }
  // returns true when there is something to send
  bool talk(Status &r, uint32_t now) {
    bool news = m.done != wasDone || m.fault != wasFault || m.busy() != wasBusy;
    if (!(reply && since(now, sent, 8)) && !(news || since(now, sent, m.busy() || pressed || shout ? 40 : 100000))) return false;
    reply = false; sent = now; wasDone = m.done; wasFault = m.fault; wasBusy = m.busy();
    memset(&r, 0, sizeof r); r.cell = cell; r.from = me; r.state = m.s.state; r.fault = m.fault; r.detail = m.detail; r.order = order;
    r.flags = (m.busy() ? T_BUSY : 0) | (m.done && !alone ? T_DONE : 0) | (m.volts < m.lim.low ? T_LOW : 0) | (m.s.place ? T_PLACE : 0) | (m.s.learned ? T_LEARNED : 0) | (m.switchStuck ? T_SWITCH : 0) | (m.felt ? T_FELT : 0); r.button = pressed ? m.other() : 0;
    r.torque = (int16_t)(m.reached * 100); float t = m.turns * 100; r.turns = (int16_t)(t > 32000 ? 32000 : t < -32000 ? -32000 : t); r.battery = (uint16_t)(m.volts * 1000); r.heat = m.heat > 127 ? 127 : m.heat;
    r.key = shown; r.value = m.setting(shown); r.cycles = m.s.cycles; r.ticket = ticket; r.count = count; seal(r); return true;
  }
  bool asks() const { return pressed; }                                              // a press of the button that nobody has acted on yet
  bool mayNap(uint32_t now) const { return !m.busy() && !pressed && (int32_t)(now - awakeUntil) >= 0; }
  void stayUp(uint32_t now, uint32_t ms) { if ((int32_t)(now + ms - awakeUntil) > 0) awakeUntil = now + ms; }

private:
  uint32_t ticket = 0, count = 0, order = 0, heard = 0, sent = 0, awakeUntil = 0, pressedAt = 0, toldAt = 0, quiet = 0, shoutAt = 0; uint8_t shown = KEY_NONE, wasFault = NO_FAULT; bool keep = false, reply = false, pressed = false, told = false, used = false, letOut = false, alone = false, shout = false, packOut = false, everHeard = false, wasDone = false, wasBusy = false;
};
