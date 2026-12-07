/* Star Tracker RP2354A — motor-rail hold for the board-test station (D113, ST-931 step 5).
 *
 * The bring-up test RT_RAIL_HOLD sets the motor rail to 0, 10 or 16 V and leaves it there, so the station can
 * read VMOT at TP30 through ST-934. The hold drops by itself after its time (default 120 s, at most 600 s), on
 * abort, or when any other test starts. Portable C: the limits and the timer are tested on the PC
 * (firmware/tests/unit/test_bringup.cpp); the pin work stays in bringup/tests.c.
 */
#ifndef RAIL_HOLD_H
#define RAIL_HOLD_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif

#define RAIL_HOLD_DEFAULT_S 120
#define RAIL_HOLD_MAX_S     600

/* level: 0 off, 1 = 10 V, 2 = 16 V (same numbers as rail_level_t in src/hw.h) */
typedef struct { uint8_t level; uint64_t until_us; } rail_hold_t;

/* volts 0, 10 or 16 -> level; secs 0 = default, capped at the maximum. Returns false for any other voltage. */
bool rail_hold_parse(int32_t volts, uint16_t secs, uint8_t *level, uint32_t *hold_s);

/* VMOT read back after the change: 10 V level 9.5-10.5, 16 V level 15.5-16.5 (bring-up plan C1), off < 0.5 V.
 * Writes one line for the console into why. */
bool rail_hold_check(uint8_t level, float vmot, uint32_t hold_s, char *why, size_t n);

void rail_hold_start(rail_hold_t *h, uint8_t level, uint32_t hold_s, uint64_t now_us);
bool rail_hold_expired(const rail_hold_t *h, uint64_t now_us);   /* true once, when a hold has run out */
void rail_hold_clear(rail_hold_t *h);

#ifdef __cplusplus
}
#endif
#endif
