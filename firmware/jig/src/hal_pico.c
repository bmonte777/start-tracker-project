/* ST-934 hardware layer on the Raspberry Pi Pico 2 (RP2350), Pico SDK. Pins: jig_pins.h. */
#include <string.h>

#include "hal.h"
#include "jig_pins.h"

#include "hardware/adc.h"
#include "hardware/gpio.h"
#include "hardware/i2c.h"
#include "hardware/spi.h"
#include "pico/stdlib.h"

#define JIG_SPI spi0
#define JIG_I2C i2c1

static const uint PLATE_PINS[3] = {JIG_GP_CAL_EN, JIG_GP_AUX1, JIG_GP_AUX2};
static const uint RELAY_PINS[4] = {0, JIG_GP_K1, JIG_GP_K2, JIG_GP_K3};

void hal_init(void) {
    const uint outs[] = {JIG_GP_MUX_S0, JIG_GP_MUX_S1, JIG_GP_MUX_S2, JIG_GP_MUX_S3, JIG_GP_K1, JIG_GP_K2, JIG_GP_K3, JIG_GP_CS};
    for (unsigned i = 0; i < sizeof outs / sizeof outs[0]; i++) {
        gpio_init(outs[i]);
        gpio_put(outs[i], outs[i] == JIG_GP_CS);          /* CS idles high, relays off */
        gpio_set_dir(outs[i], GPIO_OUT);
    }
    gpio_init(JIG_GP_MUX_ENA);
    gpio_put(JIG_GP_MUX_ENA, 1);
    gpio_set_dir(JIG_GP_MUX_ENA, GPIO_OUT);
    gpio_init(JIG_GP_MUX_ENB);
    gpio_put(JIG_GP_MUX_ENB, 1);
    gpio_set_dir(JIG_GP_MUX_ENB, GPIO_OUT);
    for (int i = 0; i < 3; i++) gpio_init(PLATE_PINS[i]);   /* inputs until asked */

    adc_init();
    adc_gpio_init(JIG_GP_ADC_MUX);
    adc_gpio_init(JIG_GP_ADC_ISH);
    adc_gpio_init(JIG_GP_ADC_VL);

    spi_init(JIG_SPI, 1000 * 1000);
    spi_set_format(JIG_SPI, 8, SPI_CPOL_1, SPI_CPHA_1, SPI_MSB_FIRST);   /* MT6835: SPI mode 3 */
    gpio_set_function(JIG_GP_SCK, GPIO_FUNC_SPI);
    gpio_set_function(JIG_GP_MOSI, GPIO_FUNC_SPI);
    gpio_set_function(JIG_GP_MISO, GPIO_FUNC_SPI);

    i2c_init(JIG_I2C, 100 * 1000);                                       /* SMBus 100 kHz; 4.7 k pull-ups on the board */
    gpio_set_function(JIG_GP_SDA, GPIO_FUNC_I2C);
    gpio_set_function(JIG_GP_SCL, GPIO_FUNC_I2C);

    gpio_init(JIG_GP_PWM_IN);
    gpio_set_dir(JIG_GP_PWM_IN, GPIO_IN);                                /* 4.7 k pull-down on the board */
}

uint32_t hal_ms(void) { return to_ms_since_boot(get_absolute_time()); }

void hal_delay_ms(uint32_t ms) { sleep_ms(ms); }

void hal_mux(int ch) {
    gpio_put(JIG_GP_MUX_ENA, 1);                         /* break before make: both off first */
    gpio_put(JIG_GP_MUX_ENB, 1);
    if (ch < 0 || ch > 31) return;
    gpio_put(JIG_GP_MUX_S0, ch & 1);
    gpio_put(JIG_GP_MUX_S1, (ch >> 1) & 1);
    gpio_put(JIG_GP_MUX_S2, (ch >> 2) & 1);
    gpio_put(JIG_GP_MUX_S3, (ch >> 3) & 1);
    sleep_us(1);
    gpio_put(ch < 16 ? JIG_GP_MUX_ENA : JIG_GP_MUX_ENB, 0);
}

float hal_adc_read(int input, int n) {
    uint32_t sum = 0;
    adc_select_input((uint)input);
    (void)adc_read();                                     /* first conversion after a switch is discarded */
    for (int i = 0; i < n; i++) sum += adc_read();
    return (float)sum / (float)n;
}

void hal_relay(int k, int on) {
    if (k >= 1 && k <= 3) gpio_put(RELAY_PINS[k], on ? 1 : 0);
}

int hal_pin(int which, int mode) {
    uint p = PLATE_PINS[which];
    if (mode == 2) {
        gpio_set_dir(p, GPIO_IN);
    } else {
        gpio_put(p, mode);
        gpio_set_dir(p, GPIO_OUT);
    }
    sleep_us(10);
    return gpio_get(p) ? 1 : 0;
}

int hal_spi_xfer(const uint8_t *tx, uint8_t *rx, int n) {
    gpio_put(JIG_GP_CS, 0);
    sleep_us(1);
    int r = spi_write_read_blocking(JIG_SPI, tx, rx, (size_t)n);
    sleep_us(1);
    gpio_put(JIG_GP_CS, 1);
    return r == n ? 0 : -1;
}

int hal_i2c_read(uint8_t addr, uint8_t cmd, uint8_t *buf, int n) {
    int r = i2c_write_timeout_us(JIG_I2C, addr, &cmd, 1, true, 25000);
    if (r == PICO_ERROR_GENERIC) return -1;
    if (r < 0) return -2;
    r = i2c_read_timeout_us(JIG_I2C, addr, buf, (size_t)n, false, 25000 + 1000 * n);
    if (r == PICO_ERROR_GENERIC) return -1;
    return r == n ? 0 : -2;
}

/* Edge timestamps by polling (the core does nothing else while a command runs): whole periods only, so the duty is exact
 * to about 1 us per period, averaged over every period in the window. */
int hal_pwm_measure(uint32_t window_ms, float *hz, float *duty) {
    uint64_t end = time_us_64() + (uint64_t)window_ms * 1000u;
    int last = gpio_get(JIG_GP_PWM_IN);
    uint64_t first_rise = 0, last_rise = 0, fall = 0, high_us = 0;
    int periods = 0;
    while (time_us_64() < end) {
        int v = gpio_get(JIG_GP_PWM_IN);
        if (v == last) continue;
        uint64_t t = time_us_64();
        if (v) {
            if (first_rise && fall > last_rise) {
                high_us += fall - last_rise;
                periods++;
            }
            if (!first_rise) first_rise = t;
            last_rise = t;
        } else if (first_rise) {
            fall = t;
        }
        last = v;
    }
    if (periods < 2) return -1;
    float period = (float)(last_rise - first_rise) / (float)periods;
    *hz = 1e6f / period;
    *duty = (float)high_us / (float)(last_rise - first_rise);
    return 0;
}
