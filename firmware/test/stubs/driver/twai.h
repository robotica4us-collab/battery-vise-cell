#pragma once
#include "../Arduino.h"
#include "gpio.h"
typedef enum { TWAI_MODE_NORMAL, TWAI_MODE_NO_ACK, TWAI_MODE_LISTEN_ONLY } twai_mode_t; typedef enum { TWAI_STATE_STOPPED, TWAI_STATE_RUNNING, TWAI_STATE_BUS_OFF, TWAI_STATE_RECOVERING } twai_state_t;
typedef struct { union { struct { uint32_t extd : 1; uint32_t rtr : 1; uint32_t ss : 1; uint32_t self : 1; uint32_t dlc_non_comp : 1; uint32_t reserved : 27; }; uint32_t flags; }; uint32_t identifier; uint8_t data_length_code; uint8_t data[8]; } twai_message_t;
typedef struct { int controller_id; twai_mode_t mode; gpio_num_t tx_io; gpio_num_t rx_io; gpio_num_t clkout_io; gpio_num_t bus_off_io; uint32_t tx_queue_len; uint32_t rx_queue_len; uint32_t alerts_enabled; uint32_t clkout_divider; int intr_flags; } twai_general_config_t;
typedef struct { uint32_t brp; uint8_t tseg_1, tseg_2, sjw; bool triple_sampling; } twai_timing_config_t; typedef struct { uint32_t acceptance_code, acceptance_mask; bool single_filter; } twai_filter_config_t; typedef struct { twai_state_t state; uint32_t msgs_to_tx; } twai_status_info_t;
#define TWAI_GENERAL_CONFIG_DEFAULT(tx, rx, op) {0, op, tx, rx, GPIO_NUM_NC, GPIO_NUM_NC, 5, 5, 0, 0, 0}
#define TWAI_TIMING_CONFIG_1MBITS() {4, 15, 4, 3, false}
#define TWAI_FILTER_CONFIG_ACCEPT_ALL() {0, 0xFFFFFFFF, true}
esp_err_t twai_driver_install(const twai_general_config_t *g, const twai_timing_config_t *t, const twai_filter_config_t *f); esp_err_t twai_driver_uninstall(void); esp_err_t twai_start(void); esp_err_t twai_stop(void); esp_err_t twai_transmit(const twai_message_t *m, TickType_t ticks); esp_err_t twai_receive(twai_message_t *m, TickType_t ticks); esp_err_t twai_get_status_info(twai_status_info_t *s);
