// box.h : the side at the Haas, for the relay box and for the camera box. It turns the Haas's signals into orders, and the answers into the finish signal.
//
// An order is a number from 1 to 7. The machine sends it over two relays, M22 and M25 :
//   start   M22 on, then M25 on as well, then both off
//   number  three pulses, the 4s first, then the 2s, then the 1s. A pulse on M22 is a 0, a pulse on M25 is a 1
//   go      M21 on, and the machine waits
// The box sends the order by radio, and closes the finish relay (M-FIN) only after the vise or gripper has reported success.
// It wants a start and exactly three pulses. A broken wire, a stuck relay or swapped wires all spoil that, so they stop the machine instead of giving a wrong order.
#pragma once
#include <stdio.h>
#include "cell_link.h"

struct MachineInputs { bool go, zero, one, okToOpen, manual; };              // go = M21's relay, zero = M22's, one = M25's
struct MachineOutputs { bool mfin, vise1, vise2, part, fault, low; };

enum Order : uint8_t { VISE1_CLAMP = 1, VISE1_OPEN, VISE2_CLAMP, VISE2_OPEN, GRIP, LET_GO, CLOSE_UP };
inline bool decode(uint8_t number, uint8_t &unit, uint8_t &action) {
  switch (number) {
    case VISE1_CLAMP: unit = VISE1;   action = DO_CLAMP; return true;
    case VISE1_OPEN:  unit = VISE1;   action = DO_OPEN;  return true;
    case VISE2_CLAMP: unit = VISE2;   action = DO_CLAMP; return true;
    case VISE2_OPEN:  unit = VISE2;   action = DO_OPEN;  return true;
    case GRIP:        unit = GRIPPER; action = DO_CLAMP; return true;
    case LET_GO:      unit = GRIPPER; action = DO_OPEN;  return true;
    case CLOSE_UP:    unit = GRIPPER; action = DO_PARK;  return true;     // closed, so it fits the tool carousel
  }
  return false;
}

// listens to the two number wires. Give it settled inputs
class Ear {
public:
  bool ready() const { return open && stage == NONE && pulses == 3; }
  uint8_t value() const { return number; }
  bool swapped() const { return wrongWay; }
  int heard() const { return open ? pulses : -1; }                            // pulses so far, -1 = no start yet
  void clear() { open = wrongWay = false; pulses = number = 0; }
  void set(uint8_t n, uint32_t now) { clear(); open = true; pulses = 3; number = n; stage = NONE; was = 0; at = now; }   // the camera box reads the whole number at once
  void hear(bool zero, bool one, uint32_t now) {
    if (open && since(now, at, 60000)) clear();                              // half an order from a minute ago
    uint8_t x = zero | one << 1; if (x == was) return; was = x; at = now;
    if (x == 3) { if (stage == ZERO) { clear(); open = true; stage = START; } else { if (stage == ONE) wrongWay = true; open = false; stage = stage == START ? START : JUNK; } return; }   // both on is a start, but only if M22 came first
    if (x == 0) { if (open && (stage == ZERO || stage == ONE)) { number = number << 1 | (stage == ONE); if (pulses < 9) pulses++; } stage = NONE; return; }                              // a pulse counts when it ends
    if (stage == NONE) stage = x == 1 ? ZERO : ONE; else if (stage != START) { stage = JUNK; open = false; }
  }
private:
  enum : uint8_t { NONE, ZERO, ONE, START, JUNK } stage = NONE; uint8_t was = 0, pulses = 0, number = 0; bool open = false, wrongWay = false; uint32_t at = 0;
};

class Box {
public:
  struct Known { Status s; uint32_t at; bool seen, lost, sure; float set[KEYS]; uint16_t has; uint32_t ticket, count, from, sent; bool asked; };   // from : the first count of this conversation
  struct Event { uint32_t at; uint8_t unit, action, fault, kind; };                       // kind 0 = started, 1 = done, 2 = fault, 3 = stopped
  Known unit[UNITS]; MachineOutputs out; uint8_t inUse = 0, cell = 1; bool needOk = false; uint32_t pageSeen = 0;
  uint8_t fault = NO_FAULT, faultUnit = 0, faultDetail = 0; Event log[24]; uint8_t logged = 0; bool beep = false;

  void begin(uint8_t units, uint8_t cellNumber, bool okInputUsed, uint32_t random, uint32_t now) {
    memset(unit, 0, sizeof unit); memset(&out, 0, sizeof out); memset(log, 0, sizeof log); inUse = units; cell = cellNumber; needOk = okInputUsed; next_ = random ? random : 1; for (int i = 0; i < UNITS; i++) due[i] = now; seenGo = true;
  }
  int8_t lastNumber = -1;                                                                  // the last order number from the Haas, -1 = it did not come through whole
  bool idle() const { return phase == WAITING; }
  bool failed() const { return phase == FAILED; }
  bool free() const { return phase == WAITING && !seenGo && !in.go && !out.mfin; }           // done with the last order, and has seen the signal go away. Only then can 'done' belong to the next one
  bool did(int number) const { return out.mfin && lastNumber == number; }
  void spoken(uint8_t n, uint32_t now) { ear.set(n, now); }                                // the camera box : this order is on the screen. It starts when 'go' comes on
  const MachineInputs &inputs() const { return in; }
  uint8_t doingUnit() const { return phase == WAITING ? 0 : to; } uint8_t doingAction() const { return act; }

  // from the phone page. Returns a reason if it is not allowed
  const char *request(uint8_t u, uint8_t action, uint32_t now) {
    if (!in.manual) return "Turn the Manual switch on first.";
    if (in.go || phase != WAITING) return "The machine or another move has control.";
    if (u < 1 || u >= UNITS || !(inUse & 1 << u)) return "That unit is not set up.";
    fromPage = true; pageSeen = now; begin_(u, action, now); return nullptr;
  }
  void cancel(uint32_t now) { if (phase == CALLING || phase == WORKING) fail(F_STOPPED, now, 3); }
  const char *change(uint8_t u, uint8_t key, float value, uint32_t now) {
    if (!in.manual) return "Turn the Manual switch on first.";
    if (u < 1 || u >= UNITS || !(inUse & 1 << u) || key < 1 || key >= KEYS) return "No such setting.";
    if (wantKey) return "Still sending the last one.";
    wantUnit = u; wantKey = key; wantValue = value; wantSince = now; sentKey = false; return nullptr;
  }
  bool changing() const { return wantKey != 0; }

  void hear(const Status &r, uint32_t now) {
    if (r.cell != cell || r.from < 1 || r.from >= UNITS || !(inUse & 1 << r.from)) return;
    Known &k = unit[r.from]; if (!answers(k, r, now)) return; bool loose = r.fault == F_LET_GO && !(k.seen && k.s.fault == F_LET_GO); k.s = r; k.at = now; k.seen = true; k.lost = false; k.sure = !(r.flags & T_BUSY) || r.flags & T_DONE; due[r.from] = now + 60000; if (asking == r.from) asking = 0;
    if (r.key && r.key < KEYS) { k.set[r.key] = r.value; k.has |= 1 << r.key; if (wantKey == r.key && wantUnit == r.from && sentKey && (r.value > wantValue - 2e-3f && r.value < wantValue + 2e-3f || since(now, wantSince, 1500))) wantKey = 0; }
    if ((phase == CALLING || phase == WORKING) && r.from == to && r.order == order) {
      if (phase == CALLING) { phase = WORKING; since_ = now; }
      if (r.flags & T_DONE) finish(now); else if (r.fault == F_BUTTON && fromPage) { note(3, now, F_BUTTON); phase = FAILED; since_ = now; }                 // somebody at the vise wants it open after all. It is on its way, and that is no trouble
      else if (r.fault) { faultDetail = r.detail; fail(r.fault, now, 2); }
    }
    if (r.fault == F_LET_GO) {                                                   // a part came loose while nothing was being ordered. Answer, and raise the alarm once
      if (phase == WAITING) { asking = r.from; askSince = now; }
      if (loose && !((phase == CALLING || phase == WORKING) && to == r.from)) { uint8_t t = to, a = act; to = r.from; act = DO_NOTHING; note(2, now, F_LET_GO); to = t; act = a; fault = F_LET_GO; faultUnit = r.from; faultDetail = 0; beep = true; }
    }
    if (r.button) {                                                              // somebody pressed the push button on a vise. It knows itself whether that means clamp or unclamp
      if (phase == WAITING && !in.go && in.manual && !wantKey && (r.button == DO_CLAMP || r.button == DO_LEARN || r.button == DO_BACK)) { fromPage = true; pageSeen = now; begin_(r.from, r.button, now); byButton = true; }
      else nodTo(r.from);                                                                       // not now. Any answer tells the vise that the box is here, so it will not act by itself
    }
  }

  void tick(uint32_t now, const MachineInputs &raw) {
    if (memcmp(&raw, &last, sizeof raw)) { last = raw; steady = now; } if (since(now, steady, 15)) {                              // ignore contact bounce
      in = last; ear.hear(in.zero, in.one, now); if (!primed && in.go) { to = 0; act = 0; fail(F_RESTARTED, now, 2); } primed = true;    // power came back while the machine was waiting : say so, and move nothing
    }
    switch (phase) {
      case WAITING:
        if (in.go && !seenGo) { seenGo = true; fromPage = byButton = false; uint8_t u, a, n = ear.value(); bool whole = ear.ready(), swapped = ear.swapped(); ear.clear(); lastNumber = whole ? n : -1;
          if (whole && n == 0) { to = 0; act = 0; phase = TESTING; since_ = now; note(0, now); }                                     // order 0 moves nothing. It only tries out the wiring
          else if (!whole || !decode(n, u, a) || !(inUse & 1 << u)) { to = 0; act = 0; fail(swapped ? F_SWAPPED : F_BAD_CODE, now, 2); }
          else if (a == DO_OPEN && u != GRIPPER && needOk && !in.okToOpen) { to = u; act = a; fail(F_NOT_OK, now, 2); }
          else begin_(u, a, now); }
        break;
      case TESTING: if (!in.go) phase = WAITING; else if (since(now, since_, 1000)) finish(now); break;
      case CALLING: if (lostGrip(now)) { fail(F_STOPPED, now, 3); break; } if (since(now, since_, 5000)) { unit[to].lost = true; fail(F_NO_ANSWER, now, 2); } break;
      case WORKING: if (lostGrip(now)) { fail(F_STOPPED, now, 3); break; } if (since(now, unit[to].at, 1500)) { unit[to].lost = true; fail(F_NO_ANSWER, now, 2); } else if (since(now, since_, 140000)) fail(F_SLOW, now, 2); break;                 // the unit gives up long before that
      case ANSWERED: if (since(now, since_, 2000)) out.mfin = false; if (!in.go) { out.mfin = false; phase = WAITING; } break;   // hold the finish signal until the machine lets go
      case FAILED: if (!in.go && (since(now, since_, 400) || !(unit[to].s.flags & T_BUSY))) phase = WAITING; break;
    }
    if (primed && !in.go && phase == WAITING) seenGo = false;                       // a go that was already on at start-up does not count
    // now and then ask every unit how it is. Right after start-up that also tells us which vise is clamped
    if (phase == WAITING && !wantKey) {
      if (!asking) for (uint8_t u = 1; u < UNITS; u++) if (inUse & 1 << u && (int32_t)(now - due[u]) >= 0) { asking = u; askSince = now; break; }
      if (asking && since(now, askSince, 1600)) { unit[asking].lost = true; due[asking] = now + 15000; asking = 0; }
    } else asking = 0;
    soon = 0; if (phase == WAITING && !in.go && !wantKey && ear.heard() >= 1 && ear.heard() <= 3) for (uint8_t n = 1; n < 8; n++) { uint8_t u, a; if (n >> (3 - ear.heard()) == ear.value() && decode(n, u, a) && inUse & 1 << u) soon |= 1 << u; }   // part of the number is already known : wake those units early
    if (wantKey && since(now, wantSince, 4000)) wantKey = 0;
    for (uint8_t u = 1; u < UNITS; u++) if (asking == 0 && unit[u].seen && !unit[u].lost && unit[u].has != ((1 << KEYS) - 2) && phase == WAITING) due[u] = now;   // keep asking until all its settings have come across
    out.vise1 = held(VISE1); out.vise2 = held(VISE2); out.part = held(GRIPPER); out.fault = fault != NO_FAULT; out.low = false; for (uint8_t u = 1; u < UNITS; u++) if (inUse & 1 << u && (unit[u].s.flags & T_LOW || unit[u].lost)) out.low = true;
  }
  // what to send now, if anything
  bool talk(Command &c, uint32_t now) {
    uint32_t gap = phase == WORKING ? 25 : 10; if (!since(now, sent, gap)) return false; memset(&c, 0, sizeof c); c.cell = cell;
    if (nod) { c.to = nod; nod = 0; }
    else if (phase == CALLING || phase == WORKING) { c.to = to; c.order = order; c.action = act; c.flags = C_KEEP | (fromPage ? C_MANUAL : 0); }
    else if (phase == FAILED && to && !since(now, since_, 400)) { c.to = to; c.order = order; c.action = act; }       // no KEEP : stop
    else if (wantKey) { c.to = wantUnit; c.key = wantKey; c.value = wantValue; sentKey = true; }
    else if (soon) { do next = next % (UNITS - 1) + 1; while (!(soon & 1 << next)); c.to = next; c.flags = C_SOON; } else if (asking) c.to = asking; else return false;
    Known &k = unit[c.to]; if (!k.asked || since(now, k.sent, 2000)) k.from = k.count + 1;
    k.asked = true; k.sent = now; c.ticket = k.ticket; c.count = ++k.count; sent = now; seal(c); return true;
  }

private:
  enum Phase : uint8_t { WAITING, TESTING, CALLING, WORKING, ANSWERED, FAILED } phase = WAITING; Ear ear; uint8_t next = 1;
  MachineInputs last = {}, in = {}; uint32_t steady = 0, since_ = 0, sent = 0, order = 0, next_ = 1, askSince = 0, wantSince = 0, due[UNITS]; uint8_t to = 0, act = 0, asking = 0, nod = 0, soon = 0, wantUnit = 0, wantKey = 0; float wantValue = 0; bool seenGo = true, primed = false, fromPage = false, byButton = false, sentKey = false;

  // is this an answer to something just asked? A recording is not, and neither is a unit that speaks first. Then find out where its counter stands and ask it, before believing any of it
  bool answers(Known &k, const Status &r, uint32_t now) {
    if (r.ticket == k.ticket && k.asked && !since(now, k.sent, 2000) && (int32_t)(r.count - k.from) >= 0 && (int32_t)(k.count - r.count) >= 0) return true;
    if (r.ticket != k.ticket) { if (k.seen && !since(now, k.at, 200)) return false; k.ticket = r.ticket; k.count = r.count; k.from = k.count + 1; }    // it has restarted, unless it answered properly a moment ago
    else if ((int32_t)(r.count - k.count) > 0) { k.count = r.count; k.from = k.count + 1; }                                                        // this box has restarted
    if (phase == WAITING && !wantKey) { asking = r.from; askSince = now; } else if (r.button) nodTo(r.from);
    return false;
  }
  void nodTo(uint8_t u) { if (u != to || phase != CALLING && phase != WORKING) nod = u; }       // never to the one that is moving for us : a message without KEEP would stop it
  bool held(uint8_t u) const { return inUse & 1 << u && unit[u].seen && unit[u].sure && unit[u].s.state == IS_CLAMPED && !((phase == CALLING || phase == WORKING) && to == u); }
  bool lostGrip(uint32_t now) const { return fromPage ? !in.manual || in.go || (!byButton && since(now, pageSeen, 1500)) : !in.go; }
  void note(uint8_t kind, uint32_t now, uint8_t f = NO_FAULT) { Event &e = log[logged++ % 24]; e.at = now; e.unit = to; e.action = act; e.fault = f; e.kind = kind; if (logged >= 240) logged -= 120; }
  void begin_(uint8_t u, uint8_t a, uint32_t now) { to = u; act = a; order = next_++; if (!next_) next_ = 1; phase = CALLING; unit[u].sure = false; since_ = now; byButton = false; fault = NO_FAULT; faultUnit = 0; faultDetail = 0; note(0, now); }
  void finish(uint32_t now) { note(1, now); since_ = now; if (fromPage) phase = WAITING; else { out.mfin = in.go; phase = ANSWERED; } }
  void fail(uint8_t f, uint32_t now, uint8_t kind) { fault = f; faultUnit = to; note(kind, now, f); phase = FAILED; since_ = now; beep = true; }
};
