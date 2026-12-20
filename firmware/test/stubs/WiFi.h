#pragma once
#include "Arduino.h"
typedef enum { WIFI_MODE_NULL = 0, WIFI_MODE_STA, WIFI_MODE_AP, WIFI_MODE_APSTA } wifi_mode_t;
#define WIFI_OFF WIFI_MODE_NULL
#define WIFI_STA WIFI_MODE_STA
#define WIFI_AP WIFI_MODE_AP
#define WIFI_AP_STA WIFI_MODE_APSTA
struct IPAddress { String toString() const; };
struct WiFiClass { bool mode(wifi_mode_t); void persistent(bool); bool softAP(const char *ssid, const char *pass = nullptr, int channel = 1, int hidden = 0, int max = 4); IPAddress softAPIP(); }; extern WiFiClass WiFi;
