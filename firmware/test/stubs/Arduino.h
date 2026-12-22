// stand-in for the ESP32 Arduino core, only to catch typing mistakes. Signatures written from the published API
#pragma once
#include <cstdint>
#include <cstddef>
#include <cstring>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <string>
#include <functional>
#define ESP_IDF_VERSION_VAL(a, b, c) ((a) << 16 | (b) << 8 | (c))
#define ESP_ARDUINO_VERSION_VAL(a, b, c) ((a) << 16 | (b) << 8 | (c))
#ifndef ESP_IDF_VERSION
#define ESP_IDF_VERSION ESP_IDF_VERSION_VAL(5, 5, 0)
#endif
#ifndef ESP_ARDUINO_VERSION
#define ESP_ARDUINO_VERSION ESP_ARDUINO_VERSION_VAL(3, 3, 0)
#endif
typedef int esp_err_t;
#define ESP_OK 0
#define PROGMEM
#define HIGH 1
#define LOW 0
#define INPUT 1
#define OUTPUT 3
#define INPUT_PULLUP 5
typedef uint8_t byte;
typedef enum { ADC_0db, ADC_2_5db, ADC_6db, ADC_11db } adc_attenuation_t;
uint32_t millis(); void delay(uint32_t); void pinMode(uint8_t, uint8_t); void digitalWrite(uint8_t, uint8_t); int digitalRead(uint8_t); uint32_t analogReadMilliVolts(uint8_t); void analogSetPinAttenuation(uint8_t, adc_attenuation_t);
void tone(uint8_t pin, unsigned int frequency, unsigned long duration = 0); void enableLoopWDT(); uint32_t esp_random();
#if ESP_ARDUINO_VERSION >= ESP_ARDUINO_VERSION_VAL(3, 1, 0)
void rgbLedWrite(uint8_t, uint8_t, uint8_t, uint8_t);
#else
void neopixelWrite(uint8_t, uint8_t, uint8_t, uint8_t);
#endif
struct String { std::string s; String(const char *c = "") : s(c) {} void toLowerCase(); bool operator==(const char *c) const { return s == c; } bool operator!=(const char *c) const { return s != c; } long toInt() const; float toFloat() const; const char *c_str() const { return s.c_str(); } };
#define SERIAL_8N1 0x800001c
struct HardwareSerial { void begin(unsigned long, uint32_t config = SERIAL_8N1, int8_t rx = -1, int8_t tx = -1); size_t setTxBufferSize(size_t); size_t setRxBufferSize(size_t); size_t write(const uint8_t *, size_t); size_t printf(const char *, ...) __attribute__((format(printf, 2, 3))); size_t println(const char *); int available(); int read(); void flush(); }; extern HardwareSerial Serial, Serial1;
typedef void *QueueHandle_t; typedef void *SemaphoreHandle_t; typedef void *TaskHandle_t; typedef int BaseType_t; typedef unsigned UBaseType_t; typedef uint32_t TickType_t; typedef void (*TaskFunction_t)(void *);
#define portMAX_DELAY 0xffffffffu
#define IRAM_ATTR
QueueHandle_t xQueueCreate(UBaseType_t, UBaseType_t); BaseType_t xQueueSend(QueueHandle_t, const void *, TickType_t); BaseType_t xQueueReceive(QueueHandle_t, void *, TickType_t);
SemaphoreHandle_t xSemaphoreCreateMutex(); BaseType_t xSemaphoreTake(SemaphoreHandle_t, TickType_t); BaseType_t xSemaphoreGive(SemaphoreHandle_t); void vTaskDelay(TickType_t); BaseType_t xTaskCreatePinnedToCore(TaskFunction_t, const char *, uint32_t, void *, UBaseType_t, TaskHandle_t *, BaseType_t);
