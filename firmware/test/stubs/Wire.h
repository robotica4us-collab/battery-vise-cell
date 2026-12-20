#pragma once
#include "Arduino.h"
struct TwoWire { bool begin(int sda = -1, int scl = -1, uint32_t frequency = 0); void beginTransmission(uint8_t); size_t write(uint8_t); uint8_t endTransmission(); }; extern TwoWire Wire;
