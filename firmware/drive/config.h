// config.h : the few lines you need to change. Use the SAME file for the relay box, both vises and the gripper.
#pragma once
#define CELL_NUMBER   1                      // give each machine its own number if you ever build a second cell
#define RADIO_CHANNEL 6                      // 1 to 11. Change it if the shop Wi-Fi is crowded on this one
#define CELL_KEY      "change me please"     // exactly 16 characters, your own. Keeps strangers from sending orders
#define PHONE_NAME    "Vise cell"            // the Wi-Fi name your phone will see
#define PHONE_PASS    "change me too"        // at least 8 characters, your own

static_assert(sizeof(CELL_KEY) == 17, "CELL_KEY must be exactly 16 characters");
static_assert(sizeof(PHONE_PASS) >= 9, "PHONE_PASS must be at least 8 characters");
// this file is public, so a board with the key and password above would listen to anybody
constexpr bool sameText(const char *a, const char *b) { return *a == *b && (*a == 0 || sameText(a + 1, b + 1)); }
#ifndef CELL_TEST
static_assert(!sameText(CELL_KEY, "change me please"), "Pick your own CELL_KEY in config.h, in the drive folder and in the relay_box folder");
static_assert(!sameText(PHONE_PASS, "change me too"), "Pick your own PHONE_PASS in config.h, in the drive folder and in the relay_box folder");
#endif
