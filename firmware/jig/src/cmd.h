/* ST-934 command layer: one text line in, one JSON line out. No Pico SDK here, so the host test builds it as is. */
#ifndef JIG_CMD_H
#define JIG_CMD_H
#include <stddef.h>

#define JIG_FW_VERSION "1.0.0"
#define JIG_LINE_MAX 160

/* Run one command line; writes one JSON object (no newline) into out. Returns 0 on success, 1 when the answer is {"err":...}. */
int cmd_line(const char *line, char *out, size_t outlen);
/* Call often from the main loop: drops K2 and K3 after JIG_RELAY_HOLD_MS. */
void cmd_tick(void);
/* Everything off: both muxes, the three relays, the plate pins to input. At start-up and when the host goes away. */
void cmd_safe(void);
/* The plate set read from the ID ratio (exposed for the test). */
const char *cmd_plate(float ratio);

#endif
