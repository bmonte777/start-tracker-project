/* Host test of the ST-934 command layer (src/cmd.c) against a fake hardware layer. Built and run by run_tests.py. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../src/cmd.h"
#include "../src/hal.h"
#include "../src/jig_pins.h"

/* ---- fake hardware ---- */
static uint32_t f_ms = 1000;
static int f_mux = -1, f_mux_calls;
static float f_counts[32];            /* what the mux ADC input reads on each channel */
static float f_ish = 0, f_vl = 0;
static int f_relay[4], f_pin_mode[3] = {2, 2, 2};
static uint8_t f_spi_last[32];
static int f_spi_n;
static int f_i2c_result;
static uint8_t f_i2c_addr, f_i2c_cmd;
static int f_pwm_ok = 1;
static uint32_t f_delayed;

uint32_t hal_ms(void) { return f_ms; }
void hal_delay_ms(uint32_t ms) { f_ms += ms; f_delayed += ms; }
void hal_mux(int ch) { f_mux = ch; f_mux_calls++; }
float hal_adc_read(int input, int n) {
    (void)n;
    if (input == JIG_ADC_ISH) return f_ish;
    if (input == JIG_ADC_VLOAD) return f_vl;
    return f_mux >= 0 ? f_counts[f_mux] : 0;
}
void hal_relay(int k, int on) { f_relay[k] = on; }
int hal_pin(int which, int mode) { f_pin_mode[which] = mode; return mode == 1; }
int hal_spi_xfer(const uint8_t *tx, uint8_t *rx, int n) {
    f_spi_n = n;
    for (int i = 0; i < n; i++) { f_spi_last[i] = tx[i]; rx[i] = (uint8_t)(tx[i] ^ 0xFF); }
    return 0;
}
int hal_i2c_read(uint8_t addr, uint8_t cmd, uint8_t *buf, int n) {
    f_i2c_addr = addr; f_i2c_cmd = cmd;
    if (f_i2c_result) return f_i2c_result;
    for (int i = 0; i < n; i++) buf[i] = (uint8_t)(0x10 + i);
    return 0;
}
int hal_pwm_measure(uint32_t window_ms, float *hz, float *duty) {
    f_ms += window_ms;
    if (!f_pwm_ok) return -1;
    *hz = 994.2f; *duty = 0.3429f;
    return 0;
}

/* ---- tiny test frame ---- */
static int n_pass, n_fail;
static char out[512];
#define CHECK(cond, ...) do { if (cond) n_pass++; else { n_fail++; printf("FAIL %s:%d ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("  -> %s\n", out); } } while (0)

static int run(const char *line) { return cmd_line(line, out, sizeof out); }
static int has(const char *s) { return strstr(out, s) != NULL; }
/* The number after "key": in the answer. */
static double field(const char *key) {
    char pat[32];
    snprintf(pat, sizeof pat, "\"%s\":", key);
    const char *p = strstr(out, pat);
    return p ? atof(p + strlen(pat)) : NAN;
}
/* counts for a voltage at the ADC pin */
static float counts(float v_pin) { return v_pin / JIG_VREF * JIG_ADC_FULL; }

static void reset(void) {
    cmd_safe();
    memset(f_counts, 0, sizeof f_counts);
    f_i2c_result = 0; f_pwm_ok = 1;
}

int main(void) {
    reset();

    /* every answer is one JSON object on one line */
    const char *lines[] = {"id", "mux 3", "adc", "ishunt", "relay 1 1", "relay 1 0", "vload", "spi A00300000000", "smb 0x0B 0x09 2",
                           "pwm", "pin cal_en 0", "status", "help", "nonsense", "", "mux", "spi", "smb 1 2", "relay 9 1"};
    for (unsigned i = 0; i < sizeof lines / sizeof lines[0]; i++) {
        run(lines[i]);
        size_t L = strlen(out);
        CHECK(L > 2 && out[0] == '{' && out[L - 1] == '}' && !strchr(out, '\n'), "one JSON line for '%s'\n", lines[i]);
        int depth = 0, inq = 0, ok = 1;
        for (size_t k = 0; k < L; k++) {
            if (out[k] == '"') inq = !inq;
            else if (!inq && (out[k] == '{' || out[k] == '[')) depth++;
            else if (!inq && (out[k] == '}' || out[k] == ']')) { depth--; if (depth < 0) ok = 0; }
        }
        CHECK(ok && depth == 0 && !inq, "balanced JSON for '%s'\n", lines[i]);
    }

    /* id: the plate set from the ID ratio on channel 31; the selected channel is kept */
    struct { float ratio; const char *plate; } plates[] = {{1000.f / 11000.f, "ST-931"}, {3300.f / 13300.f, "ST-932"}, {0.5f, "ST-933"},
                                                          {1.0f, "none"}, {0.0f, "short"}};
    for (unsigned i = 0; i < 5; i++) {
        reset();
        run("mux 5");
        f_counts[31] = plates[i].ratio * JIG_ADC_FULL;
        CHECK(run("id") == 0 && has("\"id\":\"ST-934\"") && has(plates[i].plate), "plate %s\n", plates[i].plate);
        CHECK(f_mux == 5, "id puts the channel back (%d)\n", f_mux);
    }

    /* mux and adc: the 1:11 divider on 0-22, gain 1 on the ground channels and the ID */
    reset();
    CHECK(run("adc") == 1 && has("mux"), "adc needs a channel first\n");
    run("mux 0");
    CHECK(f_mux == 0 && has("\"ch\":0"), "mux 0\n");
    f_counts[0] = counts(7.36f / 11.0f);
    f_delayed = 0;
    CHECK(run("adc") == 0 && fabs(field("v") - 7.36) < 0.002, "VSYS 7.36 V through the divider\n");
    CHECK(f_delayed >= 2, "adc waits for the mux to settle (%u ms)\n", f_delayed);
    f_delayed = 0;
    run("adc");
    CHECK(f_delayed == 0, "no second wait on the same channel\n");
    run("mux 22"); f_counts[22] = counts(3.3f / 11.0f); run("adc");
    CHECK(fabs(field("v") - 3.3) < 0.002, "+3V3 node on mux B\n");
    run("mux 25"); f_counts[25] = counts(0.004f); run("adc");
    CHECK(fabs(field("v") - 0.004) < 0.0005, "ground channel read without gain\n");
    CHECK(run("mux 32") == 1 && run("mux -1") == 1 && run("mux x") == 1 && run("mux 3 4") == 1, "bad channels refused\n");
    CHECK(run("mux off") == 0 && f_mux == -1, "mux off\n");
    CHECK(run("mux 0x1F") == 0 && f_mux == 31, "hex channel number\n");
    f_counts[31] = counts(2.999f);
    run("adc");
    CHECK(fabs(field("v") - 2.999) < 0.002, "channel 31 has no divider\n");

    /* ishunt: 0.1 ohm, x20 -> 2 V per amp */
    f_ish = counts(0.184f);
    CHECK(run("ishunt") == 0 && fabs(field("a") - 0.092) < 0.0002, "92 mA\n");

    /* relays: K2 and K3 drop after 5 s, K1 stays */
    reset();
    run("relay 1 1"); run("relay 2 1"); run("relay 3 1");
    CHECK(f_relay[1] && f_relay[2] && f_relay[3], "three relays on\n");
    f_ms += JIG_RELAY_HOLD_MS - 1; cmd_tick();
    CHECK(f_relay[2] && f_relay[3], "still on just before 5 s\n");
    f_ms += 1; cmd_tick();
    CHECK(f_relay[1] && !f_relay[2] && !f_relay[3], "K2 and K3 off at 5 s, K1 kept\n");
    run("relay 3 1"); f_ms += 3000; run("relay 3 1"); f_ms += 3000; cmd_tick();
    CHECK(f_relay[3], "a new relay 3 1 restarts the 5 s\n");
    CHECK(run("relay 0 1") == 1 && run("relay 4 0") == 1 && run("relay 1 2") == 1 && run("relay 1") == 1, "bad relays refused\n");
    cmd_safe();
    CHECK(!f_relay[1] && !f_relay[2] && !f_relay[3] && f_mux == -1 && f_pin_mode[0] == 2, "safe: everything off\n");

    /* vload = PACKP - PACKN, the selected channel kept */
    reset();
    run("mux 4");
    f_vl = counts(7.35f / 11.0f);
    f_counts[JIG_CH_PACKN] = counts(0.02f / 11.0f);
    CHECK(run("vload") == 0 && fabs(field("v") - 7.33) < 0.003, "vload\n");
    CHECK(f_mux == 4, "vload puts the channel back\n");

    /* spi: hex in, the bytes clocked in out, upper case */
    CHECK(run("spi A00300000000") == 0 && f_spi_n == 6 && f_spi_last[0] == 0xA0 && f_spi_last[1] == 0x03, "MT6835 frame out\n");
    CHECK(has("\"rx\":\"5FFCFFFFFFFF\""), "frame in\n");
    CHECK(run("spi a0") == 0 && f_spi_last[0] == 0xA0, "lower-case hex\n");
    CHECK(run("spi A") == 1 && run("spi XY") == 1 && run("spi") == 1, "bad frames refused\n");
    char longhex[80]; memset(longhex, 'A', 66); longhex[66] = 0;
    char cmdl[90]; snprintf(cmdl, sizeof cmdl, "spi %s", longhex);
    CHECK(run(cmdl) == 1, "more than 32 bytes refused\n");

    /* smb */
    CHECK(run("smb 0x0B 0x09 2") == 0 && f_i2c_addr == 0x0B && f_i2c_cmd == 0x09 && has("\"data\":[16,17]"), "SMBus word\n");
    f_i2c_result = -1;
    CHECK(run("smb 0x0B 0x3F 2") == 1 && has("nack"), "no acknowledge\n");
    f_i2c_result = -2;
    CHECK(run("smb 0x0B 0x3F 2") == 1 && has("timeout"), "timeout\n");
    CHECK(run("smb 0x80 0x09 2") == 1 && run("smb 0x0B 0x100 2") == 1 && run("smb 0x0B 0x09 0") == 1 && run("smb 0x0B 0x09 33") == 1,
          "bad SMBus arguments refused\n");

    /* pwm */
    CHECK(run("pwm") == 0 && fabs(field("hz") - 994.2) < 0.06 && fabs(field("duty") - 0.3429) < 0.0001, "pwm\n");
    f_pwm_ok = 0;
    CHECK(run("pwm") == 1 && has("no signal"), "no signal\n");

    /* pin */
    CHECK(run("pin cal_en 0") == 0 && f_pin_mode[0] == 0 && has("\"pin\":\"cal_en\""), "cal_en low\n");
    CHECK(run("PIN AUX2 1") == 0 && f_pin_mode[2] == 1 && has("\"v\":1"), "aux2 high, any case\n");
    CHECK(run("pin aux1 z") == 0 && f_pin_mode[1] == 2, "aux1 released\n");
    CHECK(run("pin vbus 1") == 1 && run("pin aux1 2") == 1, "bad pins refused\n");

    /* parser edges */
    CHECK(run("  ID  ") == 0 && has("ST-934"), "spaces and case\n");
    CHECK(run("id\r") == 0, "trailing CR\n");
    CHECK(run("id extra") == 1, "extra words refused\n");
    CHECK(run("bad\"cmd") == 1 && !strstr(out + 8, "bad\""), "quotes in an unknown command are not echoed raw\n");
    char big[300]; memset(big, 'x', 299); big[299] = 0;
    CHECK(run(big) == 1 && has("too long"), "long line refused\n");
    CHECK(run("") == 1 && run("   ") == 1, "empty line\n");
    CHECK(run(NULL) == 1, "null line\n");

    printf("jig command tests: %d passed, %d failed\n", n_pass, n_fail);
    return n_fail ? 1 : 0;
}
