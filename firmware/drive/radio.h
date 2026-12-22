// radio.h : the ESP-NOW radio link, used by the box and by the units. Every unit gets a fixed address from its number, so nothing has to be paired.
#pragma once
#include <Arduino.h>
#include <WiFi.h>
#include <esp_wifi.h>
#include <esp_now.h>
#include "cell_link.h"
#include "config.h"

struct Heard { uint8_t data[64]; uint8_t len; int8_t signal; };
static QueueHandle_t inbox = nullptr;

static void addressOf(uint8_t unit, uint8_t mac[6]) { const uint8_t a[6] = {0x02, 0x56, 0x43, CELL_NUMBER, 0x00, unit}; memcpy(mac, a, 6); }

#if ESP_IDF_VERSION >= ESP_IDF_VERSION_VAL(5, 0, 0)
static void onRadio(const esp_now_recv_info_t *info, const uint8_t *data, int len) {
  Heard h; if (len < 1 || len > (int)sizeof h.data) return; memcpy(h.data, data, len); h.len = len; h.signal = info->rx_ctrl ? info->rx_ctrl->rssi : 0; xQueueSend(inbox, &h, 0);
}
#else
static void onRadio(const uint8_t *, const uint8_t *data, int len) { Heard h; if (len < 1 || len > (int)sizeof h.data) return; memcpy(h.data, data, len); h.len = len; h.signal = 0; xQueueSend(inbox, &h, 0); }
#endif

// call once Wi-Fi is running. 'peers' : one bit for every unit number this board talks to
static bool linkStart(uint8_t peers) {
  if (!inbox) inbox = xQueueCreate(16, sizeof(Heard));
  linkKey().key(CELL_KEY, "radio"); if (esp_now_init() != ESP_OK) return false;
  uint8_t key[16]; memcpy(key, CELL_KEY, 16); esp_now_set_pmk(key); for (int i = 0; i < 16; i++) key[i] ^= 0x5A + i;
  for (uint8_t u = 0; u < UNITS; u++) if (peers & 1 << u) {
    esp_now_peer_info_t p; memset(&p, 0, sizeof p); addressOf(u, p.peer_addr); p.channel = 0; p.ifidx = WIFI_IF_STA; p.encrypt = true; memcpy(p.lmk, key, 16); if (esp_now_add_peer(&p) != ESP_OK) return false;
  }
  return esp_now_register_recv_cb(onRadio) == ESP_OK;
}
static void linkStop() { esp_now_unregister_recv_cb(); esp_now_deinit(); }
static void linkSend(uint8_t unit, const void *data, int len) { uint8_t mac[6]; addressOf(unit, mac); esp_now_send(mac, (const uint8_t *)data, len); }
