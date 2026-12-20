// dm_joint.h : the DAMIAO joint's CAN messages. 1 Mbit/s, 11-bit numbers, 8 bytes.
// Every control message holds a speed, a damping and a push. The joint itself then makes
//     torque = damping x (speed wanted - speed now) + push
// so the most it can do at a standstill is  damping x speed + push , even if this controller freezes.
#pragma once
#include <stdint.h>
#include <string.h>

struct Frame { uint32_t id; uint8_t len; uint8_t d[8]; };

enum JointRegister : uint8_t { R_TIMEOUT = 9, R_MODE = 10, R_PMAX = 21, R_VMAX = 22, R_TMAX = 23 };
const uint8_t JOINT_ON = 0xFC, JOINT_OFF = 0xFD, JOINT_CLEAR = 0xFB;
const float KP_TOP = 500.0f, KD_TOP = 5.0f;

struct JointNews { uint8_t status; float angle, speed, torque; int heat; bool edge; };   // angle in rad, speed in rad/s, torque in Nm, all at the output

class Joint {
public:
  uint16_t id = 1;                                    // the joint's CAN number, 1 from the factory
  float pMax = 12.5f, vMax = 30.0f, tMax = 100.0f;    // the scales of its messages. Read from the joint at every start, never assumed

  static uint32_t pack(float x, float top, int bits) { float n = (float)((1u << bits) - 1), y = (x + top) / (2 * top) * n + 0.5f; if (y < 0) y = 0; if (y > n) y = n; return (uint32_t)y; }
  static float unpack(uint32_t u, float top, int bits) { return (float)u * 2 * top / (float)((1u << bits) - 1) - top; }

  Frame special(uint8_t what) const { Frame f; f.id = id; f.len = 8; memset(f.d, 0xFF, 7); f.d[7] = what; return f; }
  Frame push(float speed, float damping, float torque) const {
    uint32_t p = pack(0, pMax, 16), v = pack(speed, vMax, 12), t = pack(torque, tMax, 12), kd = (uint32_t)(damping <= 0 ? 0 : damping >= KD_TOP ? 4095 : damping / KD_TOP * 4095 + 0.5f);
    Frame f; f.id = id; f.len = 8;
    f.d[0] = p >> 8; f.d[1] = p; f.d[2] = v >> 4; f.d[3] = (v & 15) << 4; f.d[4] = 0;            // stiffness stays 0 : we never ask it to hold a position
    f.d[5] = kd >> 4; f.d[6] = (kd & 15) << 4 | t >> 8; f.d[7] = t; return f;
  }
  Frame ask(uint8_t reg) const { Frame f = reg_(0x33, reg); return f; }
  Frame write(uint8_t reg, float x) const { Frame f = reg_(0x55, reg); memcpy(f.d + 4, &x, 4); return f; }
  Frame writeInt(uint8_t reg, uint32_t x) const { Frame f = reg_(0x55, reg); memcpy(f.d + 4, &x, 4); return f; }

  // answers. Only look for a register answer while one is expected: the two kinds of message can look alike
  bool isAnswer(const Frame &f, uint8_t reg) const { return f.len == 8 && f.d[0] == (id & 0xFF) && f.d[1] == (id >> 8) && f.d[2] == 0x33 && f.d[3] == reg; }
  static float asFloat(const Frame &f) { float x; memcpy(&x, f.d + 4, 4); return x; }
  static uint32_t asInt(const Frame &f) { uint32_t x; memcpy(&x, f.d + 4, 4); return x; }
  bool isNews(const Frame &f, JointNews &n) const {
    if (f.len != 8 || (f.d[0] & 15) != (id & 15)) return false;
    uint32_t p = (uint32_t)f.d[1] << 8 | f.d[2], v = (uint32_t)f.d[3] << 4 | f.d[4] >> 4, t = (uint32_t)(f.d[4] & 15) << 8 | f.d[5];
    n.status = f.d[0] >> 4; n.angle = unpack(p, pMax, 16); n.speed = unpack(v, vMax, 12); n.torque = unpack(t, tMax, 12); n.heat = f.d[6] > f.d[7] ? f.d[6] : f.d[7]; n.edge = p < 8 || p > 65527; return true;
  }
private:
  Frame reg_(uint8_t op, uint8_t reg) const { Frame f; f.id = 0x7FF; f.len = 8; memset(f.d, 0, 8); f.d[0] = id & 0xFF; f.d[1] = id >> 8; f.d[2] = op; f.d[3] = reg; return f; }
};
