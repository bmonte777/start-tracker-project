# Canopus — assembly line and end-of-line test plan

Phase 8, deliverable 8. 6 December 2026, rev B 7 December 2026 (PEC run-in in the test, D110; pack gauge programming step, D109; station app and equipment prices, D108).

Two people build and test every head in Portugal: Bruno and one helper, from kits of finished parts and boards (D92). This plan sets the stations, who does what, the time each step takes, the in-process checks and the end-of-line test the head runs on itself. **Nothing here has been timed on a real head:** the screw counts come from the CAD, the test time from the simulator, and the standard times are estimates until the P1 build times each step ("Numbers pending P1", row 16).

Sources in the repo: `tools/production/assembly_line.py` (the line model, self-tested), `hardware/production/assembly/operations.csv` (every operation), `stations.csv`, `eol-limits.csv` (read from the firmware), `line.json` (read by the cost model), and the factory-test mode in `firmware/esp32s3/components/st_proto/factory.cpp` with its tests in `firmware/tests/unit/test_factory.cpp`.

## 1. Summary

| | Value |
| --- | --- |
| Operator time per head | 131 min; **151 min with a 15 % allowance** (2.52 h at the 500-head pace) |
| Split | Bruno 74.5 min, helper 76.6 min (with allowance; the board tests at S1 moved the bottleneck to the helper) |
| End-of-line test | 42.5 min of head time (13 min of checks + the 30 min PEC run-in, D110), running alone on the test stand; 6 min of operator time |
| Labour hours per head in the cost model | **3.27 h at 100, 2.52 h at 500, 2.27 h at 1,000** (was 3.0 / 2.0 / 1.5, the spec's guess; 3.22 / 2.48 / 2.23 before the board tests) |
| Output of the two people | 4.2 heads a day while learning (first 100), 5.5 at the 500 pace, 6.1 with fixtures at 1,000 |
| Working days a year needed | 24 days for 100 heads, 91 for 500, 164 for 1,000 (of about 220) |
| Effect on landed cost | +EUR 5 at 100, +EUR 12 at 500, +EUR 16 at 1,000 per head (component-set case: EUR 1,471 / 1,229 / 1,105 with equipment, fixtures, board jigs and packaging priced, 7 Dec) |

At 1,000 heads a year the two people are busy about three days in four, leaving little room for support, repairs and orders. A third person (or a bought-in battery pack: RFQ for 500 and up, D109) is the lever there.

![Line balance](../../../docs/img/08-line-balance.png)

## 2. Stations

The head moves in one direction along a U-shaped bench: kit in at one end, box out at the other. Each station has the step pictures from the P1 assembly sequence (`docs/03-mechanical-design.md`) on a screen and its own tools.

| Station | Who | Work | Operator min | With 15 % | Runs alone |
| --- | --- | --- | --- | --- | --- |
| **S1** Kit check, inserts, battery packs | helper | Scan the kits against the list; 34 heat-set inserts into the MJF body and tower (22 M3, 8 M4, 4 M5; the moulded parts arrive with theirs); build the pack: check four cells, spot-weld 16 strips, solder the pack board, program the gauge, gasket, close; pack on the charger rack (`hardware/production/packs/pack-build-plan.md`); test and program the five boards on the pogo-pin jigs ST-931/932/933 (`hardware/production/board-jigs/`, D113) | 22.4 | 25.8 | 90 min (pack charge and gauge check) |
| **S2** Cartridges, three axes | Bruno | Strain-wave component set and crossed-roller bearing into each CNC housing (D87), reducer screws criss-cross at 0.6 N·m, 60T pulley, motor plate, belt at 290 Hz (285 Hz on a 202 mm belt, D132), encoder carrier and board; turn each by hand and look at the encoder gap | 50.1 | 57.6 | — |
| **S3** Head mechanics | helper | Base and wedge (steps 1, 5), azimuth cartridge into the body, head base plate, tower with gasket, altitude cartridge, arm, roll cartridge and enclosure, roll shelf and Arca clamp (steps 3–8); route the three axis harnesses | 37.2 | 42.8 | — |
| **S4** Electronics, covers, firmware | Bruno | Mainboard to the bezel (with the two USB-C gaskets USBTJ-04 on the production board, D105), connectors, bezel and top cover with their gaskets (step 9), tray and door (step 10); write both chips and the serial number with the station script; labels | 9.1 | 10.5 | — |
| **S5** End-of-line test | Bruno | Head on the test stand, charger and test plugs in, start `factory.start` with the serial, answer six prompts, then leave it; the station app saves the report and prints the label | 5.5 | 6.3 | 42.5 min |
| **S6** Box and ship | helper | Foam, head, wedge, pack, lead, quick guide, box, label (deliverable 10) | 7.0 | 8.0 | — |

Why this split: Bruno takes the precision work (reducer component sets and belts), the electronics and the test; the helper takes the inserts, the packs, the head mechanics and the boxing. The two are then within about two minutes of each other per head (Bruno 74.5, helper 76.6 min with the board tests at S1). The test stand runs alone for 42.5 min, less than the 77 min pace of the bench, so one stand keeps up; the second stand covers re-tests and a stand being repaired.

**Where the 201 screws are:** the joint table counts 201 screws per head and wedge, 127 of them in the cartridges and on the reducer outputs. Driving them is 42 % of all operator time, which is why the 1,000-head pace assumes an electric torque screwdriver with preset clutches.

### Equipment (approved 7 Dec 2026, D108)

Priced on 7 Dec 2026 (D108): list prices with sources in `hardware/production/rfq/equipment/equipment-list.csv`, sent out as RFQ CAN-RFQ-002. One set is **EUR 4,010 excl. VAT** (about EUR 4,932 with VAT; line E26, the board-label tape of D119, added in the eighth session), +EUR 661 for the electric torque driver at 1,000 heads. It is now a tooling line of its own in the cost model, next to the ST-9xx fixtures (EUR 648, `hardware/production/fixtures/`) and the board jigs (USD 3,000 est). Bought at the P2 gate.

| Item | For | Station |
| --- | --- | --- |
| Heat-set insert press with depth stop and M3/M4/M5 tips | inserts in the MJF body and tower | S1 |
| Battery spot welder (capacitive, for 0.15 mm nickel) and a cell tester (voltage + internal resistance) | pack build | S1 |
| Charger/tester rack for 4 packs, with the gauge read over SMBus | pack charge to storage voltage and gauge check | S1 |
| Two preset torque screwdrivers, 0.3–1.2 and 1.0–5.0 N·m (electric at 1,000 heads) | every screw | S2, S3, S4 |
| Small arbor press | bushings, dowels, component sets | S2, S3 |
| Phone with a guitar-tuner app (or a belt tension meter) | belts at 290 Hz (285 Hz on a 202 mm belt, D132) | S2 |
| Two test stands: a plate with a 3/8″ stud, a 15 W port-B load lamp, a shutter tester on the 2.5 mm jack, a USB-C PD charger | end-of-line test | S5 |
| Laptop with the station app (Windows app, Factory test page); label printer with 36 mm tape (62 × 36 mm labels) | test reports, serial and QR labels | S4, S5 |
| ESD mat and wrist strap at S4 | board handling | S4 |

### In-process checks (before the end-of-line test)

| Check | Where | How | Catches |
| --- | --- | --- | --- |
| Kit complete | S1 | scan every bag | shortages before work starts |
| Insert depth | S1 | press depth stop; flush to 0.1 mm by eye | proud inserts that lift the covers off their gaskets |
| Cell match | S1 | voltage within 10 mV, resistance within 10 % before welding | pack imbalance |
| Reducer turns smoothly | S2 | turn the 60T pulley a full turn by hand | a wave generator or bearing seated wrong |
| Belt at 290 Hz (285 Hz on a 202 mm belt, D132) | S2 | tuner app, ±15 Hz | slack belt (lost motion), tight belt (motor bearing load) |
| Encoder gap | S2 | look through the carrier window: magnet centred, board square | most encoder failures the test would find later |
| Torque | S2–S4 | preset drivers; one audit per day with a torque checker | loose reducer screws |
| Gaskets present | S3, S4 | look before closing each cover | leaks (IPX4 is a P2 test) |

## 3. End-of-line test

The head tests itself: the factory-test mode is part of the normal firmware (WebSocket API 1.2, ops `factory.start`, `factory.status`, `factory.confirm`, `factory.abort`, `factory.limits`; `docs/05-firmware.md` section 6.3). The station app (the Factory test page of the Windows app, `app/ui/screens/factory.js`) starts it with the serial number, shows the prompts with Pass/Fail buttons, saves the report as JSON and PDF per serial in Documents\\Canopus factory, appends `factory-log.csv` and prints the serial label (samples in `station/`). The same code runs in the simulator, where it is tested: 37 of 37 firmware tests pass, eight of them on the factory test (two on the PEC run-in, two on the loaded sample check) (a new head passes; a reducer with 60″ wind-up fails at `lost_motion.alt`; a noisy roll encoder and an operator's "no" fail; refusals and abort work).

While it runs, the head uses a factory envelope: no payload on it, so the widest roll travel any payload allows (P1: −172° to +6°), no tripod or altitude cap, alt-az. The customer settings are put back at the end. (The simulator showed why: a roll map made only over P3's travel left the roll axis slipping past −99°.)

| # | Step | What the head does | Head time (simulator) |
| --- | --- | --- | --- |
| 1 | `power` | motor rail on at 10 V; reads pack voltage, cell balance, gauge, link, faults, rail voltage, pack temperature | 1 s |
| 2 | `charge` | waits for the USB-C PD charger on port A (prompt) | 2 s + the operator |
| 3–8 | `buttons`, `display`, `led`, `port_b`, `shutter`, `radio` | one prompt each; the operator answers yes or no (shutter: the head fires three frames into the tester) | 6 s + the operator |
| 9 | `encoders` | 5 s holding: noise on each axis, encoder flags | 6 s |
| 10 | `calibration` | the Phase 6 encoder map on each axis at 2°/s (azimuth a full turn, altitude −7° to 90°, roll −172° to +6° at altitude 0), applied and saved | 425 s |
| 11 | `range` | each axis to both travel ends and back at 8°/s: following error, 16 V rail, faults, StallGuard | 181 s |
| 12 | `lost_motion` | each axis approaches one angle from both sides with the encoder correction off: raw lost motion | 52 s |
| 13 | `tracking` | 60 s sidereal at azimuth 180°, altitude 45°: encoder-minus-command RMS | 70 s |
| 14 | `park` | parks and reports parked | 25 s |
| 15 | `pec` | PEC run-in (D110): leaves park, roll to mid-travel, altitude 30°, all three axes at the sidereal rate with PEC and the encoder correction off; records two wave-generator turns (2 × 862 s), fits 12 harmonics, saves and plays the three tables, parks | 1,780 s |
| | | **Total** | **42.5 min** |

### Limits

34 limits, read from the firmware into `eol-limits.csv` (28 for the full test, 6 for the loaded sample check). **18 are pending P1**: they are working values from the spec and datasheets until the P0/P1 measurement named in brackets ("Numbers pending P1" row) sets them. Two are recorded only.

| Item | Pass band | Basis | State |
| --- | --- | --- | --- |
| `power.pack_v` | 6.40 – 8.45 V | 2S Li-ion, 3.20–4.225 V per cell (pack shipped part-charged) | set |
| `power.cell_dv` | 0 – 0.030 V | cell balance at the gauge [9] | **pending P1** |
| `power.gauge`, `power.link` | yes | gauge answers (D79); ESP32-S3 ↔ RP2354A link up | set |
| `power.motion_faults` | none | no motion fault since power-up | set |
| `power.vmot_10` | 9.5 – 10.5 V | motor rail at its 10 V tracking set point ±5 % (the motion core faults below 8.8 V) | set |
| `power.pack_temp` | 5 – 40 °C | test room | set |
| `charge.detect_s` | ≤ 60 s | charger seen on port A | set |
| `encoders.flags` | all read | three MT6835, no ENC_BAD flag | set |
| `encoders.noise_rms` | ≤ 8.0″ | MT6835 0.0015° RMS = 5.4″, plus margin [3] | **pending P1** |
| `calibration.after_rms` | ≤ 20.0″ | what the map leaves: reducer periodic error (±20″ = 14.1″ RMS) and encoder noise (5.4″) = 15.1″ RSS [5] | **pending P1** |
| `calibration.raw_pp` | ≤ 1,100″ | twice the MT6835's ±0.07° (504″ p-p): a wrong magnet gap fails it [4] | **pending P1** |
| `range.travel` | both ends reached | each axis | set |
| `range.follow_max` | ≤ 120″ | worst encoder-minus-command at 8°/s; slip fault at 180″ [7] | **pending P1** |
| `range.vmot_16` | 15.2 – 16.8 V | 16 V slew rail ±5 % (faults below 14 V) | set |
| `range.faults` | none new | slip, stall, driver | set |
| `range.load_min` | record | lowest StallGuard reading while slewing, until P0 M7 sets a limit [7] | **pending P1** |
| `range.slew_s` | record | range-test time per axis | — |
| `lost_motion.az`, `.alt` | ≤ 20.0″ | raw, correction off; 12″ predicted, ≤ 20″ maker's figure (spec 4.5) [2] | **pending P1** |
| `lost_motion.roll` | ≤ 35.0″ | size 14: 26″ predicted [2] | **pending P1** |
| `tracking.rms_az`, `.rms_alt` | ≤ 15.0″ | 60 s, encoder noise plus reducer error, no PEC [12] | **pending P1** |
| `park.time_s` | ≤ 120 s | parked | set |

Simulator results on a new head (for scale, not a measurement): map residual 15.0 / 15.3 / 14.5″, raw non-linearity 606″ p-p (azimuth), lost motion 9.6 / 13.8 / 12.3″, tracking 5.5″ RMS on both axes, worst slew following 68″.

**PEC run-in (step 15, added 7 Dec 2026):** limits `pec.pp` ≤ 60″ and `pec.noise_rms` ≤ 8″ per axis (pending P1, row 19), no new fault in the run-in, three tables saved. In the simulator a 40″ reducer reads 39.9–41.4″ p-p with 1.3″ left by the fit; a 90″ roll reducer fails. With the encoder correction on, the simulator shows no tracking gain from PEC (the loop already holds about 2″); the real gain is measured on P1.

### Loaded sample check (D111, added 7 Dec 2026, fifth session)

The end-of-line test runs with no payload, so the clamp, the torque margin and the balance reading are only checked loaded on a sample. **Which heads:** 1 in 25 during P2 and the first 100 production heads (numbers 0001, 0026, 0051, 0076 of each batch), then 1 in 50 (0001, 0051) once those all passed; back to 1 in 25 after any failure. The station app says when a head is due, after its full test passes.

**How:** on the head that has just passed, choose the **Loaded sample check** preset (factory.start with `"loaded": true`, every standard step skipped except `power` and `park`). The head asks three times and measures the rest:

| # | Step | What happens | Head time (simulator) |
| --- | --- | --- | --- |
| 1 | `power` | as in the full test | 1 s |
| 2 | `load` | prompt: fit the payload dummy ST-904 in the clamp, mass ST-905 on its centre mark (the head switches to the P3 envelope) | 2 s + the operator |
| 3 | `balance_centre` | roll 0°, altitude 15°, `cal.balance` (±5°): reading with the mass centred (recorded: the head's own up/down asymmetry) | 15 s |
| 4 | `shift` | prompt: slide the mass to +30 mm and lock it: 3.80 kg × 9.81 × 0.030 m = 1.12 N·m of altitude unbalance | 1 s + the operator |
| 5 | `balance` | `cal.balance` again; **`balance.shift`** = this reading minus the centred one, must be ≥ 0.030 (front-heavy) | 13 s |
| 6 | `loaded_tracking` | 10 min sidereal at azimuth 180°, altitude 45°, mass still at +30 mm: RMS ≤ 15″ on both axes, no fault | 631 s |
| 7 | `unload` | prompt: take the dummy off (empty-head envelope again) | 1 s + the operator |
| 8 | `park` | parks | 25 s |
| | | **Total** | **11.5 min** on the stand, about 2 min of the operator |

**The balance limit is an estimate (pending P1, new row 20).** Through 300:1 at 70 % × 95 % efficiency, 1.12 N·m at the output is only 5.4 mN·m at the motor (× cos 15°), against about 21 mN·m of wave-generator drag. With StallGuard taken as linear up to the 0.20 N·m the altitude motor has at its run current, that moves `cal.balance`'s `imbalance` by about **0.054** (the simulator's load model gives 0.060). The limit is half of that, 0.030. Two things follow: the customer's "balanced" threshold (8 %) sits at about 1.4 N·m, between the spec's 0.58 N·m (balanced within 10 mm) and 1.95 N·m (off balance), so it is consistent with spec 2.5; but the dummy at +30 mm alone reads "balanced", which is why the check compares two readings instead of trusting the verdict. P1 measures the real reading per N·m with the dummy at −30, 0 and +30 mm.

Cost: 2 min of operator time and 11.5 min on the stand per head checked, i.e. 0.08 operator min and 0.46 stand min per head at 1 in 25. Labour per head does not change at two decimals (3.22 / 2.48 / 2.23 h before the board tests; 3.27 / 2.52 / 2.27 h with them). Simulator tests: `factory_loaded_sample_check_passes` (centred 0.000, +30 mm 0.060, loaded tracking 5.4″ RMS) and `factory_loaded_check_fails_a_head_that_cannot_feel_the_load` (a head whose reading moves by 0.010 fails at `balance.shift`; an operator "no" at `load` fails at `load.operator`); node test "the loaded sample check preset".

**Not in the test yet:** the go-to pointing check ("pending P1" row 13), IPX4 (a P2 type test, not per head), runtime (a type test).

### When a head fails

The report names the first failed item. The head gets a red tag with the report printed on it and goes on the rework shelf; Bruno looks at it at the end of the day. Typical fixes by failed item: `encoders.*` or `calibration.raw_pp` → encoder board gap or magnet (S2); `lost_motion.*` → belt tension, reducer screws (S2); `range.faults` or `range.follow_max` → harness caught, belt, motor current (S2/S3); operator steps → the part named (S4). After the fix, the test runs again with `skip` for the steps that cannot be affected (for example `{"skip":["charge","buttons","display","led","port_b","shutter","radio"]}` after a belt fix). Every report, pass or fail, is kept against the serial.

## 4. Battery pack test

Every pack is charged to storage voltage on the rack and its gauge read before it goes in a box: cell voltages within 30 mV of each other (pending P1, row 9), the gauge answering with its cycle count, state of health 100 %, and the pack board's protection not tripped. This is 2 min of operator time and 90 min on the rack, after 2 min to program and calibrate the gauge. The full pack build is in `hardware/production/packs/pack-build-plan.md` (D109). The BQ40Z50's own learning cycle (a full discharge) is not run per pack: the gauge learns in use. A sample learning cycle runs on one pack in fifty.

## 5. What the timings feed

- **Cost model** (`tools/production/cost_model.py`): `labour_hours` is now read from `line.json`: 3.27 / 2.52 / 2.27 h at 100 / 500 / 1,000 heads. Landed cost per head, component-set case: EUR 1,471 / 1,229 / 1,105 with the equipment, fixtures, board jigs and packaging priced (7 Dec; was 1,410 / 1,178 / 1,051 before the line model). Housed-unit case: EUR 1,764 / 1,480 / 1,314 (the housed units would save about 0.4 h of cartridge work; the model keeps one labour figure).
- **Capacity**: 24 / 91 / 164 working days a year for 100 / 500 / 1,000 heads.
- **The P1 build** times each step with a stopwatch; those times replace `TIMES` in `assembly_line.py`, and the cost model follows on the next run.

## 6. Pending P1

| What | Filled by |
| --- | --- |
| Every standard time in the model | P1 build, stopwatch per step (row 16) |
| 11 end-of-line limits | P0 M1, M2, M4, M5, M7, M9 and P1 T4 (rows 2–5, 7, 9, 12) |
| Loaded check: `balance.shift` ≥ 0.030 and the loaded tracking limits | P1 with the payload dummy at −30, 0 and +30 mm (row 20) |
| Whether 2°/s calibration gives the same map as 0.5°/s | P0 M5 (run both) |
| Roll map edge: P4's travel reaches +12°, 6° past the factory map (the map holds its edge value there; with the simulator's ±250″ first-harmonic encoder error that leaves about 26″, inside the 180″ slip limit) | P1, with a P4-class payload |
| Equipment prices | replies to CAN-RFQ-002 |
