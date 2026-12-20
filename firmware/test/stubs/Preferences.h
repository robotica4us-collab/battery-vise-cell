#pragma once
#include "Arduino.h"
struct Preferences { bool begin(const char *name, bool readOnly = false); size_t putBytes(const char *key, const void *value, size_t len); size_t getBytes(const char *key, void *buf, size_t maxLen); };
