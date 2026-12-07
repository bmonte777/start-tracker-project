/* Star Tracker RP2354A — motor-rail hold for the board-test station. See rail_hold.h. */
#include "rail_hold.h"
#include <stdio.h>

bool rail_hold_parse(int32_t volts, uint16_t secs, uint8_t *level, uint32_t *hold_s)
{
    uint8_t l;
    if (volts == 0) l = 0;
    else if (volts == 10) l = 1;
    else if (volts == 16) l = 2;
    else return false;
    *level = l;
    uint32_t s = secs ? secs : RAIL_HOLD_DEFAULT_S;
    *hold_s = s > RAIL_HOLD_MAX_S ? RAIL_HOLD_MAX_S : s;
    return true;
}

bool rail_hold_check(uint8_t level, float vmot, uint32_t hold_s, char *why, size_t n)
{
    bool ok;
    if (level == 0) {
        ok = vmot < 0.5f;
        snprintf(why, n, "motor rail off: VMOT %.2f V (limit < 0.5)", vmot);
    } else {
        float lo = level == 1 ? 9.5f : 15.5f, hi = level == 1 ? 10.5f : 16.5f;
        ok = vmot >= lo && vmot <= hi;
        snprintf(why, n, "motor rail held at %d V: VMOT %.2f V (limit %.1f-%.1f); off after %lu s or on 0",
                 level == 1 ? 10 : 16, vmot, lo, hi, (unsigned long)hold_s);
    }
    return ok;
}

void rail_hold_start(rail_hold_t *h, uint8_t level, uint32_t hold_s, uint64_t now_us)
{
    h->level = level;
    h->until_us = level ? now_us + (uint64_t)hold_s * 1000000u : 0;
}

bool rail_hold_expired(const rail_hold_t *h, uint64_t now_us) { return h->level != 0 && now_us >= h->until_us; }

void rail_hold_clear(rail_hold_t *h) { h->level = 0; h->until_us = 0; }
