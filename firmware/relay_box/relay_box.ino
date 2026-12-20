// relay_box.ino : runs in the box at the Haas.
// Board: Waveshare ESP32-S3-POE-ETH-8DI-8RO (or the same one without PoE). In the Arduino IDE pick "ESP32S3 Dev Module", USB CDC On Boot: Enabled.

// >>> Change this line to the units you have built <<<
#define UNITS_IN_USE (1 << VISE1 | 1 << VISE2 | 1 << GRIPPER)

#include <Arduino.h>
#include <Wire.h>
#include <WebServer.h>
#include "config.h"
#include "cell_link.h"
#include "box.h"
#include "box_json.h"
#include "radio.h"
#include "page.h"

// ---------------------------------------------------------------- what is wired where
// Input 1     M21's relay, P114 : "go"
// Input 2, 3  M22's relay, P115, and M25's relay, P112 : the order number, sent as pulses
// Input 6     OK to open, only if USE_OK_TO_OPEN is 1
// Input 7     Manual switch
// Relay 1     M-FIN, the finish signal.   Relay 2, 3  vise 1, vise 2 is clamped.   Relay 4  gripper holds a part
// Relay 5     fault.                      Relay 6     battery low, or a unit stopped answering
#define USE_OK_TO_OPEN 0
const uint8_t INPUT_PIN[8] = {4, 5, 6, 7, 8, 9, 10, 11};      // low when the input is on
const int SDA_PIN = 42, SCL_PIN = 41, BUZZER = 46, LAMP = 38; const uint8_t EXPANDER = 0x20;

Box box; WebServer web(80); SemaphoreHandle_t turnstile; int8_t signalOf[UNITS] = {0}; bool manual = false, relaysOk = false;

bool expander(uint8_t reg, uint8_t value) { Wire.beginTransmission(EXPANDER); Wire.write(reg); Wire.write(value); return Wire.endTransmission() == 0; }
bool on(int input) { return digitalRead(INPUT_PIN[input - 1]) == LOW; }
void lamp(uint8_t r, uint8_t g, uint8_t b) {
  static uint32_t was = 1 << 24; uint32_t c = (uint32_t)r << 16 | (uint32_t)g << 8 | b; if (c == was) return; was = c;
#if ESP_ARDUINO_VERSION >= ESP_ARDUINO_VERSION_VAL(3, 1, 0)
  rgbLedWrite(LAMP, r, g, b);
#else
  neopixelWrite(LAMP, r, g, b);
#endif
}

// ---------------------------------------------------------------- the phone page runs by itself on the other core, so a slow phone never holds up a move
int number(const char *name, int other) { return web.hasArg(name) ? web.arg(name).toInt() : other; }
void webTask(void *) {
  static char text[6000];
  web.on("/", [] { web.send_P(200, "text/html", PAGE); });
  web.on("/api", [] { xSemaphoreTake(turnstile, portMAX_DELAY); uint32_t now = millis(); box.pageSeen = now; boxJson(box, signalOf, manual, relaysOk, text, sizeof text, now); xSemaphoreGive(turnstile); web.send(200, "application/json", text); });
  web.on("/do", HTTP_POST, [] { xSemaphoreTake(turnstile, portMAX_DELAY); const char *no = box.request(number("u", 0), number("a", 0), millis()); xSemaphoreGive(turnstile); web.send(200, "text/plain", no ? no : ""); });
  web.on("/set", HTTP_POST, [] { xSemaphoreTake(turnstile, portMAX_DELAY); const char *no = box.change(number("u", 0), number("k", 0), web.arg("v").toFloat(), millis()); xSemaphoreGive(turnstile); web.send(200, "text/plain", no ? no : "Saved."); });
  web.on("/stop", HTTP_POST, [] { xSemaphoreTake(turnstile, portMAX_DELAY); box.cancel(millis()); xSemaphoreGive(turnstile); web.send(200, "text/plain", "Stopped."); });
  web.begin(); for (;;) { web.handleClient(); vTaskDelay(2); }
}

void setup() {
  for (int i = 0; i < 8; i++) pinMode(INPUT_PIN[i], INPUT_PULLUP);
  Wire.begin(SDA_PIN, SCL_PIN); relaysOk = expander(1, 0x00) & expander(3, 0x00);           // all relays off first, then make the pins outputs
  Serial.begin(115200); turnstile = xSemaphoreCreateMutex();
  WiFi.persistent(false); WiFi.mode(WIFI_AP_STA); esp_wifi_stop(); uint8_t mac[6]; addressOf(BOX, mac); esp_wifi_set_mac(WIFI_IF_STA, mac); esp_wifi_start(); esp_wifi_set_ps(WIFI_PS_NONE);
  WiFi.softAP(PHONE_NAME, PHONE_PASS, RADIO_CHANNEL); esp_wifi_set_channel(RADIO_CHANNEL, WIFI_SECOND_CHAN_NONE);
  box.begin(UNITS_IN_USE, CELL_NUMBER, USE_OK_TO_OPEN, esp_random() & 0xFFFF, millis()); if (!linkStart(UNITS_IN_USE)) Serial.println("The radio did not start.");
  xTaskCreatePinnedToCore(webTask, "web", 8192, nullptr, 1, nullptr, 0); enableLoopWDT();
  Serial.printf("\nRelay box, cell %d. On your phone join \"%s\", then open http://%s\n", CELL_NUMBER, PHONE_NAME, WiFi.softAPIP().toString().c_str());
}

void loop() {
  static uint32_t lastTick = 0, lastRelay = 0; static uint8_t shown = 0xFF, logged = 0; static bool wasOk = true; uint32_t now = millis();
  if (now - lastTick < 2) { delay(1); return; } lastTick = now;
  MachineInputs in; in.go = on(1); in.zero = on(2); in.one = on(3); in.okToOpen = on(6); in.manual = manual = on(7);
  xSemaphoreTake(turnstile, portMAX_DELAY);
  Heard h; while (xQueueReceive(inbox, &h, 0)) { Status s; if (h.len == sizeof s) { memcpy(&s, h.data, sizeof s); if (sound(s, h.len)) { if (s.from < UNITS) signalOf[s.from] = h.signal; box.hear(s, now); } } }
  box.tick(now, in); Command c; bool send = box.talk(c, now); MachineOutputs o = box.out; bool beep = box.beep; box.beep = false;
  if (box.logged != logged) { logged = box.logged; const Box::Event &e = box.log[(logged - 1 + 240) % 24]; Serial.printf("%8.1f s  %s %s: %s\n", now / 1000.0, e.unit ? unitName(e.unit) : "Machine", e.unit ? actionName(e.action) : "signal", e.kind == 0 ? "started" : e.kind == 1 ? "done" : faultText(e.fault)); }
  xSemaphoreGive(turnstile);
  if (send) linkSend(c.to, &c, sizeof c);
  uint8_t r = o.mfin | o.vise1 << 1 | o.vise2 << 2 | o.part << 3 | o.fault << 4 | o.low << 5;
  if (r != shown || now - lastRelay > 250) { relaysOk = expander(1, r) & expander(3, 0x00); if (relaysOk) shown = r; lastRelay = now; }
  if (beep || (!relaysOk && wasOk)) tone(BUZZER, 2700, 600); wasOk = relaysOk;
  if (!relaysOk || o.fault) lamp(40, 0, 0); else if (!box.idle()) lamp(30, 30, 30); else if (manual) lamp(0, 0, 40); else if (o.low) lamp(30, 18, 0); else lamp(0, 25, 0);
}
