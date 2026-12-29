// drive.ino : runs inside each vise drive and inside the gripper.
// Board: M5Stack ATOM Lite, plugged onto its CAN base (A103).
//
// >>> Change this one line before you load it: VISE1, VISE2 or GRIPPER <<<
#define THIS_UNIT VISE1
// >>> And take the // off one of these three lines <<<
//#define PRINTED_DRIVE 0      // machined vise drive, or the gripper
//#define PRINTED_DRIVE 1      // vise drive with its housing, arms and hub out of a 3D printer. It then sets 6 ft-lb at most, turns slowly and never pulls harder than 10
//#define PRINTED_DRIVE 2      // the same printed in PLA, for the bench only. It also stops when the motor gets to 110 F (43 C), because PLA gives way early
#if !defined PRINTED_DRIVE || PRINTED_DRIVE < 0 || PRINTED_DRIVE > 2
#error "Choose PRINTED_DRIVE near the top of drive.ino: 0 for a machined vise drive or the gripper, 1 for a 3D printed vise drive, 2 for one out of PLA"
#endif

// >>> The complete vise with this drive inside it, step/powered_vise : PRINTED_DRIVE 0 above, and take the // off this line too. Never for a drive that is clamped onto a vise, or for the gripper <<<
//#define BUILT_IN_VISE 1

#include <Arduino.h>
#include <Preferences.h>
#include <esp_sleep.h>
#include <driver/gpio.h>
#include <driver/twai.h>
#include "config.h"
#include "cell_link.h"
#include "device.h"
#include "radio.h"

// ---------------------------------------------------------------- pins
const gpio_num_t CAN_TX = GPIO_NUM_22, CAN_RX = GPIO_NUM_19;   // fixed by the CAN base
const int PIN_SWITCH = 26;   // Grove yellow or white, see the wiring list : to CTRL on the power switch, through 1k
const int PIN_SENSE  = 32;   // converter input (the pack, or the 9 V backup when the pack is out) through 100k, with 10k and 100 nF to ground. The push button shorts it to ground
const int PIN_CLAMP  = 33;   // clamp sensor in the moving jaw : closes to ground when a part pushes the pin in. 3.3k up to 3V3. Vises only
const int PIN_PUSH   = 25, PIN_FRONT = 23;                     // BUILT_IN_VISE only : its push button, closes to ground, 10k up to 3V3, and the light in that button, high = on. Its PIN_SENSE only reads the battery
static_assert(!BUILT_IN_VISE || THIS_UNIT != GRIPPER, "BUILT_IN_VISE is not for the gripper");
const int PIN_LAMP   = 27, PIN_TOP = 39;                       // light and button on the ATOM itself
const float SENSE_RATIO = 11.0f;                               // (100k + 10k) / 10k
const float PACK_DIODE = 0.2f;                                 // the sense wire sits after the 1N5819 from the pack, so it reads about this much low
const float BATTERY_TRIM = 1.00f;                              // meter reading / reading on the phone page

// ---------------------------------------------------------------- how it sleeps
const uint32_t NAP_MS = 450;        // asleep this long...
const uint32_t PEEK_MS = 65;        // ...but with a quick look at the push button this often, because a short press is over in a tenth of a second
const uint32_t LISTEN_MS = 30;      // ...then listen this long. The box repeats itself every 10 ms
const uint32_t FIRST_AWAKE_MS = 60000;   // after power-up it stays awake a minute, for the USB cable

Preferences memory;
Device unit;

class Hardware : public Board {
public:
  void jointPower(bool on) override {
    if (on) canRestart();
    digitalWrite(PIN_SWITCH, on ? HIGH : LOW); pinMode(PIN_SWITCH, OUTPUT); digitalWrite(PIN_SWITCH, on ? HIGH : LOW); delay(20); pinMode(PIN_SWITCH, INPUT);   // the switch wants a short pulse, then to be left alone
  }
  void canSend(const Frame &f) override { twai_message_t m; memset(&m, 0, sizeof m); m.identifier = f.id; m.data_length_code = f.len; m.ss = 1; memcpy(m.data, f.d, 8); twai_transmit(&m, 0); }
  bool canRead(Frame &f) override { twai_message_t m; if (twai_receive(&m, 0) != ESP_OK) return false; f.id = m.identifier; f.len = m.data_length_code; memcpy(f.d, m.data, 8); return true; }
  float battery() override { return volts; }
  void store(const Saved &s) override { memory.putBytes("saved", &s, sizeof s); }
  bool clampSensor() override { return digitalRead(PIN_CLAMP) == LOW; }
  uint32_t random() override { return esp_random(); }

  Tap button;
  void sense(uint32_t now, bool napping = false) {        // battery and push button share a wire
    float v = analogReadMilliVolts(PIN_SENSE) * 0.001f;
#if BUILT_IN_VISE
    button.see(digitalRead(PIN_PUSH) == LOW, now, napping);
#else
    bool was = button.in(); if (v < 0.25f && !was) { if (napping) delay(2); v = analogReadMilliVolts(PIN_SENSE) * 0.001f; } bool in = v < 0.25f;     // look twice
    button.see(in, now, napping); if (in || was) { if (button.stuck(now)) volts = 0; return; }                     // held in for 5 seconds : more likely the wire is broken. Then nobody knows how full the battery is, so nothing may move
#endif
    v *= SENSE_RATIO * BATTERY_TRIM; if (v > PACK_GONE) v += PACK_DIODE;   // below PACK_GONE it is the 9 V backup, read through its own 1N4001
    volts = volts < 1 || fabsf(v - volts) > 4 ? v : volts + (v - volts) * 0.08f;   // a pack going in or out is a step, not noise
  }
  void canStop() { twai_status_info_t s; if (twai_get_status_info(&s) == ESP_OK) { if (s.state == TWAI_STATE_RUNNING) twai_stop(); twai_driver_uninstall(); } }

private:
  float volts = 0;
  void canRestart() {
    canStop(); twai_general_config_t g = TWAI_GENERAL_CONFIG_DEFAULT(CAN_TX, CAN_RX, TWAI_MODE_NORMAL); g.tx_queue_len = 8; g.rx_queue_len = 32;
    twai_timing_config_t t = TWAI_TIMING_CONFIG_1MBITS(); twai_filter_config_t f = TWAI_FILTER_CONFIG_ACCEPT_ALL(); if (twai_driver_install(&g, &t, &f) == ESP_OK) twai_start();
  }
} hw;

void lamp(uint8_t r, uint8_t g, uint8_t b) {
  static uint32_t was = 1 << 24; uint32_t c = (uint32_t)r << 16 | (uint32_t)g << 8 | b; if (c == was) return; was = c;
#if ESP_ARDUINO_VERSION >= ESP_ARDUINO_VERSION_VAL(3, 1, 0)
  rgbLedWrite(PIN_LAMP, r, g, b);
#else
  neopixelWrite(PIN_LAMP, r, g, b);
#endif
}

void radioUp() { esp_wifi_start(); esp_wifi_set_ps(WIFI_PS_NONE); esp_wifi_set_channel(RADIO_CHANNEL, WIFI_SECOND_CHAN_NONE); linkStart(1 << BOX); }
void radioDown() { linkStop(); esp_wifi_stop(); }

// ---------------------------------------------------------------- typing on the USB cable, 115200 baud
void say(uint32_t) {
  const Motion &m = unit.m; const char *state = m.s.state == IS_CLAMPED ? "clamped" : m.s.state == IS_OPEN ? "open" : m.s.state == IS_PARKED ? "parked" : "not known";
  Serial.printf("%s: %s%s, %.2f turns, last torque %.1f ft-lb (%.0f in-lb), battery %.1f V, joint %d C, %lu cycles\n", unitName(THIS_UNIT), state, m.busy() ? ", busy" : "", m.turns, m.reached / FTLB, m.reached / FTLB * 12, m.volts, m.heat, (unsigned long)m.s.cycles);
  Serial.printf("   torque %.1f ft-lb, open %.2f turns, window %.2f turns, scale %.3f, drag %.2f Nm, direction %+.0f, speed %.0f rpm\n", m.setting(KEY_TORQUE) / FTLB, m.setting(KEY_OPEN), m.setting(KEY_WINDOW), m.setting(KEY_SCALE), m.setting(KEY_DRAG), m.setting(KEY_DIRECTION), m.setting(KEY_FAST));
  if (m.fitted()) Serial.printf("   Clamp sensor: %s\n", m.felt ? "feels a part" : "nothing there");
  if (m.fault) Serial.printf("   %s%s", faultText(m.fault), m.detail ? "" : "\n"); if (m.fault && m.detail) Serial.printf(" Error number %d.\n", m.detail); if (m.switchStuck) Serial.println("   The power switch did not turn off.");
}
void typed(uint32_t now) {
  static char line[40]; static uint8_t n = 0;
  while (Serial.available()) {
    char c = Serial.read(); unit.stayUp(now, 600000); if (c != '\n' && c != '\r') { if (n < sizeof line - 1) line[n++] = c; continue; } if (!n) continue; line[n] = 0; n = 0;
    char word[16] = ""; float x = 0; int got = sscanf(line, "%15s %f", word, &x); String w = word; w.toLowerCase(); uint8_t key = KEY_NONE;
    if (w == "learn") unit.bench(DO_LEARN, now); else if (w == "clamp") unit.bench(DO_CLAMP, now); else if (w == "open") unit.bench(DO_OPEN, now); else if (w == "home") unit.bench(DO_HOME, now); else if (w == "park") unit.bench(DO_PARK, now);
    else if (w == "in") unit.bench(DO_JOG_CLOSE, now); else if (w == "out") unit.bench(DO_JOG_OPEN, now); else if (w == "stop") unit.benchStop(now);
    else if (w == "torque") { key = KEY_TORQUE; x *= FTLB; } else if (w == "inlb") { key = KEY_TORQUE; x *= FTLB / 12; } else if (w == "turns") key = KEY_OPEN; else if (w == "window") key = KEY_WINDOW; else if (w == "scale") key = KEY_SCALE; else if (w == "drag") key = KEY_DRAG; else if (w == "direction") key = KEY_DIRECTION; else if (w == "speed") key = KEY_FAST; else if (w == "miss") key = KEY_END; else if (w == "parkat") key = KEY_PARK; else if (w == "base") key = KEY_BASE; else if (w == "sensor") key = KEY_SENSOR;
    else if (w != "status") Serial.println("Words: status learn clamp open in out stop home park, or torque 10, inlb 60, turns 2.5, window 0.5, scale 1, drag 0, direction 1, speed 46, sensor 1. Gripper: miss 1.2, window 2.56, parkat 0.15, base 90.5");
    if (key && got == 2 && !unit.m.change(key, x)) Serial.println("Not now, it is moving."); say(now);
  }
}

void setup() {
  hw.jointPower(false);                                        // first thing : make sure the joint has no power
  Serial.begin(115200); pinMode(PIN_TOP, INPUT); pinMode(PIN_CLAMP, INPUT_PULLUP); if (BUILT_IN_VISE) { pinMode(PIN_PUSH, INPUT_PULLUP); pinMode(PIN_FRONT, OUTPUT); digitalWrite(PIN_FRONT, LOW); } analogSetPinAttenuation(PIN_SENSE, ADC_11db); for (int i = 0; i < 60; i++) { hw.sense(millis()); delay(2); }
  memory.begin("vise", false); Saved old; bool have = memory.getBytes("saved", &old, sizeof old) == sizeof old;
  WiFi.persistent(false); WiFi.mode(WIFI_STA);                 // before begin() : the chance in esp_random() comes from the radio
  unit.begin(&hw, have ? &old : nullptr, THIS_UNIT, CELL_NUMBER, millis()); unit.stayUp(millis(), FIRST_AWAKE_MS);
  esp_wifi_stop(); uint8_t mac[6]; addressOf(THIS_UNIT, mac); esp_wifi_set_mac(WIFI_IF_STA, mac); radioUp();
  enableLoopWDT();                                             // restarts the board if this program ever hangs. The joint stops by itself long before that
  Serial.printf("\n%s, cell %d. Type 'status'.\n", unitName(THIS_UNIT), CELL_NUMBER); say(millis());
}

void loop() {
  uint32_t now = millis(); static uint32_t lastTick = 0, lastSense = 0; static bool wasBusy = false;
  Heard h; while (xQueueReceive(inbox, &h, 0)) { Command c; if (h.len == sizeof c) { memcpy(&c, h.data, sizeof c); if (sound(c, h.len)) unit.hear(c, now); } }
  if (now - lastSense >= 4) { lastSense = now; hw.sense(now); if (hw.button.down(now)) unit.down(now); if (hw.button.up()) unit.tap(now); unit.holds(hw.button.in(), now); if (hw.button.held(now)) unit.stayUp(now, 100); }
  if (now - lastTick >= 2) { lastTick = now; unit.tick(now); }
  Status s; if (unit.talk(s, now)) linkSend(BOX, &s, sizeof s);
  typed(now); if (wasBusy && !unit.m.busy()) { hw.canStop(); say(now); } wasBusy = unit.m.busy();
  const Motion &m = unit.m; if (m.busy()) lamp(20, 20, 20); else if (m.fault && m.fault != F_BUTTON) lamp(30, 0, 0); else if (m.s.state == IS_CLAMPED) lamp(0, 25, 0); else if (m.s.state == IS_OPEN || m.s.state == IS_PARKED) lamp(0, 0, 30); else lamp(20, 12, 0);
  if (BUILT_IN_VISE) digitalWrite(PIN_FRONT, unit.light(now) ? HIGH : LOW);
  if (unit.mayNap(now)) {
    if (BUILT_IN_VISE) gpio_hold_en((gpio_num_t)PIN_FRONT);        // the light stays as it is while the board sleeps
    lamp(0, 0, 0); Serial.flush(); radioDown(); esp_sleep_enable_timer_wakeup((uint64_t)PEEK_MS * 1000); for (uint32_t t = 0; t < NAP_MS && !hw.button.held(millis()); t += PEEK_MS) { esp_light_sleep_start(); hw.sense(millis(), true); } radioUp(); unit.stayUp(millis(), LISTEN_MS);
    if (BUILT_IN_VISE) gpio_hold_dis((gpio_num_t)PIN_FRONT);
  }
  delay(1);
}
