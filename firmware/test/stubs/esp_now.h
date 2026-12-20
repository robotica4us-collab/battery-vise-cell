#pragma once
#include "esp_wifi.h"
#define ESP_NOW_ETH_ALEN 6
#define ESP_NOW_KEY_LEN 16
typedef struct esp_now_peer_info { uint8_t peer_addr[ESP_NOW_ETH_ALEN]; uint8_t lmk[ESP_NOW_KEY_LEN]; uint8_t channel; wifi_interface_t ifidx; bool encrypt; void *priv; } esp_now_peer_info_t;
typedef struct esp_now_recv_info { uint8_t *src_addr; uint8_t *des_addr; wifi_pkt_rx_ctrl_t *rx_ctrl; } esp_now_recv_info_t;
#if ESP_IDF_VERSION >= ESP_IDF_VERSION_VAL(5, 0, 0)
typedef void (*esp_now_recv_cb_t)(const esp_now_recv_info_t *esp_now_info, const uint8_t *data, int data_len);
#else
typedef void (*esp_now_recv_cb_t)(const uint8_t *mac_addr, const uint8_t *data, int data_len);
#endif
esp_err_t esp_now_init(void); esp_err_t esp_now_deinit(void); esp_err_t esp_now_set_pmk(const uint8_t *pmk); esp_err_t esp_now_add_peer(const esp_now_peer_info_t *peer); esp_err_t esp_now_register_recv_cb(esp_now_recv_cb_t cb); esp_err_t esp_now_unregister_recv_cb(void); esp_err_t esp_now_send(const uint8_t *peer_addr, const uint8_t *data, size_t len);
