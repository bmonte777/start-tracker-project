/* ST-934 hardware layer: hal_pico.c on the board, a fake in tests/test_cmd.c on the host. */
#ifndef JIG_HAL_H
#define JIG_HAL_H
#include <stdint.h>

uint32_t hal_ms(void);
void hal_delay_ms(uint32_t ms);
/* Select analogue channel 0-31 (0-15 mux A = IDC A0-A15, 16-31 mux B = the board's own nodes); -1 = both muxes off. */
void hal_mux(int ch);
/* Mean of n conversions of ADC input 0-2, in counts (0-4095). */
float hal_adc_read(int input, int n);
void hal_relay(int k, int on);
/* Plate-side logic pins: 0 CAL_EN, 1 AUX1, 2 AUX2. mode 0 low, 1 high, 2 input (high impedance). Returns the level read back. */
int hal_pin(int which, int mode);
/* One SPI frame, CS low for its length (mode 3, 1 MHz). 0 = done. */
int hal_spi_xfer(const uint8_t *tx, uint8_t *rx, int n);
/* SMBus read: write cmd, repeated start, read n bytes from 7-bit addr (100 kHz). 0 = done, -1 = no acknowledge, -2 = timeout. */
int hal_i2c_read(uint8_t addr, uint8_t cmd, uint8_t *buf, int n);
/* Measure the PWM input over about window_ms from its edges. 0 = done, -1 = no edges. */
int hal_pwm_measure(uint32_t window_ms, float *hz, float *duty);

#endif
