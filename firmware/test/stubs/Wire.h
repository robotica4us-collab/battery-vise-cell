#pragma once
#include "Arduino.h"
struct TwoWire { bool begin(int sda = -1, int scl = -1, uint32_t frequency = 0); void setTimeOut(uint16_t); void beginTransmission(uint8_t); size_t write(uint8_t); uint8_t endTransmission(bool stop = true); size_t requestFrom(uint8_t address, uint8_t size); int read(); }; extern TwoWire Wire;
