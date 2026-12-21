// cell_link.h : what the relay box, the vises and the gripper say to each other by radio.
// The same file sits in both program folders. If you change one copy, change the other.
#pragma once
#include <stdint.h>
#include <string.h>

enum Unit : uint8_t { BOX = 0, VISE1 = 1, VISE2 = 2, GRIPPER = 3, UNITS = 4 };

enum Action : uint8_t {
  DO_NOTHING = 0,
  DO_CLAMP = 1,        // vise: close and tighten.  gripper: close on the part
  DO_OPEN = 2,         // vise: back off a set number of turns.  gripper: open to its set width
  DO_PARK = 3,         // gripper only: close to a width that fits the tool carousel
  DO_LEARN = 4,        // clamp, and remember this place as "the part is here"
  DO_HOME = 5,         // gripper only: close fully with no part, to find zero
  DO_JOG_CLOSE = 6,    // quarter turn at low torque
  DO_JOG_OPEN = 7
};

enum State : uint8_t { IS_UNKNOWN = 0, IS_CLAMPED = 1, IS_OPEN = 2, IS_PARKED = 3 };

enum Fault : uint8_t {
  NO_FAULT = 0,
  F_STOPPED, F_LOST_BOX, F_NO_JOINT, F_JOINT, F_SETUP, F_NO_PART, F_BLOCKED, F_STUCK, F_SLIPPED,
  F_SLOW, F_LOST_PLACE, F_BATTERY, F_HOT, F_WILD, F_REFUSED, F_RESTARTED,
  F_NO_ANSWER, F_BAD_CODE, F_NOT_OK, F_SWAPPED,
  F_NO_SENSE, F_SENSE_ON, F_LET_GO, F_PACK_OUT,
  FAULTS
};

inline const char *faultText(uint8_t f) {
  switch (f) {
    case NO_FAULT:           return "";
    case F_STOPPED:    return "Stopped before it finished.";
    case F_LOST_BOX:   return "Stopped, because the radio went quiet while it was moving.";
    case F_NO_JOINT:   return "The joint does not answer. Check its plug, the power switch and the CAN wires.";
    case F_JOINT:      return "The joint reported an error of its own.";
    case F_SETUP:      return "The joint would not take its settings.";
    case F_NO_PART:    return "No part found. The jaws went past the place where it should be.";
    case F_BLOCKED:    return "Stopped early. Something is in the way, or the torque is set too low to turn the screw.";
    case F_STUCK:      return "Could not break loose, or something is blocking the jaws.";
    case F_SLIPPED:    return "Got tight but would not hold.";
    case F_SLOW:       return "Took too long.";
    case F_LOST_PLACE: return "It does not know where the jaws are. Use Learn part (vise) or Find zero (gripper) on the phone page.";
    case F_BATTERY:    return "Battery too low to start.";
    case F_HOT:        return "Too hot. Let it cool down.";
    case F_WILD:       return "Moved or pushed harder than it was told to, so it shut off.";
    case F_REFUSED:    return "Not allowed right now.";
    case F_RESTARTED:  return "Restarted in the middle of a move. Check the part.";
    case F_NO_ANSWER:  return "No answer by radio. Check its battery and the antenna.";
    case F_BAD_CODE:   return "The order from the Haas did not come through whole. Check the wires on inputs 2 and 3.";
    case F_NOT_OK:     return "Asked to open while the OK-to-open input is off.";
    case F_NO_SENSE:   return "The screw is tight, but the clamp sensor in the jaw does not feel a part.";
    case F_SENSE_ON:   return "The clamp sensor is on when it should be off. Open the vise. If it stays on, the pin is stuck.";
    case F_LET_GO:     return "The clamp sensor let go while the vise was clamped. Check the part.";
    case F_SWAPPED:    return "The wires on inputs 2 and 3 are swapped, or the M25 relay is stuck on.";
    case F_PACK_OUT:   return "Battery out. It is running on its 9 V backup and won't move until a pack is back in.";
  }
  return "Unknown fault.";
}
inline const char *unitName(uint8_t u) { return u == VISE1 ? "Vise 1" : u == VISE2 ? "Vise 2" : u == GRIPPER ? "Gripper" : "Relay box"; }
inline const char *actionName(uint8_t a) {
  switch (a) { case DO_CLAMP: return "clamp"; case DO_OPEN: return "open"; case DO_PARK: return "park"; case DO_LEARN: return "learn part"; case DO_HOME: return "find zero"; case DO_JOG_CLOSE: return "jog closed"; case DO_JOG_OPEN: return "jog open"; }
  return "nothing";
}

// ---------------------------------------------------------------- settings a unit keeps in its own memory
enum Key : uint8_t {
  KEY_NONE = 0,
  KEY_TORQUE,     // Nm at the screw
  KEY_OPEN,       // vise: turns to back off.  gripper: turns from fully closed to "open"
  KEY_WINDOW,     // vise: turns either side of the learned place that still count as the part, 0 = do not check
  KEY_END,        // gripper: closer than this many turns from closed means it missed the part
  KEY_PARK,       // gripper: turns from fully closed when parked
  KEY_SCALE,      // real torque / torque the joint thinks it makes
  KEY_DRAG,       // Nm the joint uses up in its own gears
  KEY_DIRECTION,  // +1 or -1 : which way the joint closes the jaws
  KEY_FAST,       // rpm while the jaws are in the open
  KEY_SENSOR,     // vise: 1 = there is a clamp sensor in the moving jaw, 0 = there is not
  KEY_BASE,       // gripper: mm between the pads when fully closed. Only used to show inches on the phone page
  KEYS
};

// ---------------------------------------------------------------- messages. Both ends are ESP32, so the byte order matches
const uint16_t LINK_MAGIC = 0x5643;          // marks our own packets
const uint8_t LINK_VERSION = 3;          // boards with different numbers ignore each other, so load the same version on all of them
enum CommandFlags : uint8_t { C_KEEP = 1, C_MANUAL = 2, C_SOON = 4 };   // KEEP : the machine still wants this move. Without it the unit stops.  SOON : stay awake, an order is coming
enum StatusFlags : uint8_t { T_BUSY = 1, T_DONE = 2, T_LOW = 4, T_PLACE = 8, T_LEARNED = 16, T_SWITCH = 32, T_BUTTON = 64, T_FELT = 128 };     // FELT : the clamp sensor feels a part

#pragma pack(push, 1)
struct Command {               // relay box -> unit
  uint16_t magic; uint8_t version, cell, to, action, flags, key;
  uint32_t order;              // a new number for every new order. 0 = just asking how you are
  float value;                 // for a setting
  uint16_t check;
};
struct Status {                // unit -> relay box
  uint16_t magic; uint8_t version, cell, from, state, fault, flags;
  uint32_t order;              // the order this answers
  int16_t torque;              // 0.01 Nm, what the last clamp reached
  int16_t turns;               // 0.01 turn
  uint16_t battery;            // mV
  int8_t heat;                 // C, the hotter of the joint's two sensors
  uint8_t detail;              // the joint's own error number, if it gave one
  uint8_t key;                 // which setting 'value' is
  float value;
  uint32_t cycles;
  uint16_t check;
};
#pragma pack(pop)

inline uint16_t crc16(const void *p, unsigned n) {
  const uint8_t *b = (const uint8_t *)p; uint16_t c = 0xFFFF;
  while (n--) { c ^= (uint16_t)(*b++) << 8; for (int i = 0; i < 8; i++) c = c & 0x8000 ? (c << 1) ^ 0x1021 : c << 1; }
  return c;
}
template <class T> void seal(T &m) { m.magic = LINK_MAGIC; m.version = LINK_VERSION; m.check = crc16(&m, sizeof(T) - 2); }
template <class T> bool sound(const T &m, int len) { return len == (int)sizeof(T) && m.magic == LINK_MAGIC && m.version == LINK_VERSION && m.check == crc16(&m, sizeof(T) - 2); }

// true once 'ms' have passed since 't', also when the clock rolls over after 49 days
inline bool since(uint32_t now, uint32_t t, uint32_t ms) { return (uint32_t)(now - t) >= ms; }
