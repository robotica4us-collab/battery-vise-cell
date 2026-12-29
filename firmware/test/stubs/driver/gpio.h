#pragma once
typedef enum { GPIO_NUM_NC = -1, GPIO_NUM_19 = 19, GPIO_NUM_22 = 22 } gpio_num_t; typedef enum { GPIO_MODE_INPUT = 1, GPIO_MODE_OUTPUT = 2, GPIO_MODE_INPUT_OUTPUT_OD = 7 } gpio_mode_t; typedef enum { GPIO_PULLUP_ONLY, GPIO_PULLDOWN_ONLY } gpio_pull_mode_t;
int gpio_hold_en(gpio_num_t); int gpio_hold_dis(gpio_num_t); int gpio_set_direction(gpio_num_t, gpio_mode_t); int gpio_set_pull_mode(gpio_num_t, gpio_pull_mode_t);
