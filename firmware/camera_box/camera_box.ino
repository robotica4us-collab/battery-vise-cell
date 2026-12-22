// camera_box.ino : the radio board in the camera box. Nothing is wired to the Haas : the box reads its screen and the light on top, and a finger presses CYCLE START.
// Board: M5Stack ATOM Lite, on a USB cable to the computer in the box, which does the seeing and the touchscreen.
//
// Only this board knows CELL_KEY. The computer passes on what the camera reads, and this board checks the signature of every code. It has no network : the radio only talks to the vises and the gripper.

// >>> Change this line to the units you have built <<<
#define UNITS_IN_USE (1 << VISE1 | 1 << VISE2 | 1 << GRIPPER)

#include <Arduino.h>
#include <Wire.h>
#include <Preferences.h>
#include <driver/gpio.h>
#include <esp_rom_gpio.h>
#include <soc/gpio_sig_map.h>
#include "config.h"
#include "cell_link.h"
#include "radio.h"
#include "desk.h"

// ---------------------------------------------------------------- pins
const int PIN_SDA = 26, PIN_SCL = 32;        // Grove socket : the color sensor that looks at the light on the Haas. Its LED pin goes to ground, so its own lamp stays off
const int PIN_FINGER = 33;                   // the finger's one signal wire, through the level shifter
const int PIN_STOP = 23;                     // the VISE STOP button, normally closed, to ground. A broken wire counts as pressed
const int PIN_LAMP = 27;                     // light on the ATOM itself
const uint8_t SENSOR = 0x29;                 // TCS34725

class Bus : public OneWire {                 // one wire both ways : open drain, so nobody can push against the other
public:
  void begin() { Serial1.begin(57600, SERIAL_8N1, PIN_FINGER, PIN_FINGER); gpio_num_t p = (gpio_num_t)PIN_FINGER; gpio_set_pull_mode(p, GPIO_PULLUP_ONLY); gpio_set_direction(p, GPIO_MODE_INPUT_OUTPUT_OD); esp_rom_gpio_connect_out_signal(PIN_FINGER, U1TXD_OUT_IDX, false, false); esp_rom_gpio_connect_in_signal(PIN_FINGER, U1RXD_IN_IDX, false); }
  void put(const uint8_t *p, int n) override { Serial1.write(p, n); }
  int get() override { return Serial1.available() ? Serial1.read() : -1; }
} bus;

Box box; Eye eye; Beacon light; Finger finger; Codes codes; Preferences memory;
class Usb : public Desk { public: using Desk::Desk; void say(const char *line) override { Serial.println(line); } } desk(box, eye, light, finger, codes);

void lamp(uint8_t r, uint8_t g, uint8_t b) {
  static uint32_t was = 1 << 24; uint32_t c = (uint32_t)r << 16 | (uint32_t)g << 8 | b; if (c == was) return; was = c;
#if ESP_ARDUINO_VERSION >= ESP_ARDUINO_VERSION_VAL(3, 1, 0)
  rgbLedWrite(PIN_LAMP, r, g, b);
#else
  neopixelWrite(PIN_LAMP, r, g, b);
#endif
}

// ---------------------------------------------------------------- the color sensor
bool put(uint8_t reg, uint8_t value) { Wire.beginTransmission(SENSOR); Wire.write(0x80 | reg); Wire.write(value); return Wire.endTransmission() == 0; }
void look(uint32_t now) {                    // a new reading every 24 ms. No answer, no reading : after 0.6 s the box counts as blind, and nothing moves
  static uint32_t last = 0; static uint8_t ready = 0, gain = 9; if (now - last < 24) return; last = now;
  if (!ready) { if (!(put(0x01, 0xF6) && put(0x0F, desk.gain) && put(0x00, 0x01))) return; gain = desk.gain; ready = 1; return; } if (ready == 1) { if (put(0x00, 0x03)) ready = 2; return; }
  if (gain != desk.gain) { if (put(0x0F, desk.gain)) gain = desk.gain; else ready = 0; return; }
  Wire.beginTransmission(SENSOR); Wire.write(0xA0 | 0x14); if (Wire.endTransmission(false) != 0 || Wire.requestFrom(SENSOR, (uint8_t)8) != 8) { ready = 0; return; }
  uint16_t v[4]; for (int i = 0; i < 4; i++) { v[i] = Wire.read(); v[i] |= Wire.read() << 8; } desk.color(v[1], v[2], v[0], now);        // clear, red, green, blue
}

void typed(uint32_t now) {                   // what the computer says, one line at a time
  static char line[80]; static uint8_t n = 0;
  while (Serial.available()) { char c = Serial.read(); if (c == '\r') continue; if (c != '\n') { if (n < sizeof line) line[n++] = c; continue; } if (n && n < sizeof line) { line[n] = 0; desk.line(line, now); } n = 0; }
}

void setup() {
  pinMode(PIN_STOP, INPUT_PULLUP); Serial.setTxBufferSize(8192); Serial.setRxBufferSize(1024); Serial.begin(921600); Wire.begin(PIN_SDA, PIN_SCL, 400000); Wire.setTimeOut(20); bus.begin(); finger.begin(&bus);
  memory.begin("box", false); Kept k; if (memory.getBytes("kept", &k, sizeof k) == sizeof k && k.layout == KEPT_LAYOUT) desk.load(k); codes.begin(CELL_KEY, CELL_NUMBER);
  WiFi.persistent(false); WiFi.mode(WIFI_STA); esp_wifi_stop(); uint8_t mac[6]; addressOf(BOX, mac); esp_wifi_set_mac(WIFI_IF_STA, mac); esp_wifi_start(); esp_wifi_set_ps(WIFI_PS_NONE); esp_wifi_set_channel(RADIO_CHANNEL, WIFI_SECOND_CHAN_NONE);      // station only : it opens no Wi-Fi network and joins none
  box.begin(UNITS_IN_USE, CELL_NUMBER, false, esp_random(), millis()); if (!linkStart(UNITS_IN_USE)) Serial.println("M The radio did not start.");
  enableLoopWDT();
}

void loop() {
  static uint32_t lastTick = 0, lastJson = 0; static char text[7000]; uint32_t now = millis(); look(now); typed(now); if (now - lastTick < 2) { delay(1); return; } lastTick = now;
  Heard h; while (xQueueReceive(inbox, &h, 0)) { Status s; if (h.len == sizeof s) { memcpy(&s, h.data, sizeof s); if (sound(s, h.len)) { if (s.from < UNITS) desk.signalOf[s.from] = h.signal; box.hear(s, now); } } }
  desk.stop = digitalRead(PIN_STOP) == HIGH; desk.tick(now); finger.tick(eye.push, now);
  Command c; if (box.talk(c, now)) linkSend(c.to, &c, sizeof c); box.beep = false;
  if (now - lastJson >= 200) { lastJson = now; desk.json(text, sizeof text, now); Serial.println(text); }
  if (desk.dirty && desk.quiet()) { desk.dirty = false; Kept k = desk.keep(); memory.putBytes("kept", &k, sizeof k); }
  if (eye.step == Eye::STUCK || desk.stop) lamp(40, 0, 0); else if (!box.idle()) lamp(30, 30, 30); else if (desk.manual) lamp(0, 0, 40); else if (box.out.low) lamp(30, 18, 0); else lamp(0, 25, 0);
}
