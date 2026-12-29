// motion.h : how a clamp, a release and a gripper move are done. Vises and gripper run the same code with different numbers.
//
// Turns are counted at the screw, closing is plus. Torque is in Nm at the screw.
// Nothing in this file touches a pin, so it can also be run against a simulated vise on a PC.
#pragma once
#include <math.h>
#include "cell_link.h"
#include "dm_joint.h"

const float TURN = 6.2831853f, FTLB = 1.3558179f, RPM = 0.10471976f;

#ifndef PRINTED_DRIVE
#define PRINTED_DRIVE 0            // 1 in drive.ino : a vise drive with a 3D printed housing, arms and hub. It sets 6 ft-lb at most, turns slowly, and never pulls harder than 10, not even to break the vise loose. 2 : the same out of PLA, which has to stay cooler
#endif
#ifndef BUILT_IN_VISE
#define BUILT_IN_VISE 0            // 1 in drive.ino : the vise that has this drive inside it, not a drive clamped onto a vise. Its motor sits at the back, its button closes the jaws only while it is held in, and it opens with 28 ft-lb at most, because the plate that holds the motor takes that push
#endif
#if PRINTED_DRIVE && BUILT_IN_VISE
#error "PRINTED_DRIVE and BUILT_IN_VISE are two different vises. Choose one"
#endif
const bool CAPPED = PRINTED_DRIVE || BUILT_IN_VISE;   // these never pull harder than topTorque, not even to slow down
const int TOO_HOT = PRINTED_DRIVE == 2 ? 43 : PRINTED_DRIVE ? 70 : 100;   // C, what the joint reports. PLA gives way under load from about 50, PETG gets soft at about 80

struct Saved {                   // survives a dead battery
  uint32_t layout;
  float turns, rest;             // where the screw is, and the joint's own angle there (rad, inside one turn)
  float clampAt, partAt;         // where it last got tight, and the learned place of the part. A gripper keeps the place where its pads met the part there
  float stiff;                   // Nm per rad while tightening, measured on the last clamps. 0 = not known yet
  float lead;                    // turns from where the clamp sensor trips to where the jaw meets the part, measured on the last clamps
  float idle;                    // Nm it takes just to turn the screw, measured when the part was learned
  uint8_t state, place, learned, moving;
  uint32_t cycles;
  float set[KEYS];
};
const uint32_t SAVED_LAYOUT = 0x56430007;

struct Limits {
  float topTorque;               // most the joint is ever asked for, when breaking loose
  float runTorque;               // most while the jaws are in the open
  float dampTop, boostTop;       // Nm per rad/s : damping inside the joint, and added by this code
  float seekTop;                 // rad/s, fastest it may meet a part
  float mass, hard;              // kg m2 turning with the output, and the stiffest clamp to expect (Nm per rad) until it has measured one
  float brake;                   // rad/s2 when slowing down for a stop
  float slowZone;                // turns before the part where it slows down
  float farSeek;                 // turns it may close when it has not learned a part
  float give;                    // turns it may still move after touching
  float rebound;                 // turns it may spring back once the joint lets go
  float still;                   // rad/s that counts as standing still
  float angleScale;              // rad, so the joint can report many turns
  float low, empty, sag;         // volts : warn, refuse to start, stop
};
const Limits VISE_LIMITS = {PRINTED_DRIVE ? 12.7f : BUILT_IN_VISE ? 38 : 75, PRINTED_DRIVE ? 12.7f : 25, 5.0f, 6.0f, 2.5f, 0.33f, 140, 40, 0.12f, 8, 1.0f, 0.08f, 0.08f, 120, 20.4f, 19.2f, 16.5f};
const Limits GRIP_LIMITS = {5, 1.2f, 0.10f, 0.05f, 10.0f, 0.003f, 1.0f, 300, 0.30f, 99, 3.0f, 0.30f, 0.30f, 120, 20.4f, 19.2f, 16.5f};
const float PACK_GONE = 13.0f;   // volts : below this a vise drive runs on its 9 V backup, so its pack is out (a 6S pack is never this low)

struct SetRange { float least, most, start; };
inline SetRange settingRange(bool grip, uint8_t key) {
  switch (key) {
    case KEY_TORQUE:    return grip ? SetRange{0.3f, 2.0f, 1.2f} : PRINTED_DRIVE ? SetRange{1.69f, 8.14f, 6.78f} : BUILT_IN_VISE ? SetRange{1.69f, 29.83f, 13.56f} : SetRange{1.69f, 41.0f, 13.56f};   // 15 in-lb to 30 ft-lb. A vise starts at 10 ft-lb, the gripper at about 106 lb a side. A printed drive goes to 6 and starts at 5, and the vise with the drive inside to 22, so there is enough left to open it again
    case KEY_OPEN:      return grip ? SetRange{0.5f, 6.7f, 3.6f} : SetRange{0.1f, 10.0f, BUILT_IN_VISE ? 1.2f : 2.0f};    // the vise with the drive inside starts at 1.2 turns, 0.15 in, for loading by hand. 2 turns is 1/4 in, what the pick-and-place G-code needs. The DX6's screw is 1"-8, so the jaw moves 1/8 in a turn. The gripper's 3.6 turns is 4.39 in, enough for a 4 in part
    case KEY_WINDOW:    return grip ? SetRange{0.0f, 6.7f, 2.56f} : SetRange{0.0f, 2.0f, 0.4f};         // a vise 0.05 in either way, the gripper 4.15 in
    case KEY_END:       return SetRange{0.0f, 6.5f, 1.2f};                                          // 3.84 in
    case KEY_PARK:      return SetRange{0.1f, 6.5f, 0.15f};
    case KEY_SCALE:     return SetRange{0.5f, 1.5f, 1.0f};
    case KEY_DRAG:      return SetRange{0.0f, 6.0f, 0.0f};
    case KEY_DIRECTION: return SetRange{-1.0f, 1.0f, !grip && BUILT_IN_VISE ? -1.0f : 1.0f};
    case KEY_FAST:      return grip ? SetRange{20, 180, 150} : PRINTED_DRIVE ? SetRange{5, 20, 15} : SetRange{5, 50, 46};   // slow, because the turning motor hits whatever is in the way with its whole weight
    case KEY_SENSOR:    return SetRange{0.0f, 1.0f, grip ? 0.0f : 1.0f};
    case KEY_BASE:      return SetRange{grip ? 1.6f : 0.0f, 150.0f, grip ? 90.5f : 0.0f};                        // 90.5 with the fingers on tooth 0, 3.175 less for each tooth in, 1.6 on tooth 28
  }
  return SetRange{0, 0, 0};
}

struct Board {                   // the jobs the hardware does for this code
  virtual void jointPower(bool on) = 0;
  virtual void canSend(const Frame &f) = 0;
  virtual bool canRead(Frame &f) = 0;
  virtual float battery() = 0;   // volts
  virtual void store(const Saved &s) = 0;
  virtual bool clampSensor() { return false; }                    // true while the part pushes the pin in
  virtual uint32_t random() = 0;                                   // real chance, for the ticket
};

class Motion {
public:
  Saved s; Limits lim; bool grip = false;
  uint8_t fault = NO_FAULT, detail = 0; bool done = false, switchStuck = false, felt = false;
  float turns = 0, speed = 0, pull = 0, reached = 0, volts = 24; int heat = 0;

  void begin(Board *board, const Saved *old, bool gripper) {
    b = board; grip = gripper; lim = gripper ? GRIP_LIMITS : VISE_LIMITS; volts = b->battery();
    if (old && old->layout == SAVED_LAYOUT) s = *old;
    else { memset(&s, 0, sizeof s); s.layout = SAVED_LAYOUT; for (int k = 1; k < KEYS; k++) s.set[k] = settingRange(grip, k).start; }
    if (s.moving) { wentIn = s.moving == 2; inFrom = s.turns; s.moving = 0; s.place = 0; s.state = IS_UNKNOWN; fault = F_RESTARTED; b->store(s); }   // power was lost in the middle of a move
    for (uint8_t k : {(uint8_t)KEY_TORQUE, (uint8_t)KEY_FAST}) { float most = settingRange(grip, k).most; if (s.set[k] > most) s.set[k] = most; }   // saved by a program that allowed more
    turns = s.turns;
  }
  bool busy() const { return phase != REST; }                       // the joint may still have power
  bool working() const { return phase != REST && phase != LETGO && phase != SHUT; }   // a move is under way and can still be stopped
  float setting(uint8_t k) const { return k < KEYS ? s.set[k] : 0; }
  bool change(uint8_t k, float x) {
    if (k == KEY_NONE || k >= KEYS || busy() || !(x == x)) return false;
    SetRange r = settingRange(grip, k); x = x < r.least ? r.least : x > r.most ? r.most : x; if (k == KEY_SENSOR) x = x < 0.5f ? 0 : 1; if (k == KEY_DIRECTION) { x = x < 0 ? -1 : 1; if (x != s.set[k]) { s.place = 0; s.learned = 0; } }
    if (x != s.set[k]) { s.set[k] = x; b->store(s); } return true;
  }

  bool fitted() const { return !grip && s.set[KEY_SENSOR] > 0.5f; }
  // the clamp sensor, read all the time. Returns true if it lets go while the vise should be holding a part
  bool sense(uint32_t now) {
    bool x = b->clampSensor(); if (x != feltRaw) { feltRaw = x; feltAt = now; } if (since(now, feltAt, 14)) felt = x;
    if (phase != REST || !fitted() || s.state != IS_CLAMPED || felt || !since(now, feltAt, 14)) return false;
    s.state = IS_UNKNOWN; fault = F_LET_GO; detail = 0; done = false; b->store(s); return true;
  }

  void start(uint8_t action, uint32_t now) {
    if (busy()) return;
    act = action; fault = NO_FAULT; detail = 0; done = false; volts = b->battery();
    bool opens = act == DO_OPEN || act == DO_PARK, known = s.place;
    if (act == DO_BACK && !grip && s.state == IS_OPEN) { done = true; return; }
    if ((act == DO_OPEN && s.state == IS_OPEN || act == DO_PARK && s.state == IS_PARKED) && known) { done = true; return; }   // already there. Never creep further out
    if (act == DO_PARK && (!grip || s.state == IS_CLAMPED) || act == DO_HOME && !grip || (act == DO_LEARN || act == DO_BACK) && grip) { fault = F_REFUSED; return; }
    if (opens && !known || grip && act == DO_CLAMP && !known || !grip && act == DO_CLAMP && s.set[KEY_WINDOW] > 0 && !(known && s.learned)) { fault = F_LOST_PLACE; return; }
    if (act == DO_CLAMP && fitted() && (felt || feltRaw && b->clampSensor()) && s.state != IS_CLAMPED) { fault = F_SENSE_ON; return; }      // it has to be off first, or it would prove nothing. Learning is done by a person who is looking
    if (!grip && volts < PACK_GONE) { fault = F_PACK_OUT; return; }       // swapping the pack : the 9 V cell only runs the controller
    if (volts < lim.empty) { fault = F_BATTERY; return; }
    before = s.state; moved = warm = cooling = false; haveAngle = false; asking = false; step = 0; tries = 0; begun = now; sagFor = wildFor = edgeFor = 0; pMaxAsked = false;
    s.moving = act == DO_CLAMP || act == DO_LEARN || act == DO_JOG_CLOSE ? 2 : 1; b->store(s); b->jointPower(true); go(WAKE, now); lastTick = now; lastNews = now;
  }
  void rest(uint32_t now) { if (warm && phase == REST && since(now, warmAt, 12000)) { warm = false; cooling = true; go(SHUT, now); } }      // nothing more to do : power off
  void look() { if (phase == REST) volts = b->battery(); }            // the battery, between moves
  bool isWarm() const { return warm; }
  float at() const { return grip && s.state == IS_CLAMPED ? s.partAt : turns; }      // what the phone page shows : where the jaws are, and while the gripper holds a part, how wide that is
  void stop(uint8_t why, uint32_t now) { if (working()) end(why, now); }

  // ---- the push button on a vise : one press clamps, the next unclamps
  uint8_t other() const { return s.state == IS_CLAMPED || s.state != IS_OPEN && wentIn ? DO_BACK : s.place && s.learned ? DO_CLAMP : DO_LEARN; }   // what a press asks for. After a clamp that came to nothing it takes the jaws back out
  bool caught() const { return !grip && !working() && wentIn && s.state == IS_UNKNOWN; }                    // the jaws closed and stopped before it was a clamp. They may be holding something they shouldn't
  // Pressed while the jaws are on their way in : they turn round at once, whoever sent them. That order has failed then, so 'done' stays off
  bool turnBack(uint32_t now) {
    if (grip || !working() || act != DO_CLAMP && act != DO_LEARN && act != DO_JOG_CLOSE) return false;
    if (!moved) { end(F_BUTTON, now); return true; }                 // it had not begun to turn
    float most = act == DO_JOG_CLOSE ? from - 0.25f : from; act = DO_BACK; fault = F_BUTTON; want = fminf(wayOut(), most); from = turns; begun = now; go(turns <= want + 0.1f ? RUN : BREAK, now); return true;
  }

  void tick(uint32_t now) {        // every 2 ms while busy
    if (phase == REST) return;
    dt = (now - lastTick) * 0.001f; if (dt > 0.02f) dt = 0.02f; lastTick = now;
    volts = b->battery(); Frame f; while (b->canRead(f)) hear(f, now);
    if (!guards(now)) return;
    switch (phase) {
      case WAKE:                   // ask until the joint's electronics have started
        if (answered) { answered = false; go(READY, now); break; }
        if (!asking || since(now, asked, 20)) ask(R_MODE, now);
        if (since(now, t0, 4000)) end(F_NO_JOINT, now);
        break;
      case READY: ready(now); break;
      case ENABLE:
        b->canSend(joint.special(JOINT_ON));
        if (fresh && news.status == 1) { arrive(); moved = true; s.state = IS_UNKNOWN; launch(now); }
        else if (since(now, t0, 400)) { if (fresh && news.status >= 8) { detail = news.status; end(F_JOINT, now); } else end(F_SETUP, now); }
        break;
      case APPROACH: approach(now); break;
      case BACKOFF:                // it met the part early, at speed. Back off a little and touch again slowly, the way a probe does
        ramp = fminf(1, ramp + dt / 0.2f); push(-lim.seekTop, 0.5f * goal() + (pry(now) - 0.5f * goal()) * ramp, true);
        if (turns < touchAt - 0.10f) { gentle = true; crawling = false; go(APPROACH, now); } else if (since(now, t0, 2500)) end(F_STUCK, now);
        break;
      case SQUEEZE: squeeze(now); break;
      case HOLD:
        push(seek(), goal(), true); sum += pull; n++;
        if (since(now, t0, 50)) {
          float p = sum / n, d = (turns - lowAt) * TURN; reached = toReal(p); heldAt = turns;
          metAt = met(lowAt) - (sawIdle && p > lowPull + 0.05f && lowPull > idle ? (lowPull - idle) * (turns - lowAt) / (p - lowPull) : 0);   // back along the slope to where there was no push yet
          if (d > 1e-4f && p > lowPull) { float k = (p - lowPull) / d, top = 2 * lim.hard, least = 0.05f * lim.hard; k = k > top ? top : k < least ? least : k; s.stiff = s.stiff > 0 ? 0.7f * s.stiff + 0.3f * k : k; }
          go(RELAX, now);
        }
        break;
      case RELAX: {                // let go slowly, then see whether the screw holds by itself
        float k = 1 - (now - t0) / 40.0f; if (k > 0) push(seek(), goal() * k, true); else b->canSend(joint.push(0, lim.dampTop * 0.1f, 0));
        if (since(now, t0, 120)) {
          if (heldAt - turns > lim.rebound) { end(F_SLIPPED, now); break; }
          if (missed(metAt)) { end(F_NO_PART, now); break; } if (tooWide(metAt)) { end(F_TOO_WIDE, now); break; } if (grip) s.partAt = metAt;
          s.clampAt = turns; if (fitted() && !felt) { end(F_NO_SENSE, now); break; }                  // tight, but not on a part
          if (act == DO_LEARN || !s.learned) { s.partAt = turns; s.learned = 1; } s.place = 1; s.state = IS_CLAMPED; s.cycles++; wentIn = false; done = true; go(LETGO, now);
        }
        break; }
      case BREAK: {                // a tight screw needs more to open than it took to close
        ramp = fminf(1, ramp + dt / 0.25f); push(-lim.seekTop, 0.5f * goal() + (pry(now) - 0.5f * goal()) * ramp, true);
        if (turns > from) from = turns;              // told to turn round while it was still closing : it rolls on a little first. That is not stuck
        { float back = from - turns; if (back > 0.06f && -pull < 0.4f * lim.runTorque || turns < want + 0.1f) go(RUN, now); else if (back < 0.02f * (now - t0) / 700.0f - 0.02f || since(now, t0, 6000)) end(F_STUCK, now); }
        break; }
      case RUN: run(now); break;
      case SETTLE:
        brake();
        if (since(now, t0, 40) && stopped(now) || since(now, t0, 600)) {
          bool out = act == DO_OPEN || act == DO_BACK; if (out && fitted() && felt) { end(F_SENSE_ON, now); break; }                     // the screw turned back, but the part is still held
          if (out) s.state = IS_OPEN; else if (act == DO_PARK || act == DO_HOME) s.state = IS_PARKED;
          if (act != DO_JOG_CLOSE) wentIn = false; done = fault != F_BUTTON; go(LETGO, now);
        }
        break;
      case LETGO:                  // stop it turning, switch the joint off, note where it came to rest
        if (step == 0) { brake(); if (done ? since(now, t0, 10) : since(now, t0, 40) && stopped(now) || since(now, t0, 400)) { step = 1; t0 = now; } }
        else { b->canSend(joint.special(JOINT_OFF)); if (since(now, t0, 16)) { s.turns = turns; s.rest = wrap(lastAngle); go(SHUT, now); } }
        break;
      case SHUT:                   // power off, then make sure it really is off
        if (step == 0 && grip && done && moved && !cooling) { s.moving = 0; b->store(s); warm = true; warmAt = now; phase = REST; break; }    // the gripper gets several orders in a row. Leave its joint powered, but limp, for a while
        if (step == 0) { if (!moved) s.state = before; s.moving = 0; b->store(s); b->jointPower(false); step = 1; answered = asking = false; }
        else if (step == 1 && since(now, t0, 220)) { ask(R_MODE, now); step = 2; }
        else if (step == 2 && since(now, t0, 240)) { switchStuck = answered; phase = REST; }
        break;
      default: break;
    }
  }

private:
  enum Phase : uint8_t { REST, WAKE, READY, ENABLE, APPROACH, BACKOFF, SQUEEZE, HOLD, RELAX, BREAK, RUN, SETTLE, LETGO, SHUT };
  Board *b = nullptr; Joint joint; Phase phase = REST; uint8_t act = 0, before = 0, step = 0, tries = 0, askedReg = 0; JointNews news;
  bool warm = false, cooling = false; uint32_t warmAt = 0; bool tripped = false, sawOff = false, sawIdle = false, crawling = false, pinWas = false; uint8_t pinFor = 0; float pinAt = 0; float calm = 0, swift = 0, hold = 0, idle = 0, tripAt = 0, touchPull = 0, steadyFor = 0, pace = 1;
  bool wentIn = false; float inFrom = 0;                                              // wentIn : the last move closed the jaws, or tried to, and did not end in a clamp. inFrom : where they came from
  bool feltRaw = false; uint32_t feltAt = 0; bool moved = false, gentle = false, haveAngle = false, asking = false, answered = false, fresh = false, pMaxAsked = false; Frame answer;
  uint32_t restAt = 0, fullAt = 0, t0 = 0, begun = 0, lastTick = 0, lastNews = 0, asked = 0, n = 0;
  float metAt = 0, dt = 0, lastAngle = 0, unrolled = 0, firstAngle = 0, base = 0, ramp = 0, sum = 0, heldAt = 0, touchAt = 0, lowAt = 0, lowPull = 0, from = 0, want = 0, slowFor = 0, slowSpeed = 0, looseFor = 0, stillFor = 0, sagFor = 0, wildFor = 0, edgeFor = 0, capNow = 0;

  static float wrap(float a) { a = fmodf(a, TURN); return a > TURN / 2 ? a - TURN : a < -TURN / 2 ? a + TURN : a; }
  float dir() const { return s.set[KEY_DIRECTION] < 0 ? -1.0f : 1.0f; }
  float toJoint(float real) const { return real / s.set[KEY_SCALE] + s.set[KEY_DRAG]; }
  float toReal(float j) const { float x = (j - s.set[KEY_DRAG]) * s.set[KEY_SCALE]; return x < 0 ? 0 : x; }
  float drift() const { if (grip || act == DO_LEARN || s.idle <= 0 || !sawIdle) return 0; float d = idle - s.idle, top = fmaxf(0.3f, 0.5f * s.idle); return d > top ? top : d < -top ? -top : d; }   // the screw turns harder or easier than when it was learned : add that to the push
  float goal() const { float g = act == DO_HOME ? 0.35f * lim.runTorque : toJoint(s.set[KEY_TORQUE]) + drift(); return g < lim.topTorque ? g : lim.topTorque; }
  float loosen() const { float t = 1.6f * goal() + 0.12f * lim.topTorque; return t < lim.topTorque ? t : lim.topTorque; }
  float pry(uint32_t now) const { float h = (now - t0) / 500.0f - 1; return loosen() + (h < 0 ? 0 : h > 1 ? 1 : h) * (lim.topTorque - loosen()); }   // if it does not come loose, pull harder. It may have been tightened at a higher setting
  float seek() const { float v = 0.5f * goal() / sqrtf(lim.mass * (s.stiff > 0 ? s.stiff : lim.hard)); return v > lim.seekTop ? lim.seekTop : v < 0.12f * lim.seekTop ? 0.12f * lim.seekTop : v; }   // a light clamp has to meet the part gently
  float creep() const { float v = 0.18f * goal() / sqrtf(lim.mass * (s.stiff > 0 ? s.stiff : lim.hard)); return v > lim.seekTop ? lim.seekTop : v < 0.05f ? 0.05f : v; }   // slow enough that the turning weight cannot push past the set torque
  float lead() const { return s.lead > 0 ? s.lead : 0.10f; }   // how early the pin trips, a guess until it has been measured
  float fast() const { float v = s.set[KEY_FAST] * RPM, m = 5 * seek(); return v < m ? v : m; }
  float window() const { return s.set[KEY_WINDOW]; }
  bool jogs() const { return act == DO_JOG_CLOSE || act == DO_JOG_OPEN; }
  bool checks() const { return !grip && act == DO_CLAMP && window() > 0 && s.learned && s.place; }
  // a gripper : where the pads met something, without the give of the fingers. Between the smallest and the largest part it counts as the part
  float met(float at) const { return before == IS_CLAMPED && !sawIdle ? at + s.partAt - s.clampAt : at; }             // it was holding something already : count from there
  bool missed(float at) const { return grip && act == DO_CLAMP && at > -s.set[KEY_END]; }
  bool tooWide(float at) const { return grip && act == DO_CLAMP && window() > 0 && at < -window(); }
  // how far the button's 'unclamp' goes : the set opening, and after a clamp that came to nothing at least back to where the jaws started. Never inward
  float wayOut() const { float x = s.place ? fminf(turns, s.clampAt - s.set[KEY_OPEN]) : turns - s.set[KEY_OPEN]; return wentIn ? fminf(x, inFrom) : x; }
  float farthest() const { return act == DO_HOME ? 1e9f : grip ? 1 - s.set[KEY_END] : checks() ? s.partAt + window() : from + lim.farSeek; }

  void go(Phase p, uint32_t now) { phase = p; t0 = now; step = 0; restAt = 0; slowFor = looseFor = stillFor = 0; if (p == SQUEEZE || p == BREAK || p == BACKOFF) ramp = 0; if (p == HOLD) { sum = 0; n = 0; } }
  void end(uint8_t why, uint32_t now) { fault = why; go(moved ? LETGO : SHUT, now); }
  void cut(uint8_t why, uint32_t now) { fault = why; if (moved) { s.turns = turns; s.rest = wrap(lastAngle); } go(SHUT, now); }   // the joint is past talking to

  // speed and 'most' are plus when closing. At a standstill the joint makes 'most', never more
  void push(float v, float most, bool boost) {
    float a = fabsf(v), damp = (boost ? 0.6f : 1.0f) * most / (a > 1e-3f ? a : 1e-3f); if (damp > lim.dampTop) damp = lim.dampTop;
    float ff = 0; if (boost) { ff = most - damp * a; float span = ff / lim.boostTop; if (span < a) span = a; float k = 1 - fabsf(speed) / span; ff *= k < 0 ? 0 : k; }
    float gap = fabsf(v - speed), room = 0.9f * lim.topTorque - ff; if (CAPPED && damp * gap > room) damp = room / gap;              // going much faster than wanted : it slows down without pulling harder than it may
    capNow = most; float w = dir(); b->canSend(joint.push(w * v, damp, w * (v < 0 ? -ff : ff)));
  }
  void brake() {                   // stop turning, firmly
    float f = -lim.boostTop * speed, top = 0.5f * lim.topTorque; f = f > top ? top : f < -top ? -top : f; capNow = lim.topTorque; float a = fabsf(speed), damp = lim.dampTop; if (CAPPED && damp * a > 0.9f * top) damp = 0.9f * top / a; b->canSend(joint.push(0, damp, dir() * f));
  }
  bool stopped(uint32_t now) { if (fabsf(speed) < 1.5f * lim.still) { if (!restAt) restAt = now | 1; } else restAt = 0; return restAt && since(now, restAt, 20); }        // really standing still, or the turn count it saves would be wrong
  void ask(uint8_t reg, uint32_t now) { b->canSend(joint.ask(reg)); asking = true; answered = false; askedReg = reg; asked = now; }

  void hear(const Frame &f, uint32_t now) {
    if (asking && joint.isAnswer(f, askedReg)) { answer = f; answered = true; asking = false; return; }
    JointNews x; if (phase < ENABLE || phase == SHUT || !joint.isNews(f, x)) return;
    news = x; fresh = true; lastNews = now; heat = x.heat; speed = dir() * x.speed; pull = dir() * x.torque;
    if (!haveAngle || !moved) { firstAngle = unrolled = lastAngle = x.angle; haveAngle = true; return; }   // not under way yet : 'base' still belongs to the last move
    float d = x.angle - lastAngle; if (d > joint.pMax) d -= 2 * joint.pMax; else if (d < -joint.pMax) d += 2 * joint.pMax;
    unrolled += d; lastAngle = x.angle; turns = base + dir() * (unrolled - firstAngle) / TURN;
    edgeFor = x.edge && fabsf(x.speed) > 0.3f ? edgeFor + 1 : 0;
  }
  // first angle after power came on : does it match where we left the screw?
  void arrive() {
    float d = wrap(lastAngle - s.rest); if (!s.place || fabsf(d) > 0.21f) { s.place = 0; s.learned = grip ? s.learned : 0; } if (fabsf(d) > 0.21f) wentIn = false;      // somebody turned the screw by hand
    base = turns = s.turns + dir() * d / TURN; firstAngle = unrolled = lastAngle;
  }
  bool guards(uint32_t now) {
    sagFor = volts < lim.sag && phase != SHUT ? sagFor + dt : 0; if (sagFor > 0.06f && working()) { end(!grip && volts < PACK_GONE ? F_PACK_OUT : F_BATTERY, now); return true; }
    if (phase < APPROACH || phase == SHUT || phase == LETGO) return true;
    if (since(now, lastNews, 40)) { cut(F_NO_JOINT, now); s.place = 0; return false; }
    if (news.status != 1) { detail = news.status; cut(F_JOINT, now); return false; }
    if (heat > TOO_HOT) { end(F_HOT, now); return false; }
    if (edgeFor > 6) { end(F_LOST_PLACE, now); s.place = 0; return false; }
    bool wild = fabsf(speed) > 1.5f * fmaxf(s.set[KEY_FAST] * RPM, lim.seekTop) + 0.5f * lim.seekTop || fabsf(pull) > 1.4f * capNow + 0.1f * lim.topTorque;
    wildFor = wild ? wildFor + dt : 0; if (wildFor > 0.05f) { end(F_WILD, now); return false; }
    if (since(now, begun, PRINTED_DRIVE ? 130000 : act == DO_LEARN || act == DO_HOME || act == DO_BACK ? 100000 : 30000)) { end(F_SLOW, now); return false; }
    return true;
  }

  void ready(uint32_t now) {       // read the joint's scales and arm its own safety timer. These go in its working memory, not its flash
    static const uint8_t regs[5] = {R_MODE, R_TIMEOUT, R_PMAX, R_VMAX, R_TMAX}; uint8_t r = regs[step];
    if (answered) {
      bool good = true; answered = false;
      if (r == R_MODE) good = Joint::asInt(answer) == 1;                             // 1 = the mode that takes speed, damping and push
      else if (r == R_TIMEOUT) good = Joint::asInt(answer) == 800;                   // 800 x 50 us : the joint shuts off by itself after 40 ms of silence
      else { float x = Joint::asFloat(answer); if (!(x > 0.5f && x < 10000)) good = false; else if (r == R_PMAX) { joint.pMax = x; good = tries > 2 || fabsf(x - lim.angleScale) < 0.5f; } else if (r == R_VMAX) joint.vMax = x; else joint.tMax = x; }
      if (good) { tries = 0; if (++step == 5) { b->canSend(joint.special(JOINT_CLEAR)); fresh = false; lastNews = now; go(ENABLE, now); } return; }
      if (++tries > 6) { end(F_SETUP, now); return; }
      if (r == R_MODE) b->canSend(joint.writeInt(r, 1)); else if (r == R_TIMEOUT) b->canSend(joint.writeInt(r, 800)); else if (r == R_PMAX) b->canSend(joint.write(r, lim.angleScale));
      asking = false; asked = now; return;                                           // ask again on the next round
    }
    if (!asking && since(now, asked, 4) || asking && since(now, asked, 15)) { if (asking && ++tries > 10) { end(F_NO_JOINT, now); return; } ask(r, now); }
  }

  void launch(uint32_t now) {
    from = lowAt = turns; lowPull = 0; lastNews = now; gentle = false; tripped = sawOff = sawIdle = crawling = pinWas = false; pinFor = 0; steadyFor = 0; idle = s.idle > 0 ? s.idle : s.set[KEY_DRAG] + 0.5f; hold = 0.7f * idle; calm = swift = 0;
    if ((act == DO_OPEN || act == DO_PARK || act == DO_CLAMP && (grip || s.set[KEY_WINDOW] > 0)) && !s.place) { end(F_LOST_PLACE, now); return; }
    if (act == DO_CLAMP || act == DO_LEARN || act == DO_JOG_CLOSE) { inFrom = wentIn ? fminf(inFrom, turns) : turns; wentIn = true; }
    switch (act) {
      case DO_CLAMP: case DO_LEARN: case DO_HOME:
        if (act == DO_LEARN && fitted() && felt) { tripped = true; tripAt = touchAt = turns; go(BACKOFF, now); }      // already on the part, and nobody knows how tight. Loosen it first
        else go(APPROACH, now);
        break;
      case DO_OPEN: want = grip ? -s.set[KEY_OPEN] : s.clampAt - s.set[KEY_OPEN]; go(before == IS_OPEN || before == IS_PARKED || turns <= want + 0.1f ? RUN : BREAK, now); break;
      case DO_BACK: want = wayOut(); go(turns <= want + 0.1f ? RUN : BREAK, now); break;
      case DO_PARK: want = -s.set[KEY_PARK]; go(RUN, now); break;
      case DO_JOG_CLOSE: want = turns + 0.25f; go(RUN, now); break;
      case DO_JOG_OPEN: want = turns - 0.25f; go(before == IS_OPEN || before == IS_PARKED ? RUN : BREAK, now); break;
      default: end(F_REFUSED, now);
    }
  }
  // close until the jaws meet something. The clamp sensor's pin stands out past the jaw, so it feels the part first. From there it creeps
  void feel(uint32_t now) {
    float most = fminf(fmaxf(0.9f * goal(), idle + fmaxf(1.2f, 0.6f * idle)), lim.runTorque), slow = fminf(lim.brake, (0.35f * most + 0.5f * idle) / lim.mass), sk = creep(), near = 0.03f, left;   // the screw's own friction helps it stop
    bool x = b->clampSensor(); if (x != pinWas) { pinWas = x; pinFor = 0; pinAt = turns; } if (pinFor < 3) pinFor++;      // three readings in a row, so a spike from the motor doesn't count
    if (pinFor >= 3 && !tripped) { if (x) { tripped = true; tripAt = pinAt; } else sawOff = true; }
    if (gentle) left = 0; else if (tripped) left = sawOff ? tripAt + lead() - near - turns : 0; else left = 0.7f * fmaxf(lead() - near, 0.03f);                // until the pin trips, only as fast as it could still stop in time
    float v = left > 0 ? fminf(s.set[KEY_FAST] * RPM, sqrtf(sk * sk + 2 * slow * left * TURN)) : sk, miss = v - speed;
    // hold the speed against the screw's friction : 'hold' is the push it takes to keep turning, trimmed all the time
    float room = most - hold; if (room < 0.1f * most) { hold = 0.9f * most; room = 0.1f * most; } float damp = room / v; if (damp > lim.dampTop || speed > 1.03f * v) damp = lim.dampTop;      // going too fast : brake with all it has
    float soft = fminf(room / v, lim.dampTop), gain = soft * soft / (2.6f * lim.mass); if (gain > 30) gain = 30; if (left <= 0 && !crawling) { crawling = true; hold = idle; } if (crawling && speed < 1.6f * v || !tripped && (fabsf(miss) < 0.3f * v || since(now, t0, 400) && speed < 0.5f * v)) hold += miss * gain * dt; if (hold < 0) hold = 0;
    float spare = 0.9f * lim.topTorque - hold; if (CAPPED && damp * fabsf(miss) > spare) damp = spare / fabsf(miss);
    capNow = most; float w = dir(); b->canSend(joint.push(w * v, damp, w * hold));
    calm += (speed - calm) * fminf(1, dt / 0.05f); swift = fmaxf(speed, swift * (1 - fminf(1, dt / 0.08f))); bool clear = !tripped || sawOff && crawling && turns < tripAt + 0.6f * lead();          // not touching anything yet
    steadyFor = clear && speed > 0.4f * v && fabsf(speed - calm) / 0.05f * lim.mass < 0.25f ? steadyFor + dt : 0;
    if (steadyFor > 0.06f) { idle = sawIdle ? idle + (pull - idle) * fminf(1, dt / 0.1f) : pull; sawIdle = true; if (idle < 0) idle = 0; }                  // what it takes just to turn
    if (pull < idle + 0.15f * goal()) { lowAt = turns; lowPull = pull > 0 ? pull : 0; }
    if (turns > farthest()) { end(F_NO_PART, now); return; }
    bool slowed = since(now, t0, 120) && speed < 0.35f * v, pushed = pull - idle > fmaxf(0.25f, 0.12f * goal()) + (sawOff && turns < tripAt + 0.6f * lead() ? 0.5f * idle : 0) && speed < 0.6f * v;   // too early to be the part : more likely the screw sticking
    if (left > 0 && slowed && (slowFor == 0 || speed > slowSpeed + 0.01f * v)) { slowFor = 0; slowSpeed = speed; }           // still speeding up is not the same as held up
    slowFor = (left > 0 ? slowed && (tripped || pull > 0.85f * most) : pushed) ? slowFor + dt : 0;
    if (slowFor > (left <= 0 ? 0.02f : tripped ? 0.035f : 0.06f)) {
      touchAt = turns; touchPull = pull > idle ? pull : idle;
      if (!tripped) end(F_NO_SENSE, now);                                              // it met something, and the pin did not feel it : not the part
      else if (checks() && turns < s.partAt - window()) end(F_BLOCKED, now);
      else if (left > 0 || !gentle && swift > 2.2f * sk) go(BACKOFF, now);             // the pin tripped closer to the part than expected, so they met at speed. Back off, then creep and measure it
      else { if (sawOff) { float d = lowAt - tripAt; if (d > 0.01f && d < 0.8f) s.lead = s.lead > 0 ? 0.7f * s.lead + 0.3f * d : d; } if (act == DO_LEARN && sawIdle) s.idle = idle; go(SQUEEZE, now); }
    }
    if (since(now, t0, act == DO_LEARN ? 90000 : 22000)) end(F_SLOW, now);
  }
  // the same without the sensor : slow before the place where the part should be
  void approach(uint32_t now) {
    if (fitted()) { feel(now); return; }
    float most = fminf(0.9f * goal(), lim.runTorque), slow = fminf(lim.brake, 0.4f * most / lim.mass);       // a light clamp cannot brake as hard either
    float sk = seek(), v = sk; if (checks() && !gentle) { float left = s.partAt - lim.slowZone - turns; if (left > 0) v = fminf(fast(), sqrtf(sk * sk + 2 * slow * left * TURN)); }
    push(v, most, false);
    if (grip) {                    // what it takes just to turn, measured while the speed doesn't change
      calm += (speed - calm) * fminf(1, dt / 0.05f); steadyFor = since(now, t0, 120) && speed > (sawIdle ? 0.9f * pace : 0.12f) * v && fabsf(speed - calm) < 0.04f * v ? steadyFor + dt : 0;
      if (steadyFor > 0.04f) { idle = sawIdle ? idle + (pull - idle) * fminf(1, dt / 0.06f) : pull; pace = speed / v; sawIdle = true; }
    }
    if (pull < (grip && sawIdle ? idle + 0.2f * (goal() - idle) : 0.3f * goal())) { lowAt = turns; lowPull = pull > 0 ? pull : 0; }
    if (turns > farthest() || missed(met(lowAt))) { end(F_NO_PART, now); return; }
    if (since(now, t0, 120) && speed < 0.35f * v && (!grip || pull > 0.85f * most || speed < 0.12f * v)) {      // slow, and not just because it is still speeding up. A light grip may only creep, that's no touch yet
      if (slowFor == 0 || speed > slowSpeed + 0.04f * v) { slowFor = 0; slowSpeed = speed; } slowFor += dt;
      if (slowFor > 0.035f) { touchAt = turns; if (checks() && turns < s.partAt - window()) end(F_BLOCKED, now); else if (tooWide(met(lowAt))) end(F_TOO_WIDE, now); else go(!gentle && (v > 1.3f * sk || before == IS_UNKNOWN && act != DO_HOME) ? BACKOFF : SQUEEZE, now); }   // after an interrupted move nobody knows how tight it is, so loosen first
    } else slowFor = 0;
    if (since(now, t0, PRINTED_DRIVE ? 120000 : act == DO_LEARN || act == DO_HOME ? 90000 : 22000)) end(F_SLOW, now);   // learning a light clamp is slow on purpose
  }
  void squeeze(uint32_t now) {
    if (fitted()) {                // build the push up no faster than the jaws can follow
      float k = s.stiff > 0 ? s.stiff : lim.hard, time = fmaxf(0.22f, (goal() - touchPull) / (k * 0.35f * seek())); ramp = fminf(1, ramp + dt / fminf(time, 1.5f)); push(creep(), touchPull + (goal() - touchPull) * ramp, true);
    } else { ramp = fminf(1, ramp + dt / 0.22f); float start = fminf(0.9f * goal(), lim.runTorque); push(seek(), start + (goal() - start) * ramp, true); }
    if (turns > farthest()) { end(F_NO_PART, now); return; }
    if (turns - touchAt > lim.give) { end(F_SLIPPED, now); return; }
    looseFor = speed > 0.6f * seek() || fitted() && turns > touchAt + 0.02f && pull < idle + 0.3f * (goal() - idle) ? looseFor + dt : 0; if (looseFor > 0.05f) { go(APPROACH, now); return; }   // only a tight spot in the screw
    if (ramp < 1) fullAt = now; float near = since(now, fullAt, 700) ? 0.88f : 0.97f;                         // wait a moment for the last few percent
    stillFor = ramp >= 1 && fabsf(speed) < lim.still && pull > near * goal() ? stillFor + dt : 0;
    if (stillFor > 0.06f) { if (act == DO_HOME) { base -= turns; s.partAt = s.clampAt = turns = 0; s.place = s.learned = 1; want = -s.set[KEY_PARK]; from = 0; go(RUN, now); } else go(HOLD, now); return; }
    if (since(now, t0, 4000)) end(F_SLOW, now);
  }
  void run(uint32_t now) {         // to a set place, slowing down in time
    float left = want - turns, side = left < 0 ? -1.0f : 1.0f, v = fminf(jogs() ? lim.seekTop * 0.5f : s.set[KEY_FAST] * RPM, sqrtf(2 * fminf(lim.brake, grip ? 300.0f : 18.0f) * fabsf(left) * TURN)); if (v < 0.2f * lim.seekTop) v = 0.2f * lim.seekTop;
    if (fabsf(left) < 0.008f || (from < want) != (turns < want)) { go(SETTLE, now); return; }
    push(side * v, jogs() ? 0.4f * lim.runTorque : lim.runTorque, false);
    slowFor = since(now, t0, 150) && fabsf(speed) < 0.2f * v ? slowFor + dt : 0;
    if (slowFor > 0.2f) { if (jogs()) go(SETTLE, now); else end(F_STUCK, now); return; }
    if (since(now, t0, 15000 + (uint32_t)(120000 * fabsf(want - from) / s.set[KEY_FAST]))) end(F_SLOW, now);
  }
};
