/* ST-934 jig interface board rev A: Pico 2 GPIO use and the analogue scale.
 * Source: hardware/electronics/jig-interface/design.py (PICO_PINS, the dividers, U6 LM4040B30).
 * firmware/jig/tests/run_tests.py checks every number here against that file. */
#ifndef JIG_PINS_H
#define JIG_PINS_H

#define JIG_GP_MUX_S0    0   /* Pico pin 1  -> both CD74HC4067 S0 */
#define JIG_GP_MUX_S1    1   /* Pico pin 2 */
#define JIG_GP_MUX_S2    2   /* Pico pin 4 */
#define JIG_GP_MUX_S3    3   /* Pico pin 5 */
#define JIG_GP_MUX_ENA   4   /* Pico pin 6, U2 enable, low = on (10 k pull-up: off at reset) */
#define JIG_GP_MUX_ENB   5   /* Pico pin 7, U3 enable, low = on */
#define JIG_GP_SDA       6   /* Pico pin 9,  I2C1 SDA (SMBus to the ST-602 gauge) */
#define JIG_GP_SCL       7   /* Pico pin 10, I2C1 SCL */
#define JIG_GP_K1        8   /* Pico pin 11, relay K1: BOOTSEL to ground */
#define JIG_GP_K2        9   /* Pico pin 12, relay K2: wake pulse on the ST-602 pack terminals */
#define JIG_GP_K3       10   /* Pico pin 14, relay K3: 10 ohm load across the pack */
#define JIG_GP_PWM_IN   11   /* Pico pin 15, PWM5 B: MT6835 PWM output */
#define JIG_GP_CAL_EN   12   /* Pico pin 16 */
#define JIG_GP_AUX1     13   /* Pico pin 17 */
#define JIG_GP_AUX2     14   /* Pico pin 19 */
#define JIG_GP_MISO     16   /* Pico pin 21, SPI0 RX */
#define JIG_GP_CS       17   /* Pico pin 22, driven as a plain GPIO */
#define JIG_GP_SCK      18   /* Pico pin 24, SPI0 SCK */
#define JIG_GP_MOSI     19   /* Pico pin 25, SPI0 TX */
#define JIG_GP_ADC_MUX  26   /* Pico pin 31, ADC0: buffered mux output */
#define JIG_GP_ADC_ISH  27   /* Pico pin 32, ADC1: INA181A1 output */
#define JIG_GP_ADC_VL   28   /* Pico pin 34, ADC2: buffered PACKP divider (vload) */

#define JIG_ADC_MUX      0
#define JIG_ADC_ISH      1
#define JIG_ADC_VLOAD    2

#define JIG_VREF         3.000f  /* LM4040B30 on ADC_VREF (Pico pin 35) */
#define JIG_ADC_FULL     4095.0f
#define JIG_DIV_GAIN     11.0f   /* 100 k over 10 k: 33 V full scale */
#define JIG_SHUNT_OHM    0.100f  /* R_SH */
#define JIG_ISH_GAIN     20.0f   /* INA181A1 */
#define JIG_ID_PULLUP    10000.0f/* 10 k from VREF to ID; the plate set's resistor to ground sets the ratio */

/* Mux B (U3) channels 16-31 */
#define JIG_CH_VIN      16
#define JIG_CH_VDUT     17
#define JIG_CH_PACKP    18
#define JIG_CH_MID      19
#define JIG_CH_PACKN    20
#define JIG_CH_5V       21
#define JIG_CH_3V3      22
#define JIG_CH_GND_LO   23       /* 23-30 are tied to ground: the offset check */
#define JIG_CH_GND_HI   30
#define JIG_CH_ID       31

#define JIG_RELAY_HOLD_MS 5000u  /* K2 and K3 drop by themselves after this (a lost host never leaves the load on) */

#endif
