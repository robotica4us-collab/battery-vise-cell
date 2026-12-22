// device.h : what a vise or the gripper does with the orders it hears. The moves themselves are in motion.h
#pragma once
#include "motion.h"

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
  // the push button only asks. The box decides, because it knows whether the machine is running
  void button(uint32_t now) { if (m.working() && alone) { m.stop(F_STOPPED, now); return; } pressed = true; told = false; pressedAt = now; stayUp(now, 2500); }

  // straight from the USB cable, for testing on the bench without the relay box
  void bench(uint8_t action, uint32_t now) { if (m.busy()) return; alone = true; order = 0; m.start(action, now); stayUp(now, 2500); }
  void benchStop(uint32_t now) { m.stop(F_STOPPED, now); }

  void tick(uint32_t now) {
    if (m.working() && !alone) { if (since(now, heard, 300)) m.stop(F_LOST_BOX, now); else if (!keep) m.stop(F_STOPPED, now); }
    if (pressed && told && since(now, toldAt, 150)) pressed = false;
    if (pressed && !told && since(now, pressedAt, 1500)) {                                    // no box in reach : a vise may clamp by itself, but never open
      pressed = false; if (!m.busy() && me != GRIPPER) { alone = true; order = 0; m.start(DO_CLAMP, now); }
    }
    if (m.sense(now)) shout = true; if (shout) stayUp(now, 300);                     // the part came loose : say so until the box answers
    m.rest(now); m.tick(now); if (m.busy() || m.isWarm()) stayUp(now, 300);
  }
  // returns true when there is something to send
  bool talk(Status &r, uint32_t now) {
    bool news = m.done != wasDone || m.fault != wasFault || m.busy() != wasBusy;
    if (!(reply && since(now, sent, 8)) && !(news || since(now, sent, m.busy() || pressed || shout ? 40 : 100000))) return false;
    reply = false; sent = now; wasDone = m.done; wasFault = m.fault; wasBusy = m.busy();
    memset(&r, 0, sizeof r); r.cell = cell; r.from = me; r.state = m.s.state; r.fault = m.fault; r.detail = m.detail; r.order = order;
    r.flags = (m.busy() ? T_BUSY : 0) | (m.done ? T_DONE : 0) | (m.volts < m.lim.low ? T_LOW : 0) | (m.s.place ? T_PLACE : 0) | (m.s.learned ? T_LEARNED : 0) | (m.switchStuck ? T_SWITCH : 0) | (pressed ? T_BUTTON : 0) | (m.felt ? T_FELT : 0);
    r.torque = (int16_t)(m.reached * 100); float t = m.turns * 100; r.turns = (int16_t)(t > 32000 ? 32000 : t < -32000 ? -32000 : t); r.battery = (uint16_t)(m.volts * 1000); r.heat = m.heat > 127 ? 127 : m.heat;
    r.key = shown; r.value = m.setting(shown); r.cycles = m.s.cycles; r.ticket = ticket; r.count = count; seal(r); return true;
  }
  bool mayNap(uint32_t now) const { return !m.busy() && !pressed && (int32_t)(now - awakeUntil) >= 0; }
  void stayUp(uint32_t now, uint32_t ms) { if ((int32_t)(now + ms - awakeUntil) > 0) awakeUntil = now + ms; }

private:
  uint32_t ticket = 0, count = 0, order = 0, heard = 0, sent = 0, awakeUntil = 0, pressedAt = 0, toldAt = 0; uint8_t shown = KEY_NONE, wasFault = NO_FAULT; bool keep = false, reply = false, pressed = false, told = false, alone = false, shout = false, everHeard = false, wasDone = false, wasBusy = false;
};
