/* ST-934 jig interface board: USB serial (CDC), one command line in, one JSON line out (cmd.c). */
#include <stdio.h>

#include "cmd.h"
#include "pico/stdlib.h"

void hal_init(void);

int main(void) {
    static char line[JIG_LINE_MAX + 2];
    static char out[512];
    int len = 0, overflow = 0, was_connected = 0;

    hal_init();
    stdio_init_all();
    cmd_safe();
    for (;;) {
        int connected = stdio_usb_connected();
        if (was_connected && !connected) cmd_safe();     /* the station went away: relays off, muxes off */
        was_connected = connected;
        cmd_tick();
        int c = getchar_timeout_us(1000);
        if (c == PICO_ERROR_TIMEOUT) continue;
        if (c == '\r' || c == '\n') {
            if (len == 0 && !overflow) continue;
            line[len] = 0;
            if (overflow) snprintf(out, sizeof out, "{\"err\":\"line too long\"}");
            else cmd_line(line, out, sizeof out);
            printf("%s\n", out);
            len = 0;
            overflow = 0;
        } else if (len < JIG_LINE_MAX) {
            line[len++] = (char)c;
        } else {
            overflow = 1;
        }
    }
}
