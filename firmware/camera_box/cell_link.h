// cell_link.h : what the box at the Haas, the vises and the gripper say to each other by radio.
// The same file sits in all the program folders. If you change one copy, change the others.
#pragma once
#include <stdint.h>
#include <string.h>
#include "sign.h"

enum Unit : uint8_t { BOX = 0, VISE1 = 1, VISE2 = 2, GRIPPER = 3, UNITS = 4 };

enum Action : uint8_t {
  DO_NOTHING = 0,
  DO_CLAMP = 1,        // vise: close and tighten.  gripper: close on the part
  DO_OPEN = 2,         // vise: back off a set number of turns.  gripper: open to its set width
  DO_PARK = 3,         // gripper only: close to a width that fits the tool carousel
  DO_LEARN = 4,        // clamp, and remember this place as "the part is here"
  DO_HOME = 5,         // gripper only: close fully with no part, to find zero
  DO_JOG_CLOSE = 6,    // quarter turn at low torque
  DO_JOG_OPEN = 7,
  DO_BACK = 8          // vise only, what its push button does to unclamp: open. After a clamp that came to nothing, go back to where the jaws started
};

enum State : uint8_t { IS_UNKNOWN = 0, IS_CLAMPED = 1, IS_OPEN = 2, IS_PARKED = 3 };

enum Fault : uint8_t {
  NO_FAULT = 0,
  F_STOPPED, F_LOST_BOX, F_NO_JOINT, F_JOINT, F_SETUP, F_NO_PART, F_BLOCKED, F_STUCK, F_SLIPPED,
  F_SLOW, F_LOST_PLACE, F_BATTERY, F_HOT, F_WILD, F_REFUSED, F_RESTARTED,
  F_NO_ANSWER, F_BAD_CODE, F_NOT_OK, F_SWAPPED,
  F_NO_SENSE, F_SENSE_ON, F_LET_GO, F_PACK_OUT,
  F_BOX_STOP, F_HAAS_STOPPED, F_WENT_ON, F_NO_START, F_FINGER, F_LIGHT,        // only from the camera box
  F_BUTTON, F_TOO_WIDE,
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
    case F_LOST_PLACE: return "It does not know where the jaws are. Use Learn part for a vise, or Find zero for the gripper.";
    case F_BATTERY:    return "Battery too low to start.";
    case F_HOT:        return "Too hot. Let it cool down.";
    case F_WILD:       return "Moved or pushed harder than it was told to, so it shut off.";
    case F_REFUSED:    return "Not allowed right now.";
    case F_RESTARTED:  return "Restarted in the middle of a move. Check the part.";
    case F_NO_ANSWER:  return "No answer by radio. Check its battery and the antenna.";
    case F_BAD_CODE:   return "The order from the Haas did not come through whole. On a relay box, check the wires on inputs 2 and 3.";
    case F_NOT_OK:     return "Asked to open while the OK-to-open input is off.";
    case F_NO_SENSE:   return "The screw is tight, but the clamp sensor in the jaw does not feel a part.";
    case F_SENSE_ON:   return "The clamp sensor is on when it should be off. Open the vise. If it stays on, the pin is stuck.";
    case F_LET_GO:     return "The clamp sensor let go while the vise was clamped. Check the part.";
    case F_SWAPPED:    return "The wires on inputs 2 and 3 are swapped, or the M25 relay is stuck on.";
    case F_PACK_OUT:   return "Battery out. It is running on its 9 V backup and won't move until a pack is back in.";
    case F_BOX_STOP:     return "The STOP button on the camera box is pressed.";
    case F_HAAS_STOPPED: return "The Haas stopped waiting: RESET, E-STOP or an alarm.";
    case F_WENT_ON:      return "The Haas went on before the move was finished. Look at the part.";
    case F_NO_START:     return "The finger pressed CYCLE START three times and the Haas did not go on. Is the door closed?";
    case F_FINGER:       return "The finger does not answer. Check its cable.";
    case F_LIGHT:        return "The sensor for the light on the Haas does not answer. Check its cable.";
    case F_BUTTON:       return "Somebody pressed the button on the drive while the jaws were closing, so they opened again.";
    case F_TOO_WIDE:     return "The jaws met something wider than the largest part: a chip, a part that sits crooked, or another size.";
  }
  return "Unknown fault.";
}
inline const char *unitName(uint8_t u) { return u == VISE1 ? "Vise 1" : u == VISE2 ? "Vise 2" : u == GRIPPER ? "Gripper" : "Relay box"; }
inline const char *actionName(uint8_t a) {
  switch (a) { case DO_CLAMP: return "clamp"; case DO_OPEN: return "open"; case DO_PARK: return "park"; case DO_LEARN: return "learn part"; case DO_HOME: return "find zero"; case DO_JOG_CLOSE: return "jog closed"; case DO_JOG_OPEN: return "jog open"; case DO_BACK: return "open"; }
  return "nothing";
}

// ---------------------------------------------------------------- settings a unit keeps in its own memory
enum Key : uint8_t {
  KEY_NONE = 0,
  KEY_TORQUE,     // Nm at the screw
  KEY_OPEN,       // vise: turns to back off.  gripper: turns from fully closed to "open"
  KEY_WINDOW,     // vise: turns either side of the learned place that still count as the part.  gripper: meeting something further than this many turns from closed is not the part.  0 = do not check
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
const uint8_t LINK_VERSION = 5;          // boards with different numbers ignore each other, so load the same version on all of them
enum CommandFlags : uint8_t { C_KEEP = 1, C_MANUAL = 2, C_SOON = 4 };   // KEEP : the machine still wants this move. Without it the unit stops.  SOON : stay awake, an order is coming
enum StatusFlags : uint8_t { T_BUSY = 1, T_DONE = 2, T_LOW = 4, T_PLACE = 8, T_LEARNED = 16, T_SWITCH = 32, T_FELT = 128 };     // FELT : the clamp sensor feels a part

// Three things keep strangers out. Every message is signed with the key from config.h, on top of the radio's own encryption, because the radio chip also hands over
// messages that were never encrypted. A unit picks a new random 'ticket' each time it starts, and only obeys commands that carry it. And 'count' goes up with every
// command, so a command that somebody recorded and plays back later is an old number, and does nothing.
const unsigned TAG = 8;
#pragma pack(push, 1)
struct Command {               // box -> unit
  uint16_t magic; uint8_t version, cell, to, action, flags, key;
  uint32_t order;              // a new number for every new order. 0 = just asking how you are
  float value;                 // for a setting
  uint32_t ticket, count;
  uint8_t tag[TAG];
};
struct Status {                // unit -> box
  uint16_t magic; uint8_t version, cell, from, state, fault, flags;
  uint32_t order;              // the order this answers
  int16_t torque;              // 0.01 Nm, what the last clamp reached
  int16_t turns;               // 0.01 turn
  uint16_t battery;            // mV
  int8_t heat;                 // C, the hotter of the joint's two sensors
  uint8_t detail;              // the joint's own error number, if it gave one
  uint8_t key;                 // which setting 'value' is
  uint8_t button;              // somebody pressed the push button, and this is the move it asks for. 0 = nobody did
  float value;
  uint32_t cycles;
  uint32_t ticket, count;      // this unit's ticket, and the last count it obeyed
  uint8_t tag[TAG];
};
#pragma pack(pop)

inline Signer &linkKey() { static Signer s; return s; }                                  // linkStart() in radio.h gives it the key
template <class T> void seal(T &m) { m.magic = LINK_MAGIC; m.version = LINK_VERSION; linkKey().sign(&m, sizeof(T) - TAG, m.tag, TAG); }
template <class T> bool sound(const T &m, int len) { return len == (int)sizeof(T) && m.magic == LINK_MAGIC && m.version == LINK_VERSION && linkKey().good(&m, sizeof(T) - TAG, m.tag, TAG); }

// true once 'ms' have passed since 't', also when the clock rolls over after 49 days
inline bool since(uint32_t now, uint32_t t, uint32_t ms) { return (uint32_t)(now - t) >= ms; }
