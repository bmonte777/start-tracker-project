/* ST-934 command layer (board test at S1, D113). One text line in, one JSON line out, the command set of
 * hardware/production/board-jigs/README.md section 3:
 *   id                      the board and the plate set in the frame (ID ratio on mux channel 31)
 *   mux <0-31|off>          select the analogue channel (0-15 IDC A0-A15 through 1:11, 16-31 the board's own nodes)
 *   adc                     volts on the selected channel (uncalibrated; the station keeps the calibration)
 *   ishunt                  amps in the supply line (R_SH 0.1 ohm, INA181A1 x20)
 *   relay <1-3> <0|1>       K1 BOOTSEL, K2 wake pulse, K3 load; K2 and K3 drop by themselves after 5 s
 *   vload                   volts across the 10 ohm load (PACKP minus PACKN)
 *   spi <hex>               one SPI frame (MT6835: A003 + 4 bytes), answers the bytes clocked in
 *   smb <addr> <cmd> <n>    SMBus read of n bytes (1-32)
 *   pwm                     frequency and duty of the encoder PWM output
 *   pin <cal_en|aux1|aux2> <0|1|z>
 *   status, help
 * Errors answer {"err":"..."}. Written from scratch for Canopus. */
#include "cmd.h"

#include <ctype.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "hal.h"
#include "jig_pins.h"

#define ADC_SAMPLES 64
#define MUX_SETTLE_MS 2u     /* mux + buffer + 1 k / 100 nF (tau 0.1 ms) */
#define PWM_WINDOW_MS 100u

static int s_ch = -1;
static uint32_t s_mux_t;
static int s_relay[4];
static uint32_t s_relay_t[4];
static const char *const PIN_NAMES[3] = {"cal_en", "aux1", "aux2"};

static int put(char *out, size_t n, const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(out, n, fmt, ap);
    va_end(ap);
    return 0;
}

static int fail(char *out, size_t n, const char *msg) {
    snprintf(out, n, "{\"err\":\"%s\"}", msg);
    return 1;
}

/* Whole token as an integer (decimal or 0x hex) within [lo, hi]. */
static int num(const char *s, long lo, long hi, long *v) {
    char *end;
    if (!s || !*s) return 0;
    long x = strtol(s, &end, 0);
    if (*end || x < lo || x > hi) return 0;
    *v = x;
    return 1;
}

static int hexval(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    c = (char)tolower((unsigned char)c);
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    return -1;
}

static void select_ch(int ch) {
    hal_mux(ch);
    s_ch = ch;
    s_mux_t = hal_ms();
}

static void settle(void) {
    uint32_t dt = hal_ms() - s_mux_t;
    if (dt < MUX_SETTLE_MS) hal_delay_ms(MUX_SETTLE_MS - dt);
}

static float gain_of(int ch) {
    return (ch >= JIG_CH_GND_LO) ? 1.0f : JIG_DIV_GAIN;   /* ground channels and the ID ratio: no divider */
}

static float counts_to_v(float counts) { return counts / JIG_ADC_FULL * JIG_VREF; }

const char *cmd_plate(float ratio) {
    /* 10 k pull-up; plate resistor to ground: ST-931 1 k (0.091), ST-932 3.3 k (0.248), ST-933 10 k (0.500), none = open (1.0) */
    if (ratio < 0.03f) return "short";
    if (ratio < 0.17f) return "ST-931";
    if (ratio < 0.37f) return "ST-932";
    if (ratio < 0.75f) return "ST-933";
    return "none";
}

void cmd_safe(void) {
    for (int k = 1; k <= 3; k++) {
        hal_relay(k, 0);
        s_relay[k] = 0;
    }
    for (int p = 0; p < 3; p++) hal_pin(p, 2);
    hal_mux(-1);
    s_ch = -1;
}

void cmd_tick(void) {
    uint32_t now = hal_ms();
    for (int k = 2; k <= 3; k++)
        if (s_relay[k] && now - s_relay_t[k] >= JIG_RELAY_HOLD_MS) {
            hal_relay(k, 0);
            s_relay[k] = 0;
        }
}

static float read_ch(int ch) {
    int keep = s_ch;
    select_ch(ch);
    settle();
    float c = hal_adc_read(JIG_ADC_MUX, ADC_SAMPLES);
    if (keep != ch) select_ch(keep);
    return c;
}

int cmd_line(const char *line, char *out, size_t n) {
    char buf[JIG_LINE_MAX + 1];
    char *tok[8];
    int nt = 0;
    if (!line) return fail(out, n, "empty");
    size_t len = strlen(line);
    if (len > JIG_LINE_MAX) return fail(out, n, "line too long");
    memcpy(buf, line, len + 1);
    for (char *p = strtok(buf, " \t\r\n"); p && nt < 8; p = strtok(NULL, " \t\r\n")) tok[nt++] = p;
    if (nt == 0) return fail(out, n, "empty");
    for (char *p = tok[0]; *p; p++) *p = (char)tolower((unsigned char)*p);
    const char *c = tok[0];
    long a, b, m;

    if (!strcmp(c, "id")) {
        if (nt != 1) return fail(out, n, "id takes no argument");
        float ratio = read_ch(JIG_CH_ID) / JIG_ADC_FULL;
        return put(out, n, "{\"id\":\"ST-934\",\"fw\":\"%s\",\"plate\":\"%s\",\"ratio\":%.3f}", JIG_FW_VERSION, cmd_plate(ratio), ratio);
    }
    if (!strcmp(c, "mux")) {
        if (nt != 2) return fail(out, n, "mux <0-31|off>");
        if (!strcmp(tok[1], "off")) {
            select_ch(-1);
            return put(out, n, "{\"ok\":true,\"ch\":-1}");
        }
        if (!num(tok[1], 0, 31, &a)) return fail(out, n, "channel 0-31");
        select_ch((int)a);
        return put(out, n, "{\"ok\":true,\"ch\":%ld}", a);
    }
    if (!strcmp(c, "adc")) {
        if (nt != 1) return fail(out, n, "adc takes no argument");
        if (s_ch < 0) return fail(out, n, "no channel: send mux <n> first");
        settle();
        float cts = hal_adc_read(JIG_ADC_MUX, ADC_SAMPLES);
        return put(out, n, "{\"v\":%.4f,\"raw\":%.1f,\"ch\":%d}", counts_to_v(cts) * gain_of(s_ch), cts, s_ch);
    }
    if (!strcmp(c, "ishunt")) {
        if (nt != 1) return fail(out, n, "ishunt takes no argument");
        float cts = hal_adc_read(JIG_ADC_ISH, ADC_SAMPLES);
        return put(out, n, "{\"a\":%.5f,\"raw\":%.1f}", counts_to_v(cts) / JIG_ISH_GAIN / JIG_SHUNT_OHM, cts);
    }
    if (!strcmp(c, "relay")) {
        if (nt != 3 || !num(tok[1], 1, 3, &a) || !num(tok[2], 0, 1, &b)) return fail(out, n, "relay <1-3> <0|1>");
        hal_relay((int)a, (int)b);
        s_relay[a] = (int)b;
        s_relay_t[a] = hal_ms();
        return put(out, n, "{\"ok\":true,\"k\":%ld,\"on\":%ld}", a, b);
    }
    if (!strcmp(c, "vload")) {
        if (nt != 1) return fail(out, n, "vload takes no argument");
        float vp = counts_to_v(hal_adc_read(JIG_ADC_VLOAD, ADC_SAMPLES)) * JIG_DIV_GAIN;
        float vn = counts_to_v(read_ch(JIG_CH_PACKN)) * JIG_DIV_GAIN;
        return put(out, n, "{\"v\":%.3f,\"packp\":%.3f,\"packn\":%.3f}", vp - vn, vp, vn);
    }
    if (!strcmp(c, "spi")) {
        uint8_t tx[32], rx[32];
        if (nt != 2) return fail(out, n, "spi <hex bytes>");
        size_t hl = strlen(tok[1]);
        if (hl < 2 || hl > 64 || (hl & 1)) return fail(out, n, "spi: 1-32 bytes in hex");
        int nb = (int)(hl / 2);
        for (int i = 0; i < nb; i++) {
            int h = hexval(tok[1][2 * i]), l = hexval(tok[1][2 * i + 1]);
            if (h < 0 || l < 0) return fail(out, n, "spi: not hex");
            tx[i] = (uint8_t)(h << 4 | l);
        }
        if (hal_spi_xfer(tx, rx, nb) != 0) return fail(out, n, "spi failed");
        int w = snprintf(out, n, "{\"rx\":\"");
        for (int i = 0; i < nb && w + 3 < (int)n; i++) w += snprintf(out + w, n - (size_t)w, "%02X", rx[i]);
        snprintf(out + w, n - (size_t)w, "\"}");
        return 0;
    }
    if (!strcmp(c, "smb")) {
        uint8_t d[32];
        if (nt != 4 || !num(tok[1], 0x08, 0x77, &a) || !num(tok[2], 0, 0xFF, &b) || !num(tok[3], 1, 32, &m))
            return fail(out, n, "smb <addr 0x08-0x77> <cmd 0-0xFF> <n 1-32>");
        int r = hal_i2c_read((uint8_t)a, (uint8_t)b, d, (int)m);
        if (r == -1) return fail(out, n, "nack");
        if (r != 0) return fail(out, n, "timeout");
        int w = snprintf(out, n, "{\"data\":[");
        for (int i = 0; i < m && w + 5 < (int)n; i++) w += snprintf(out + w, n - (size_t)w, i ? ",%u" : "%u", d[i]);
        snprintf(out + w, n - (size_t)w, "]}");
        return 0;
    }
    if (!strcmp(c, "pwm")) {
        float hz, duty;
        if (nt != 1) return fail(out, n, "pwm takes no argument");
        if (hal_pwm_measure(PWM_WINDOW_MS, &hz, &duty) != 0) return fail(out, n, "no signal");
        return put(out, n, "{\"hz\":%.1f,\"duty\":%.4f}", hz, duty);
    }
    if (!strcmp(c, "pin")) {
        int which = -1, mode;
        if (nt != 3) return fail(out, n, "pin <cal_en|aux1|aux2> <0|1|z>");
        for (char *p = tok[1]; *p; p++) *p = (char)tolower((unsigned char)*p);
        for (int i = 0; i < 3; i++)
            if (!strcmp(tok[1], PIN_NAMES[i])) which = i;
        if (which < 0) return fail(out, n, "pin: cal_en, aux1 or aux2");
        if (!strcmp(tok[2], "0")) mode = 0;
        else if (!strcmp(tok[2], "1")) mode = 1;
        else if (!strcmp(tok[2], "z") || !strcmp(tok[2], "Z")) mode = 2;
        else return fail(out, n, "pin level 0, 1 or z");
        int v = hal_pin(which, mode);
        return put(out, n, "{\"ok\":true,\"pin\":\"%s\",\"v\":%d}", PIN_NAMES[which], v);
    }
    if (!strcmp(c, "status")) {
        return put(out, n, "{\"ch\":%d,\"relay\":[%d,%d,%d],\"ms\":%lu}", s_ch, s_relay[1], s_relay[2], s_relay[3], (unsigned long)hal_ms());
    }
    if (!strcmp(c, "help")) {
        return put(out, n, "{\"cmds\":[\"id\",\"mux\",\"adc\",\"ishunt\",\"relay\",\"vload\",\"spi\",\"smb\",\"pwm\",\"pin\",\"status\",\"help\"]}");
    }
    char msg[48];
    snprintf(msg, sizeof msg, "unknown command %.20s", c);
    for (char *p = msg; *p; p++)
        if (*p == '"' || *p == '\\' || (unsigned char)*p < 0x20) *p = '?';
    return fail(out, n, msg);
}
