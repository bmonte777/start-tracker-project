# ST-934 jig interface firmware (Raspberry Pi Pico 2)

**Version 1.0.0, 7 Dec 2026. Built and tested on the host; not yet run on a board** (ST-934 is not ordered).

The board-test station (S1, D113) talks to the jig interface board ST-934 over the Pico 2's USB serial port: **one text line in, one JSON line out**. The station app's Windows driver (`app/windows/backend/startracker_desktop/jig_station.py`) sends the lines; the simulated station (`app/shared/jigsim.js`) answers the same ones.

| Command | Answer | Notes |
|---|---|---|
| `id` | `{"id":"ST-934","fw":"1.0.0","plate":"ST-931","ratio":0.091}` | Plate set from the ID ratio on mux channel 31: ST-931 1 kΩ (0.091), ST-932 3.3 kΩ (0.248), ST-933 10 kΩ (0.500), `none` open, `short` |
| `mux <0-31\|off>` | `{"ok":true,"ch":4}` | 0–15 = IDC A0–A15 through 100 k / 10 k (1:11, 33 V full scale); 16–22 = VIN, VDUT, PACKP, MID, PACKN, +5V, +3V3 (1:11); 23–30 = ground (offset check); 31 = ID (no divider) |
| `adc` | `{"v":7.3561,"raw":913.0,"ch":4}` | Mean of 64 conversions, after 2 ms settling from the last `mux`. Uncalibrated: the station applies `station-cal.json` |
| `ishunt` | `{"a":0.09201,"raw":251.2}` | R_SH 0.1 Ω, INA181A1 × 20: 2 V per amp, 1.5 A full scale, 0.37 mA per count |
| `relay <1-3> <0\|1>` | `{"ok":true,"k":2,"on":1}` | K1 BOOTSEL to ground; K2 wake pulse on the pack terminals; K3 10 Ω load. **K2 and K3 drop by themselves after 5 s** |
| `vload` | `{"v":7.330,"packp":7.350,"packn":0.020}` | PACKP (buffered, ADC2) minus PACKN (mux channel 20) |
| `spi <hex>` | `{"rx":"00001234560F"}` | 1–32 bytes, CS low for the frame; SPI mode 3, 1 MHz (MT6835 read: `A00300000000`) |
| `smb <addr> <cmd> <n>` | `{"data":[148,28]}` | Write command, repeated start, read n (1–32) bytes; 100 kHz; `nack` or `timeout` on errors |
| `pwm` | `{"hz":994.2,"duty":0.3429}` | Edge times over 100 ms, whole periods only; `no signal` without edges |
| `pin <cal_en\|aux1\|aux2> <0\|1\|z>` | `{"ok":true,"pin":"cal_en","v":0}` | Plate-side logic pins through 1 kΩ; `z` = input |
| `status`, `help` | | |

Errors answer `{"err":"..."}`. When the USB host goes away, the relays and muxes switch off.

## Files

- `src/cmd.c`, `cmd.h`: the command layer (no Pico SDK; the host test builds it as is).
- `src/hal.h`, `src/hal_pico.c`: the Pico 2 hardware layer. `src/jig_pins.h`: GPIO use and scales.
- `src/main.c`: USB serial line reader.
- `tests/test_cmd.c`: 90 checks of the command layer against a fake hardware layer; `tests/run_tests.py` builds and runs it (with the address and undefined-behaviour sanitisers) and checks every pin and scale in `jig_pins.h` against the board generator `hardware/electronics/jig-interface/design.py` (44 checks).

## Build

Pico SDK 2.2.0 or later (built here with 2.2.0) and the Arm GNU toolchain: set `PICO_SDK_PATH`, configure `firmware/jig` with CMake and build; the result is `st934_jig.uf2` (about 79 kB). To load it: hold BOOTSEL on the Pico 2 while plugging in its USB cable, then drag the UF2 file onto the RP2350 drive that appears. The "Firmware and apps" workflow runs the host test and builds the UF2 (artifact `st934-jig-firmware`, Pico SDK 2.3.1 as the RP2354A images).
