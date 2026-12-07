# Phase 5 firmware — progress notes

Read this first if you are a new chat continuing Phase 5. Brief: `docs/prompts/phase-5-prompt.md`. Main document: `docs/05-firmware.md` (also Project doc `claude/06-firmware.md`).

## Branch and PR
- Branch `phase-5-firmware` from `main` at 0c3ef7e (merge of PR 8); `main` merged in again after PR 9 (D62–D63). PR 10 open against `main`: https://github.com/bmonte777/start-tracker-project/pull/10

## Decisions
Q44–Q51 approved by Bruno on 23 Nov 2026 ("Go with recommended") and recorded as D64–D71 in `docs/02-decisions-log.md` and the Project doc `claude/02-decisions-log.md`. Q42–Q43 (Phase 4) are D62–D63. No open questions from this phase.

## Stages
| Stage | State |
|---|---|
| 1 Architecture, decisions, pin header generator | done |
| 2 Bring-up firmware | done, builds; not run on hardware |
| 3 RP2354A motion | done, builds; motion core tested in the simulator |
| 4 ESP32-S3 system | done, builds (1.33 MB); not run on hardware |
| 5 Protocols | done: Alpaca, LX200, WebSocket, BLE; tested in-process and against the simulator (ConformU only in the workflow) |
| 6 Simulator and tests | done: 29/29 unit+integration, 18/18 protocol; Phase 8 (6 Dec 2026): factory-test mode `st_proto/factory.cpp`, 33/33 unit; 7 Dec 2026: PEC run-in step `pec` (D110), motion-core fix (encoder correction no longer undoes PEC: `pec_us`), 35/35 unit, 18/18 protocol, check_all 40/40; 7 Dec 2026 (fifth session): loaded sample check `factory.start {"loaded":true}` (D111, six steps), 37/37 unit, check_all 40/40 |
| 7 Release | done: workflow (not run yet: it must be on main to be started), web flasher, bundle, gauge CSV, check_all 40/40 |
| 8 Deliver | done: Docs doc "Phase 5 — Firmware" (https://claude.ai/artifact/A6iY9Ye6ca5gv9BDEiazDP), `docs/05-firmware.md`, Project `claude/06-firmware.md`, Phase 6 brief `docs/prompts/phase-6-prompt.md` = Project `claude/phase-6-prompt.md` |

Open work for the next phase or a follow-up (Phase 6 brief, deliverable 4, picks up cal/pec/job/mDNS): encoder calibration routine (cal.*), PEC training (pec.*), jobs (job.*), TLE tracking, mDNS, ConformU findings, port B 15 W PDO switching, magnetometer heading. See docs/05-firmware.md section 10.

## Phase 8: ST-934 jig interface firmware (7 Dec 2026, eighth session)
`firmware/jig/` (README there): Pico 2 firmware for the board-test station's interface board, written from scratch. Commands `id`, `mux`, `adc`, `ishunt`, `relay`, `vload`, `spi`, `smb`, `pwm`, `pin`, `status`, `help`; one JSON line per answer; K2 and K3 drop after 5 s; everything off when the USB host goes away. Builds with Pico SDK 2.2.0 (`-Wall -Wextra -Werror`, UF2 79 kB); the "Firmware and apps" workflow runs its host test and builds it (SDK 2.3.1, artifact `st934-jig-firmware`). Host test `python3 firmware/jig/tests/run_tests.py`: 90/90 command checks (fake hardware, address and undefined-behaviour sanitisers) and 44/44 pin and scale checks against `hardware/electronics/jig-interface/design.py`. Not run on a board.

## Phase 8: board-test station hooks (7 Dec 2026, ninth session)
- **Bring-up menu item H** (ESP32 `st_sys/bringup.cpp`) → RP2354A test 16 `RT_RAIL_HOLD` (`rp2354a/bringup/tests.c`, portable logic `rp2354a/motion/rail_hold.c`): holds the motor rail at 0/10/16 V for the station (ST-931 step 5); drops by itself after 120 s (max 600), on 0, on abort, or when another test starts. `rp_test_owns_rail()` covers the hold so the motion core leaves the rail alone.
- **RP2354A version line** `st_link_version_line()` (`common/src/st_link.c`): `RP2354A firmware 0.1.0 (MOTR), link protocol 1`, printed by the release image after `ota_boot_check()` and by menu item 7; `check failed: no answer on the link` when silent. `FW_MAJOR/MINOR/PATCH` moved to `rp_app.h`; the bring-up `RT_INFO` uses them.
- **Console:** `sdkconfig.defaults` now has the console on UART0 (115 200, J5 pads) with the USB-serial/JTAG as the secondary output; the menu reads keys from both (`uart_read_bytes(UART_NUM_0)` + USB). The USB pins are untouched (D69).
- Tests: unit 43/43 (+6 in `tests/unit/test_bringup.cpp`), check_all 40/40. The "Firmware and apps" workflow (run 47931520392) built the RP2354A images, both ESP32-S3 images and all apps with the changes: all jobs green. Not run on hardware.

## Build environment notes (for the next chat)
- Pico SDK 2.3.1, arm-none-eabi-gcc 13.2 (Ubuntu package `gcc-arm-none-eabi`).
- ESP-IDF v5.5.6: `dl.espressif.com` is blocked from the build workspace; tools come from GitHub, Python env needs `idf_tools.py install-python-env --no-constraints`.
- Pins: never type them; run `firmware/common/tools/gen_board.py` (it checks the schematic model against the hand-off).
