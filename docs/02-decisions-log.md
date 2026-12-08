# Star Tracker Project — Decisions Log

Approved decisions, newest last. Every later phase must follow these unless Bruno changes them.

## 20 Nov 2026 — Phase 1 decisions (approved: "go with your recommendations")

| # | Topic | Decision |
|---|---|---|
| D1 | Product type | 3-axis motorised head (Azimuth → Altitude → Roll), Polaris / Asterra class |
| D2 | Drive train | Strain-wave (harmonic) reducers on all 3 axes: size 17 on altitude, size 14 on azimuth and roll, each fed by a NEMA 17 stepper through a 3:1 GT2 belt (about 300:1 overall). **Azimuth changed to size 17 by D17** |
| D3 | EQ mode | Built-in latitude wedge, so 300–600 mm lenses can track on a single axis |
| D4 | Rated payload | 7 kg (reference rig: Sony A7R V + Sony 200–600 ≈ 3.0–3.2 kg) |
| D5 | Lens range | Main target up to 300 mm; 600 mm usable with some drift that can be corrected |
| D6 | Camera control | v1 from the app (tablet or PC over USB-C, as Bruno's current app does); the head's hardware is ready for onboard camera control in v2 |
| D7 | Head interface | Small OLED + 4 buttons + status LED with a red night mode |
| D8 | Battery | Sealed, tool-free swappable 2S2P Molicel P50B 21700 pack (7.2 V, about 10 Ah, about 72 Wh) with BMS and fuel gauge; runs and charges from USB-C PD; USB-C PD output to power the camera |
| D9 | Sealing | IPX4 for the prototype, IPX6 for production |
| D10 | Electronics | ESP32-S3 for connectivity + a separate real-time motion MCU (RP2350 or STM32G4, final choice in Phase 2), 3× TMC2209, 3× MT6835 output encoders, IMU + magnetometer, GPS, RTC |
| D11 | Protocols | ASCOM Alpaca (Telescope + Rotator) and LX200 served by the head itself; WebSocket JSON for the apps; BLE for setup |
| D12 | Software | Firmware and apps written from scratch (no ogecko code). Bruno's own Benro-Polaris-Controller code (camera, plate solver, Holy Grail, Night, Blue Hour UI) may be reused. Apps for Android + Windows |
| D13 | Repairability | One hex-key set, M3/M4/M5 screws only, axis cartridges (4 screws + 1 plug), JST-GH connectors, standard bearings, belts and cells, QR codes to the maintenance guide |
| D14 | Repo | github.com/bmonte777/start-tracker-project (not variousapps) |
| D15 | Prototype equipment | Bruno owns no 3D printer or CNC. Plan: buy an enclosed printer with a heated chamber for printed parts (recommended: Bambu Lab H2S; cheaper options in the Phase 1 reply); get aluminium parts CNC-machined by a service (JLCCNC, or Xometry Europe for EU-based shops); use MJF PA12 / PA12-CF from a service for final-quality printed parts |
| D16 | Retail price | Not set yet. Phase 2 builds a cost model (1 / 100 / 1,000 units) to set it |

## 20 Nov 2026 — Phase 2 decisions (approved: "Approve all")

The reasoning and numbers are in `docs/02-engineering-spec.md`. The label in brackets is the item's name in that spec.

| # | Topic | Decision |
|---|---|---|
| D17 | Azimuth reducer size (CR1, changes D2) | Size 17 on azimuth instead of size 14. In EQ-wedge mode the azimuth axis carries up to 17.6 N·m at 7 kg, above the size-14 average-torque limit of 11 N·m. Sizes are now: azimuth 17, altitude 17, roll 14 |
| D18 | Reducer format (Q1) | Hollow-shaft housed units with crossed-roller output bearing: Laifual LHT-17-100-U-III (azimuth, altitude), LHT-14-100-U-III (roll). Encoder reference tube and cables run through the bore |
| D19 | Where the electronics sit (Q2) | Battery, boards and azimuth motor above the azimuth bearing: unlimited azimuth, no slip ring |
| D20 | Roll geometry (Q3) | Roll axis parallel to the lens axis and 130 mm from it for a lens on its foot; L-shaped shelf with Arca clamp |
| D21 | Wedge range (Q4) | Tilt 0–75° (latitudes 15–90° N and S), fine adjust 34′ per turn, locks flat for alt-az |
| D22 | Motion MCU (Q5) | Raspberry Pi RP2354A (RP2350A with 2 MB flash, A4 stepping). Closes the open choice in D10 |
| D23 | Motor and belt (Q6) | StepperOnline 17HE15-1504S on all axes; 20T:60T GT2, 9 mm wide, 200 mm closed belt. **Azimuth motor changed by D32** |
| D24 | Metal parts on prototype P1 (Q7) | Altitude arm and roll shelf CNC-machined in 6061 from the first prototype |
| D25 | Brake (Q8) | None. Low-battery park at 5 % and end-stop bumpers |
| D26 | Slew speed in the cold (Q9) | 8°/s down to 0 °C, 6°/s at −20 °C. **Cold limit to be re-checked under D33 in Phase 4** |
| D27 | Power chips (Q10) | BQ25792 + TPS25751D (port A), TPS25752A + TPS55288 (27 W camera port B), TPS61288 (12 V), TPS62932 (3.3 V), BQ40Z50-R2 in the pack. The BQ25792 / TPS25751D pairing is to be confirmed in Phase 4. **Motor rail raised to 16 V by D33** |
| D28 | Weight target (Q11) | Prototype P1 ≤ 6.1 kg, production ≤ 5.1 kg, weight-cutting pass in Phase 8. First approved as 5.8 kg and 4.9 kg; restated after the size-17 azimuth (D17) added 0.3 kg, and confirmed with D32. Revision C of the spec predicts 6.08 kg and 5.34 kg, so production depends on the Phase 8 pass |
| D29 | Printer, dryer, services (Q12) | Bambu Lab H2S + AMS HT; JLCCNC for aluminium, JLC3DP for MJF PA12, Xometry Europe as backup |
| D30 | Arca clamp on the prototype (Q13) | Buy a standard 60 mm clamp |
| D31 | Roll travel with long lenses (Q14) | Accept 155° of travel (+5° to −150°) with the 200–600 on its foot for prototype P1; study a wider payload offset or a raised roll axis in the Phase 3 CAD |

**D17 follow-up, done 20 Nov 2026:** revision B of the spec reran the calculations, mass budget, cost model and parts list with size 17 on azimuth (two ST-202, one ST-201).

## 20 Nov 2026 — Phase 2 follow-up decisions (approved: "Continue with recommendations")

| # | Topic | Decision |
|---|---|---|
| D32 | Azimuth motor (Q15, changes D23) | 48 mm StepperOnline 17HS19-2004S1 on azimuth only (part ST-214); altitude and roll keep the 38 mm 17HE15-1504S. Same mount, +110 g, about €3.50 more per head. At −20 °C a 7 kg load in the EQ extreme had a margin of 0.84 at 8°/s and 1.08 at 6°/s with the 38 mm motor; it has 1.23 and 1.51 with the 48 mm motor, so the cold limit of D26 holds for every load |

The restated weight target was confirmed in the same reply and is recorded in D28. Revision C of the spec carries D32 through the calculations, mass budget, power budget, cost model and parts list.

## 21 Nov 2026 — Phase 3 decisions

| # | Topic | Decision |
|---|---|---|
| D33 | Motor rail voltage (Q16, changes D27) | Motor rail raised from 12 V to 16 V, still from the TPS61288 boost converter (rated to 18 V). Lifts the 7 kg cold-slew margin at 8°/s from about 1.2 to about 1.6, so the 6°/s cold limit of D26 may be dropped. No mechanical part changes. The rerun of `phase2_calcs.py`, the power budget and the D26 review belong to Phase 4. Approved by Bruno: "yes, it can be 16V" |
| D34 | Roll axis offset (Q17, D31 study) | Roll axis 23 mm further from the azimuth axis (X 135.5 instead of 112.5). Roll travel +10° toward the tower to −145° away with the 200–600 on its foot; worst-case azimuth torque 19.45 N·m, 2.0× under the 39 N·m limit. Approved: "Yes, move it 23 mm" |
| D35 | Weight changes for P1 (Q21, changes D28) | Make W1–W5 to bring P1 to about 6.8 kg (mount without payload): body and tower walls 2.0 mm (W1) and printed in MJF PA12 by JLC3DP (W2); ribbed pockets under ST-302 and ST-303 (W3); 6061 encoder tubes (W4); Sunwayfoto DDC-60i clamp, 71 g (W5). Also 7075 aluminium screws for the reducer-to-housing joints and deeper pockets in ST-301 and ST-313. The cartridge housings stay PAHT-CF for torsional stiffness. Approved: "Make the changes to reach 6.8 kg". Payload rating stays 7 kg (D4); further weight options are open with Bruno |
| D36 | Arca clamp fixing (Q18, exception to D13) | One 3/8"-16 × 12 coin-slot screw (ST-330) fixes any standard clamp. Approved: "go with your recommendations" |
| D37 | Roll shelf cantilever (Q19) | 30 mm from the roll output face to the clamp centre instead of 75 mm. Approved: "go with your recommendations" |
| D38 | Wedge layout (Q20, refines D21) | Raised hinge with the latitude arcs hanging below it, two M5 clamp knobs, M3 tangent screw at R31 mm giving about 55′ per turn instead of 34′. Approved: "go with your recommendations" |

## 22 Nov 2026 — Phase 3 rev C decisions

| # | Topic | Decision |
|---|---|---|
| D39 | Removable wedge (Q21 option, changes D21 and D38) | The wedge comes off without tools: the head stands on a new head base plate (ST-303, Ø75 disc with its own pressed 3/8"-16 bushing) and sits on the wedge top plate (ST-331) on two Ø4 dowels (ST-333), held by one 3/8"-16 × 10 coin-slot screw from below (ST-332). For alt-az nights the wedge stays at home and the head screws straight onto any tripod. Head alone 6.21 kg, wedge 0.62 kg, both together 6.83 kg (the interface adds about 30 g). Approved: "I will go with the removable wedge" |
| D40 | Payload envelopes instead of one reference lens (refines D4, D31, D34) | The design is checked against five generic payloads, not one lens: P1 mirrorless + standard zoom on an L-plate (1.55 kg), P2 70-200 f/2.8 on its collar (1.95 kg), P3 150-600 class lens on its foot (3.75 kg), P4 72 mm refractor + astro camera (2.70 kg), P5 90 mm refractor at the full 7 kg. Each is balanced on the altitude axis within the clamp's reach, and swing, roll travel, tripod clearance (wedge on and off) and loads are reported for each. Roll limits are set per payload in the firmware. Direction from Bruno: "This tracker is not just for me and my gear". Approved: "Yes, the 5 payloads do cover almost all gear" |
| D41 | No further weight cutting for P1 (closes the options left open by D35) | P1 stays at 6.21 kg for the head alone and 6.83 kg with the wedge. Titanium screws, a 2S1P battery, a pocketed arm and shelf, and a size-14 azimuth reducer are not taken. The production weight pass of D28 (Phase 8) is not affected. Approved: "No more weight cutting" |

The FE 200-600 foot-height question is closed by D40: the design no longer depends on one lens.

## 22 Nov 2026 — Phase 4 decisions (approved: "Go with all recommendations")

The reasoning and numbers are in `docs/04-electronics.md` and `docs/calc/phase4_calcs.py`.

| # | Topic | Decision |
|---|---|---|
| D42 | Slew speed in the cold (Q22, changes D26) | 8°/s over the whole −20 to +40 °C range; the 6°/s cold limit is dropped. At 16 V (D33) and with the Phase 3 geometry (D34), a 7 kg load in the EQ extreme at −20 °C has a margin of 1.48 at 8°/s and 1.50 at 6°/s, so slowing down no longer helps. The firmware still lowers the slew speed by itself if StallGuard reports a high load |
| D43 | Two-level motor rail (Q23, refines D33) | The TPS61288 makes 16 V for slews and 10 V for tracking and holding, switched by one pin (VM_SEL, low = 10 V). On 16 V the drivers cannot regulate the small tracking currents: the StealthChop floor is 0.15 A on the 38 mm motors and 0.25 A on azimuth; on 10 V it is 0.10 A and 0.16 A |
| D44 | 5 V rail (Q24, extends D27) | A TPS563201 buck (3 A) supplies PP5V of both PD controllers: 5 V / 3 A on port B and the cable supply. The TPS25752A needs it; TI's own evaluation board has a separate 5 V converter |
| D45 | Inrush and reverse polarity (Q25) | A P-FET switch with soft start (MOTOR_PWR_EN) sits in front of the boost: 1.5 A inrush instead of about 62 A, and a true off for the motor rail. A second P-FET at the pack input blocks a reversed bench supply |
| D46 | Motor thermistor (Q26) | A 10 k B3950 bead on two wires, taped to the motor case and soldered to two pads on the cartridge board. A chip thermistor on the board would sit 58 mm from the motor; its footprint stays on the board, not fitted |
| D47 | Cartridge plug pinout (Q27) | JST-GH 15-way, the same at both ends: 1–2 phase A1, 3–4 phase A2, 5 GND, 6 CS, 7 SCK, 8 MOSI, 9 MISO, 10 thermistor, 11 +3.3 V, 12–13 phase B1, 14–15 phase B2. Wired by phase, not by lead colour: the 38 mm and 48 mm motors use different colours for the same phases (D32 check) |

D27 is confirmed: the TPS25751 datasheet lists the BQ25792 among the chargers its firmware drives.

## 22 Nov 2026 — Phase 4 follow-up decisions

| # | Topic | Decision |
|---|---|---|
| D48 | Encoder chip-to-magnet gap (Q29) | The encoder board stays where Phase 3 put it; carriers ST-212 and ST-216 are not changed. The gap is 0.81–0.82 mm with the real chip package, under the MT6835 datasheet's 1.0 mm minimum, so the encoder error is measured on the P0 bench (bring-up Stage D) before anything is changed. Approved: "Continue as it is" |
| D49 | USB-C sockets on the prototypes (Q30) | Upright GT-USB-7051A (LCSC C2843970), not sealed, about 1.5 mm proud of the bezel face. A sealed socket is looked at later if needed. Approved: "leave it unsealed for the prototype" |

## 22 Nov 2026 — Phase 4 mainboard decisions (approved: "Go with recommendations and continue")

| # | Topic | Decision |
|---|---|---|
| D50 | Battery rail on the mainboard (Q36) | The pack pads stay at the lower right, so no harness and no printed part changes. The rail crosses the board as one copper area 4.6 mm wide and about 94 mm long (about 10 mΩ: 0.36 W and 60 mV at the pack's 6 A limit); on the six-layer board of D51 it lies on inner layer 3 and both outer faces are free |
| D51 | Mainboard build (Q37) | Six layers instead of four, with filled and capped vias (via-in-pad), which JLCPCB makes at no extra charge from six layers up. Stack: front face signal, power, two signal layers, ground, inner face signal. The vias to the planes sit in the pads of the small parts; outline, parts and placement do not change. Reason: on four layers 98 of about 950 connections could not be closed in three router runs |

## 23 Nov 2026 — Phase 4 open questions (approved: "Q28-Q41 - proceed with recommendations")

| # | Topic | Decision |
|---|---|---|
| D52 | Clock backup (Q28) | Seiko MS621FE rechargeable cell (about three months) instead of the 0.1 F capacitor (about two days) |
| D53 | Buttons (Q31) | TS-1187A (1.5 mm tall); the four printed button caps grow by 2 mm |
| D54 | GNSS antenna (Q32) | Active patch on a coax lead (U.FL socket on the board), flat under the top cover |
| D55 | Shutter socket (Q33) | Panel-mount 2.5 mm jack in the bezel, through a 9 mm cut-out in the mainboard, wired to plug J12 |
| D56 | Status light (Q34) | Three single-colour 0603 LEDs behind the light pipe instead of one RGB package |
| D57 | Battery lead (Q35) | Soldered to two pads on the mainboard, with an in-line XT30 |
| D58 | Battery board fixing in the pack (Q38; printed parts ST-605 and ST-612) | A rib 7 mm wide with a 1.7 mm groove on the floor of the lower shell and one under the roof of the upper shell; the board's bottom and top edges sit 2 mm deep in them, no screws. To give the ribs a printable wall on the cell side (1.45 mm), the board stands 1.6 mm behind the cell holder instead of 0.6 mm. In the CAD since 23 Nov |
| D59 | Pack light pipe and button (Q39; printed part ST-611) | The pipe ends 2.0 mm before the board, with a flat boss over the button 0.3 mm from its top (switch 1.5 mm tall), and slides 0.3 mm in its window to press it. A flange behind the wall keeps it in; a TPU lip 0.5 mm thick, printed onto the flange, closes the window. In the CAD since 23 Nov |
| D60 | Wire passages in the pack (Q40; printed part ST-606) | A notch 6 × 3 mm at mid-height on the left and right edge of both cell holders: PACK+ on one side; PACK−, the three bus wires, the middle tap and the thermistor leads on the other. In the CAD since 23 Nov |
| D61 | Inner copper of the mainboard (Q41) | 1 oz inner layers instead of JLCPCB's standard 0.5 oz: the battery rail on inner layer 3 then has about 10 mΩ instead of 20 mΩ (0.36 W instead of 0.72 W at the pack's 6 A limit). A small surcharge on the bare boards |

## 23 Nov 2026 — Phase 4 width-check decisions (approved: "Q42 and Q43 - Continue with your recommendation")

| # | Topic | Decision |
|---|---|---|
| D62 | Narrow pins in the mainboard's power-path width check (Q42) | Three places are accepted as they are, each written into the check (`POWER_PATHS` in `mainboard/design.py`) with its own allowance instead of the standard 0.8 mm: the VBUS pins of both USB-C sockets (0.3 mm wide, between the shell pins and the CC and data pins), where wide copper may begin within 1.5 mm of the row A pins and within 2.9 mm of the row B pins, which reach it through the row A pin opposite (each pin carries a quarter of the port current, 0.75 A at 3 A); and pad 25 of the port B converter TPS55288, under the package and reached through pin 21 (TI's own land pattern), within 1.1 mm |
| D63 | Ends of a power path (Q43) | Pins that only sense or supply the chip itself are not ends of a power path: the charger's input path ends at its two VBUS pins (2 and 3), not at the sense pin VAC2 (8); pin 7 of the boost converter TPS61288 (its own supply, a few milliamps) is not an end of the motor-rail input |

Reported here because they change the layout, not the circuit (23 Nov): the port A controller is turned by 180° so that its two power pins face east; the charger and its coil moved 3 mm east, with the coil above the chip; the port B output switch (Q2, Q3) stands at the west edge, 2.6 mm from the controller; the motor switch Q6 and the boost coil L5 moved next to each other east of the boost converter; the sense resistor R23 stands right below the port B converter; the shutter opto-coupler U26 is on the front face behind plug J12; the port B memory chip U8 moved to the upper left. The inner power layer carries, besides 3.3 V and the system and motor rails, one area each for the two USB VBUS rails, the charger input, the port B output and 5 V.

Later the same evening, while finishing the mainboard (layout only, no circuit change): the port B controller U6 moved 1 mm further east, which leaves the port B switch Q2–Q3 about 3.6 mm from its pin row; on both USB-C sockets the four data vias moved into the data pads (the socket's footprint forbids front-face copper just beyond those pins); C2–C4 of the charger sit on the front face at the charger's under-chip vias. The mainboard passes both checks (design rules: 0 errors, 0 open; power-path widths: 17 of 17) with Q42 and Q43 as recommended.

## 23 Nov 2026 — Phase 5 firmware decisions (approved: "Q44–Q51 - Go with recommended")

The reasoning is in `docs/05-firmware.md` sections 2 and 3.

| # | Topic | Decision |
|---|---|---|
| D64 | Toolchains and language (Q44) | ESP-IDF 5.5 (C++17) on the ESP32-S3, Pico SDK 2.3 (C11) on the RP2354A. Motion logic, maths and protocol handlers are portable C/C++, so the PC simulator builds the same source. Rust not taken (its BLE, HTTP and OTA stacks are less mature) |
| D65 | RP2354A core and PIO split (Q45) | Core 1 runs only a hard 1 kHz motion tick (profiles, tracking, PEC, step planning, and the 5 Hz encoder correction inside it). Core 0 runs the link, the 1 kHz encoder reads, the driver UART, safety and the ADC. PIO0: one state machine per axis playing "N steps in this millisecond" segments. PPS and LINK_SYNC edges time-stamped in a GPIO interrupt. Core 1 owns the motion state; the cores share data only through a single-producer queue and sequence-locked blocks |
| D66 | Link protocol (Q46) | UART0 at 921 600 baud; COBS frames of type, sequence, payload (≤ 240 B) and CRC-16/CCITT-FALSE; the messages of spec 7.1 (STATE at 100 Hz, SETPOINT at 10 Hz, heartbeats at 10 Hz, 500 ms = link lost); head time in µs steered by the GNSS 1 PPS; a LINK_SYNC pulse every second followed by the time of that edge, fitted over 16 pairs on the RP2354A |
| D67 | Closed loop and encoder calibration (Q47) | Steppers driven open-loop with PEC (the gear train is the fine control). Encoders give the absolute position at power-up, a 5 Hz lost-motion correction with a ±2″ deadband (1″/s while tracking, 30″/s while holding) and slip detection at 0.05°. Calibration: each axis is mapped once against motor steps over its travel (harmonics 1–8 of the output angle plus a 0.5° residual grid). The MT6835's own self-calibration is not used (it needs ≥ 25 rpm for 64 turns) |
| D68 | Mount models and pointing (Q48) | Internal frame = the head's own axis angles; matrix kinematics with the wedge tilt and the IMU level. Alt-az (roll de-rotates the field, served as the Alpaca Rotator) and EQ on the wedge (azimuth = hour angle, altitude = declination, roll = framing). Saemundsson refraction scaled by pressure and temperature; a seven-term pointing model (IA, IE, CA, NP, AN, AW, TF) fitted by least squares; J2000 ↔ JNow with IAU 1976 precession, IAU 1980 nutation and annual aberration |
| D69 | Updates and recovery (Q49) | Two ESP32 OTA slots with rollback; the ESP32 keeps the last good RP2354A image and rewrites it over SWD if the RP2354A does not answer after an update; one `.stfw` bundle for both processors; the ESP32 never takes its USB pins away from the built-in USB-serial/JTAG, so the web flasher can always recover it; no secure boot on prototypes |
| D70 | PD controller configuration (Q50) | Each controller's configuration is written into its EEPROM once (bring-up Stage C, 4CC `FLad`/`FLwd`/`FLvy`); the ESP32 also keeps both images (pd_cfg partition) and loads them over I²C (`PBMs`/`PBMc`) if a controller starts in patch-wait mode |
| D71 | Small defaults (Q51) | Access point "StarTracker-XXXX" with a password shown on the OLED; mDNS `startracker.local`; BLE pairing with a 6-digit passkey on the OLED; settings in NVS; Alpaca on port 32323 (and 80), LX200 on TCP 4030 |

## 23 Nov 2026 — Phase 6 app decisions (approved: "Approve Q44–Q57")

Q44–Q51 in the same reply confirm D64–D71 above. The app reasoning is in `docs/06-apps.md` section 2.

| # | Topic | Decision |
|---|---|---|
| D72 | App native shells (Q52) | Same technology as Benro-Polaris-Controller: Android = native Java app with the shared UI in a WebView (Chaquopy dropped, the driver is gone); Windows = Tauri 2 window + Python 3.13 backend (PyInstaller), reusing the Sony WPD camera code and the plate solver. The shared UI is plain HTML/CSS/JS modules with no build step, bundled as app assets on Android and served by the backend on Windows |
| D73 | Where jobs run (Q53) | The head moves, the app shoots. Motion jobs run on the head (`job.*`: poses for panoramas, path-lapse, astro dither); shutter-port jobs run on the head alone and survive the phone sleeping or losing Wi-Fi. USB-camera jobs run their exposures in the app; the head waits at each frame for `job.ack` and, if the app goes quiet, pauses with tracking kept and never moves on blind |
| D74 | Plate solving (Q54) | Bruno's hinted solver on both platforms (offline, wide fields); ASTAP `astap_cli` on Windows for long lenses, with its D05 database downloaded once from the app; on Android a deeper catalogue (Tycho-2 to about mag 10.5) added to the hinted solver for 300–600 mm. No online solver |
| D75 | Discovery and connection (Q55) | Search order: last head used → mDNS → Alpaca discovery UDP 32227 → the head's access point 192.168.4.1, confirmed by `GET /startracker/v1/info` (also served on the Alpaca port), which gives the WebSocket address. BLE only for first Wi-Fi set-up and emergency stop/park. On link loss the app reconnects (1, 2, 5, 5 … s) and catches up with `hello`; head jobs carry on, USB jobs pause at the next frame with the head tracking |
| D76 | API 1.1 additions (Q56) | Made on both sides: `hello`, `limits.get`, `faults.get` / `faults.clear`, `health.get`, `pec.*`, `job.*`, `cal.status` and `cal.encoder.*`, `cal.balance`, `update.status`, `seq` on state events, the `state` op answered with its `id`, `POST /startracker/v1/op`, CORS for the apps' pages, the service UUID in the BLE scan response |
| D77 | App defaults (Q57) | App name "Star Tracker", id `pt.brunomonte.startracker`, installed alongside the Benro app; Android 10+ and Windows 10/11 x64; a fixed signing key in the repo; angles in degrees and arcseconds |

## 23 Nov 2026 — Phase 6 continuation (approved: "Yes to Q58 and Q59")

| # | Topic | Decision |
|---|---|---|
| D78 | Persistent head data (Q58) | The fault log, the three PEC tables and the three encoder maps are kept in files in the ESP32's `storage` partition (LittleFS) instead of NVS or RAM, so they survive a restart; settings stay in NVS. `faults.get` reports `persistent: true` on the head |
| D79 | Battery health to the apps (Q59) | The power task passes the gauge's cycle count, state of health and both cell voltages to the Head; `health.get` reports them (`battery.cycles`, `soh_pct`, `cells_v`) and the Health screen shows them |

## 24 Nov 2026 — Phase 7 order decisions (Bruno's answers to Q60–Q66)

The reasoning is in `docs/07-prototype.md`, sections "Questions" and "Findings".

| # | Topic | Decision |
|---|---|---|
| D80 | Printed parts (Q60, changes D15 and D29) | No printer is bought: every printed part of P0 and P1 is ordered from JLC3DP. The cartridge housings ST-210 and ST-211 are FDM PA12-CF (JLC3DP's nearest material to the PAHT-CF of D35); the body, tower, bezel and carriers are MJF PA12. Materials for the parts drawn in ASA, TPU and PETG are chosen at the P1 order. Bruno: "No, I will outsource this job" |
| D81 | P0 bench rig (Q61) | P0 is built in the real azimuth body ST-310 as P1 assembly steps 2–4, standing on a tripod or a 3/8"-16 bolt through ST-303's socket. Body, motor and mainboard (on the bezel ST-315) turn together; only the bench-supply and USB leads leave the axis. No new fixture. Approved: "Go as recommended" |
| D82 | Reducers for P0 (Q62) | Two LHT-17-100-U-III are bought now and both measured on P0; the better unit goes on azimuth, the other on altitude. The LHT-14 is bought after P0 test T2. Approved: "OK" |
| D83 | First board order (Q63) | ST-501: 5 bare, 2 assembled; ST-520: 5 assembled (P0 1, P1 3, spare 1); ST-602: 2 assembled, in the P1 order. If the clock U23 or the GNSS U24 is out of stock at upload, those pads stay empty and the parts are fitted by hand later. Approved: "OK" |
| D84 | Part numbers in the board order files (Q64) | ST-520 U1: LCSC C2984637 (now listed as the MT6835GT-A10K variant) → C2932578, MPN MT6835GT-STD-R. ST-501 U6: TPS25752ARSMR (not orderable) → TPS25752ASRSMR, the only orderable TPS25752A, in the same 32-pin RSM package; pins checked one by one against the datasheet table. No layout change. Applied in the BOMs, models, `design.py`, `catalog.py`, `costs.py` and the Phase 4 doc. Approved: "Approved" |
| D85 | 60T pulley ST-205 (Q65) | Laifual's LHT-17/14-100-U-III drawing is asked for with the quote; ST-205's bolt pattern is then corrected from it (shown to Bruno first) and the pulley ordered as a configured GT2 pulley or from JLCCNC. Approved: "OK" |
| D86 | Bench tools (Q66) | Bruno owns none: the tools wave of the order plan buys the whole bench kit (supply, multimeter, scope, soldering and hot-air station, PD tester, Debug Probe, TC2030 cable, USB-UART adapter, crimper, torque drivers, dial indicator and base). Answer: "None" |

## 24 Nov 2026 — Phase 8 production decisions (Bruno: "Q67-Q72 - Approved recommendations")

The reasoning and numbers are in `docs/08-production.md`, sections "Decisions", "Production process per part" and "Weight and spec budgets".

| # | Topic | Decision |
|---|---|---|
| D87 | Reducers in production (Q67, refines D18 for production) | The production cartridges are designed for hollow strain-wave component sets (circular spline, flexspline, wave generator) in our own CNC housings with a bought crossed-roller output bearing. Quotes are asked for both these sets and the housed LHT units (Laifual, Leaderdrive, Honpine, KOFON, Hansheng, Goldgun; 100 / 500 / 1,000 sets). The choice is confirmed at the P2 gate from the measured periodic error. The bearing must reach the housed units' moment stiffness (6.4 × 10⁴ N·m/rad size 17, 3.6 × 10⁴ size 14, spec 3.4). The customer interface of a cartridge (4 + 4 screws, one plug, D13) does not change. P0/P1 keep the housed LHT units (D18, D82) |
| D88 | Production processes (Q68) | Cartridge housings ST-210/211 in CNC 6061 from P2 on, at every volume. Body and tower ST-310/311 in MJF PA12 at 100 heads; MJF, CNC and moulded PA66-GF30 re-quoted with the 1,000 order. Bezel, tray, door, top cover, pack shells, roll enclosure, carriers and cell holders in MJF PA12 at 100 and injection-moulded from aluminium tools at 1,000 (PC/ABS or ASA for covers, PA66-GF30 for carriers and cell holders, clear PC for the light pipe). TPU buttons, guides and bumpers stay printed. Gaskets become die-cut silicone/EPDM or O-ring cord (groove changes). Metal parts stay CNC 6061 up to 1,000 heads |
| D89 | Sealing in production (Q69, confirms D9, changes D49 for production) | Design for IPX6; IPX4 signed off on P2; IPX6 tested on the first production sample. ST-501 gets sealed USB-C receptacles in its production revision (footprint change); P0/P1 keep the open GT-USB-7051A of D49 |
| D90 | Scarce chips (Q70) | No board change. TPS25751DREFR: buffer stock of 110 for the first 100 heads as soon as a franchised distributor has stock, a scheduled order ≥ 12 weeks ahead for 1,000, no brokers; TPS25750 only as an emergency fallback after checking its charger list for the BQ25792. GNSS alternate MAX-M10M-00B (same MAX footprint; the active antenna of D54 supplies the LNA), after a pin-table and antenna-bias check. Clock RV-3028-C7 bought from JLCPCB stock (C3019759), QA grade as alternate. TMC2209-LA and MT6835GT-STD-R get a stock check and buffer buy with the board RFQ |
| D91 | Production weight target (Q71, changes D28) | Production head alone ≤ 5.1 kg; the removable wedge (0.62 kg) is extra, ≤ 5.75 kg together. Estimate with D87: 5.11 kg head alone, 5.73 kg with the wedge |
| D92 | Final assembly (Q72) | Heads are assembled and tested in Portugal by Bruno and one helper, from kits of finished parts and boards; the cost model uses Portugal as the landing point |

## 24 Nov 2026 — Phase 8 tolerance stack-up decisions (Bruno: "Recommend and implement")

Questions Q73–Q76 came from the stack-ups in `hardware/production/tolerances/stackups.md` (`tools/production/tolerance_stackups.py`). Bruno answered on 24 Nov: ST-303 "order as drawn for P0"; the part and production fixes "recommend and implement"; altitude seal "narrower seal on housing face".

| # | Topic | Decision |
|---|---|---|
| D93 | ST-303 in the P0 order (Q73) | The P0 ST-303 is ordered as drawn (rev C): the bench uses neither the V-ring nor the wedge dowels. The P1 order takes ST-303 rev D |
| D94 | V-ring fitted widths and wedge dowels, P1 and production (Q74) | ST-303 rev D: V-ring shoulder at Z 37.5 (was 39.8), VA-75 fitted width 9.0 (B1 9.0 ± 1.2). Dowel holes: one 4 E7 round hole at 11.25° and one 4 E7 × 6 radial slot at 191.25° (were 2 × 4 H7 on 4 m6 dowels, −0.012…+0.008 mm). ST-313 rev D: VA-65 back support widened to R36 (axial support ≥ d1 + 0.5c); the 1 mm seat recess that was approved could not be made, because the clamp's end sits on the shelf face, so the roll fitted width stays 6.0 (inside 7.0 ± 1.0 at nominal, 0.15 mm under at worst case). ST-313 +28 g |
| D95 | Altitude seal (Q75) | The VA-80 cannot fit the 2.5 mm between arm and tower, and a seal on the 80 mm seat cannot get past the tower's Ø84 opening (R42). The fix: a smaller seal on a new, smaller seat on the arm hub (for example a VA-65 size on a 65 mm seat, outside the R31 output flange). Its lip runs on the reducer's fixed front face inside the opening, 6.0 mm from the arm face. The seal is chosen from a supplier table and shown to Bruno before the arm (ST-312) or tower (ST-311) changes |
| D96 | Encoder in production (Q76) | Encoder board seated chip-side down on three pads machined in the CNC housing and located by two pins; nominal chip-to-magnet gap 1.5 mm (worst case 1.08–1.92); tube flange 28 h7 in a 28 H7 seat; magnet seat 6.00 +0.02/0; tube length and seat depth called out ±0.03/±0.05. P1 keeps D48 |
| D97 | 60T pulley in production (Q76) | Pulley bore a light press on the wave-generator stub (run-out ≤ 0.03 mm, spec 3.5) |
| D98 | Housing seals in production (Q76, details D88/D89) | 3.0 mm O-ring cord in 2.15 mm deep grooves with hard stops, screws ≤ 40 mm apart, instead of the 1 mm flat gaskets (squeeze 15–30 % worst case). The customer can still open covers with the hex keys; the cord stays in its groove |
| D99 | Bezel window in production (Q76) | 45° chamfer through the 3 mm bezel around the OLED window, so the edge that limits the view is 2 mm from the glass instead of 5 mm: every pixel reads from 39° off-axis at nominal and 18° at worst case (without it: 18° and 6°) |

## 24 Nov 2026 — Phase 9a decisions (Bruno's answers to Q77–Q80)

Bruno's direction for the name: no names tied to Portugal; the name must come from space or astronomy.

| # | Topic | Decision |
|---|---|---|
| D100 | How far the new name goes in the code (Q78) | Visible names only, changed together in one firmware + app release once the name is chosen: app name, OLED splash, Wi-Fi access point and BLE name prefix, head name, mDNS host name, update file name. The app id `pt.brunomonte.startracker` (D77), the API paths `/startracker/v1/…` (D75, D76) and the mDNS service type `_startracker._tcp` stay. The change is shown to Bruno before it is made. Approved: "Visible names only" |
| D101 | Website look (Q79) | "Night observatory": near-black navy #0B1020, warm white #EDE6D8, one amber accent #E8A23A, serif headings (Georgia / Iowan Old Style), system sans body text, CAD renders on dark. Night mode is red #FF3B30 on black and nothing else (D7). Approved: "Night observatory" |
| D102 | Product name (Q77) | **Canopus** — the second-brightest star and the guide star spacecraft star trackers lock onto. Chosen from round 3 of the shortlist (`docs/09a-name-shortlist.md`) after Bruno set the rule: space or astronomy names only, nothing tied to Portugal. Domain checks are Bruno's, after the choice. Approved: "Canopus" |
| D103 | Canopus in the firmware and apps (Q80, applies D100) | App name, Windows window and installer "Canopus"; OLED splash "Canopus"; Wi-Fi access point and BLE name "Canopus-XXXX" (apps look for the prefix `Canopus-`); head name "Canopus"; mDNS `canopus.local`; LX200 product name "Canopus"; Alpaca server "Canopus", devices "Canopus head" and "Canopus roll axis"; update file `canopus-update.stfw`, release artifact `canopus-release`; photo, shot-log and data folders "Canopus"; simulator "Canopus-SIM". Unchanged: app id `pt.brunomonte.startracker`, API paths `/startracker/v1/…`, mDNS service `_startracker._tcp`, code comments, package and build names, and the P0 bring-up firmware banner. Tests after the change: firmware 29/29, protocol 18/18, app 40/40, Windows backend 36 passed. Approved: "Yes, apply it now" |

## 6 Dec 2026 — Phase 8 altitude seal (Bruno: "Q81 approved")

The reasoning and numbers are in `docs/08-production.md` ("What the stack-ups found", item 1) and `hardware/production/tolerances/stackups.md`; figure `docs/img/08-alt-seal-d95.png`.

| # | Topic | Decision |
|---|---|---|
| D104 | Altitude seal (Q81, applies D95) | V-ring type A **VA-65** (Trelleborg/Forsheda V-65A: shaft 63–68, d 58, c 5.0, A 5.5, B 9.0, counterface to d1 + 15 = Ø80, fitted width B1 7.0 ± 1.0), the same seal as roll ST-219 (ST-218 is now that part). It sits on a Ø65 h11 seat ring machined on the arm hub around the reducer output flange (bore Ø62.4, 5.5 long), its back face in a 1.0 ± 0.05 mm pocket R32.5–R38.5 in the arm face; the lip runs on the reducer's fixed front face inside the tower's Ø84 opening. Fitted width 7.0 mm (worst case 6.85–7.15). ST-312 becomes rev D (8.4 g lighter); the tower ST-311 is unchanged, its pad now a 2.5 mm labyrinth. The reducer face's flatness and finish are asked in RFQ CAN-RFQ-001. Applies to P1 and production. Approved: "Q81 approved" |

## 6 Dec 2026 (third session) — Phase 8 USB-C, driver part number, covers at 500 (Bruno: Q82–Q84 "Approve")

The reasoning and numbers are in `docs/08-production.md`, sections "Sealed USB-C sockets" and "Production cost model"; figure `docs/img/08-usbc-fit.png`.

| # | Topic | Decision |
|---|---|---|
| D105 | Sealed USB-C socket and bezel, production (Q82, applies D89) | **GCT USB4725-03-C + silicone gasket USBTJ-04** (IP67, 6.55 mm, 24 pads at 0.50 pitch, shell slots and pegs at the GT-USB-7051A positions; 5 A, 48 V, 20,000 cycles) at J3 and J4 of the production ST-501. Same-footprint second sources: Amphenol LTW UC-00PFFT-QF7001, Stewart SS-52400-012, Kycon KUSBV67X. Board: new footprint, D4 and R21 moved clear of the body, hand tracks at both sockets redrawn, re-routed and checked (ERC, DRC, power paths) to the Phase 4 standard. As built (6 Dec, night): four test points had to move as well (TP12, TP15, TP20, TP21); ST-501 rev B in `hardware/electronics/mainboard-prod/`, ST-315 rev D in `hardware/production/drawings/`. Bezel ST-315 (production): openings 9.14 × 3.36 R1.43, a raised seal land around each opening (height set from the first P2 parts), a 1.0 mm recess about 27 × 7.5 around both ports. P0 and P1 keep the GT-USB-7051A (D49). Approved: "Approve" |
| D106 | TMC2209 part number (Q83) | LCSC **C2150710** (TMC2209-LA-T on reel) replaces C465949 (tray) in the P0 order files, the order plan, the ST-501 BOM, `catalog.py` and the production parts list. Same chip, no layout change. 11,089 at LCSC and 20,095 in the JLCPCB parts library on 6 Dec 2026. Approved: "Approve" |
| D107 | Covers at 500 heads (Q84, extends D88) | At 500 heads the covers are injection-moulded from aluminium tools, as at 1,000 (break-even 407 heads); MJF PA12 stays at 100. Approved: "Approve" |

## 7 Dec 2026 (third session, after the night's work) — Phase 8 line equipment, battery packs, PEC (Bruno: Q85–Q87 "Approve"; routed ST-501 rev B approved)

The reasoning is in `docs/08-production.md`, section "Assembly line and end-of-line test", and `hardware/production/assembly/assembly-line-plan.md`. Bruno also approved the routed ST-501 rev B board (pictures `docs/img/08-st501-prod-usbc.png`, `08-st501-prod-board.png`); its fab files are in `hardware/electronics/fab/st-501-prod/`.

| # | Topic | Decision |
|---|---|---|
| D108 | Line equipment (Q85) | The station equipment list of the assembly line plan, section 2, is approved (insert press, spot welder and cell tester, pack charger rack, two preset torque screwdrivers, arbor press, two test stands, laptop and label printer). It is priced in an equipment RFQ; bought at the P2 gate, not before. Approved: "Approve" |
| D109 | Battery packs (Q86) | Packs are built in-house (spot welding at S1) for P2 and the first 100 heads; for 500 heads and up an RFQ goes to two EU pack assemblers, and the cheaper landed pack wins. Cells, ST-602 board and shell stay our design either way; the pack stays tool-free and sealed (D13). Approved: "Both" |
| D110 | PEC training (Q87) | PEC is trained at the factory: an unattended 30 min run-in after the end-of-line test records PEC on all three axes at once at a constant rate and saves it on the head; the run-in also catches early failures. Needs a firmware change (PEC while moving at constant rate, three axes at once). The customer can still retrain PEC in the app. Approved: "Factory" |

## 7 Dec 2026 (fifth Claude Code session) — Phase 8 loaded sample check, serials and labels (Bruno: Q88 and Q89 "Approve both")

The reasoning is in `docs/08-production.md`, section "Station app, equipment, packs and fixtures" (Q88, Q89), and the build of the loaded check in section "Loaded sample check, board jigs, packaging and the P2 pilot".

| # | Topic | Decision |
|---|---|---|
| D111 | Loaded sample check (Q88) | A loaded sample check with the payload dummy ST-904/905 runs on 1 head in 25 during P2 and the first 100 production heads (numbers 0001, 0026, 0051, 0076 of each batch), then 1 in 50 once those all passed, and back to 1 in 25 after any failure. On a head that has just passed the full test: fit the dummy with the mass centred, `cal.balance`, mass to +30 mm, `cal.balance` again (the difference must read front-heavy), 10 min of sidereal tracking under the tracking limit, dummy off, park. The dummy is also used in the P2 type tests. As built: `factory.start {"loaded":true}` in the firmware (six steps), the "Loaded sample check" preset in the station app. Approved: "Approve both" |
| D112 | Serial numbers and labels (Q89) | Heads `CAN-<batch>-<nnnn>`: batch `P2` for the pilot, then year and month (`CAN-2701-0042` = January 2027, head 42). Packs `CANPK-<batch>-<nnnn>`, with the batch and number of the head they are boxed with. Labels 62 × 36 mm, black on white laminated 36 mm tape (Brother TZe-261), serial and QR code, as built in the station app. Approved: "Approve both" |

## 7 Dec 2026 (sixth Claude Code session) — Phase 8 board tests, pack in the box, P2 pilot (Bruno: Q90–Q94 "Approve all")

The reasoning is in `docs/08-production.md`, section "Loaded sample check, board jigs, packaging and the P2 pilot" (Q90–Q94), and `hardware/production/pilot/README.md`.

| # | Topic | Decision |
|---|---|---|
| D113 | Board tests (Q90) | Every mainboard, encoder board and battery board is tested at S1, in-house, on our own pogo-pin jigs ST-930–934 (EUR 1,169, +130 s per head), for P2 and the first 500 heads. A function-test quote from JLCPCB is asked with the 1,000-head board order. Approved: "Approve all" |
| D114 | Pack in the box (Q91) | The pack ships fitted inside the head, at storage charge; the quick-start card says so. The box and foam insert of deliverable 10 stay as drawn (no pack pocket). Approved: "Approve all" |
| D115 | P2 batch (Q92) | The P2 pilot is six heads, CAN-P2-0001 to -0006: 0001 reference (kept as the golden sample), 0002 water and transit, 0003 climate and 500 h endurance, 0004–0006 field use; 7 packs and 8 boxes. Approved: "Approve all" |
| D116 | Loaded check in P2 (Q93) | The loaded sample check (D111) runs on all six P2 heads; from the first production head it follows D111 (1 in 25, then 1 in 50). Approved: "Approve all" |
| D117 | Field use (Q94) | P2 heads 0004–0006 are lent for 6 weeks to three outside users, each with a different payload class (P1/P2, P3, P4/P5), with an issue form and the end-of-line test on return; afterwards they can be sold as ex-demo after a full test. Approved: "Approve all" |
| D118 | Graphic system (Q97) | Every project graphic (website, apps, guides and PDFs, diagrams, charts, render and drawing styling, packaging, labels; not the device) follows one system, **"Turned"**: bead-blast #E3E4E2 ground, panels #F3F3F1, ink #23262A, gunmetal #2B2E33, titanium #8D939A, one accent anodised violet #5B3F9E; Instrument Sans for text and numbers (Inter fills in ′ ″), JetBrains Mono for code only; the only ornament is concentric lathe-facing rings. Apps: Day (bead-blast), Night (gunmetal, default) and Red (D7). Night stays red #FF3B30 on black only (D7). Replaces D101 "Night observatory", the "Blue Hour" look taken over from Benro-Polaris-Controller under D12 (its code may still be reused), the "Workshop" guide look and the old figure colours. Single source: `tools/style/turned.py`; guide: `docs/style/canopus-style-guide.pdf`. Chosen from twelve directions (`docs/style/graphics-directions.html`). Approved: "Go Ahead with Turned" |

## 7 Dec 2026 (eighth Claude Code session) — Phase 8 board serials, T10/T11 gear, working book (Bruno: Q95, Q96 and Q98 "Approve")

The reasoning is in `docs/08-production.md`, section "Board test page, box label, foam RFQ and the P2 test kit" (Q95–Q96), and `docs/book/README.md` (Q98). Q97 became D118 in the seventh session.

| # | Topic | Decision |
|---|---|---|
| D119 | Board serials (Q95) | Every board tested at S1 is keyed by the JLCPCB 2D code printed on it where the order has one; otherwise the station prints a 24 × 12 mm label `ST501-<batch>-<nnnn>` (`ST520-`, `ST602-`), batch as the head's (D112), black on white laminated 12 mm tape (Brother TZe-231, equipment line E26) in the E20 label printer. The board serial goes into the head's report when the board is fitted. Approved: "Approve both" |
| D120 | T10/T11 test gear (Q96) | The fan (Trotec TTV 4500 S), BA16 anemometer, heated-box parts (ITC-308, 150 W ceramic emitter, XPS board) and UNI-T UT325 thermocouple logger, EUR 483, are bought with the P1 order (wave 3) and reused in P2. Approved: "Approve both" |
| D121 | Working book (Q98) | The working book `docs/book/canopus-working-book.pdf` stays as built: A4, printed both sides, one volume (the print shop may split it into two binders); it leaves out hand-off prompts, progress notes, code, Gerber and drill files, CNC duplicates of drawings, the website study and the bench logger. Rebuilt with `tools/book/build_book.py` after any document, drawing or plan changes, edition raised when the content changed. Approved: "Approve as built" |

## 8 Dec 2026 (tenth Claude Code session) — Phase 8 deliverable 2 before the reducer drawings (Bruno: Q99 "Yes")

| # | Topic | Decision |
|---|---|---|
| D122 | Deliverable 2 before the reducer reply (Q99) | Deliverable 2 (DFM revisions, STEP, A4 drawings with GD&T) starts now on the parts that do not touch the reducers: covers, bezel, battery door, handle, wedge. One part is done end to end and shown first (ST-331 wedge top plate, production rev D, 8 Dec 2026), then the rest in the same form. The reducer reply then changes only the cartridge parts. Approved: "Yes (Recommended)" |

## 8 Dec 2026 (eleventh Claude Code session) — press clamp (Bruno: Q100 "Approve 603-M")

| # | Topic | Decision |
|---|---|---|
| D123 | Press clamp for the ST-930 frame (Q100) | The board-jig press frame ST-930 rev B uses a **Destaco 603-M** straight-line (push-pull) clamp: 31.8 mm plunger travel, 2,670 N holding, EUR 74.37 at Partao, in stock on 8 Dec 2026. It replaces the DE201 vertical hold-down clamp of rev A (Destaco 201-U: 440 N, 15.9 mm under the bar), which cannot drive the platen's 30 mm stroke. The upright ST-930-8 has ±8 mm slots and the coupling ST-930-7 takes up the rest on the plunger thread; check the retracted/extended lengths against Destaco's STEP when it can be downloaded. Approved: "Approve 603-M (Recommended)" |

## 8 Dec 2026 (eleventh Claude Code session) — deliverable 2, covers and seals (Bruno: Q101–Q104 as recommended)

| # | Topic | Decision |
|---|---|---|
| D124 | Handle (Q101) | No handle in production. The head is carried by the tower and arm, as on P1; the box foam holds it. D122's "handle" is dropped from deliverable 2. Approved: "No handle (Recommended)" |
| D125 | Top cover seal layout (Q102, applies D98) | ST-319 rev D: 12 M3 screws (was 8) along the cover edge, at most 40 mm apart; the 3.0 mm cord runs in a groove inside them and bends round each screw pad, so no screw hole is inside the seal. A 1.0 mm moulded rim (the old gasket's thickness) is the hard stop, so the top face does not move. The body ST-310 gets, in its production revision, a wider ledge under the rim (its top opening about 10 mm smaller each side) and the 12 insert bosses. Approved: "Approve (Recommended)" |
| D126 | Bezel seal (Q103, the one exception to D98) | ST-315 keeps its size, openings and six screws. It seals with a die-cut closed-cell silicone foam gasket, 1.6 mm, squeezed to 1.0 mm by a hard-stop rim on the bezel edge (replaces the printed TPU ST-327). Reason: the cord needs about 13 mm of ledge round the screws; the body end face has 4 mm above and below the board opening, which cannot shrink because the board goes in through it. Approved: "Foam gasket (Recommended)" |
| D127 | Battery door seal (Q104) | ST-318 seals radially: a short plug on the door carries the 3.0 mm cord in a radial groove and is pushed into a smooth sealing collar in the body opening (made with the body's production revision); the two snap hooks only hold the door. Tool-free, as on P1. Approved: "Radial seal (Recommended)". **8 Dec 2026, while drawing: does not fit** (3.5 mm of body under the opening; the tray is wider than a plug bore). Q105 (pending) proposes the bezel's foam seal instead |


Also 8 Dec 2026: D98's groove depth is corrected from 2.15 to **2.27 ± 0.08 mm**, as stack-up row S12b-FIX already used (2.15 reaches 32.8 % squeeze at worst case; 2.27 gives 16.1–28.9 %).

## 8 Dec 2026 (twelfth Claude Code session) — battery door seal (Bruno: Q105 "Approve"; the six drawings of the eleventh session and the working book Edition 5 "all fine as read")

| # | Topic | Decision |
|---|---|---|
| D128 | Battery door seal (Q105, replaces D127) | ST-318 rev D seals like the bezel (D126): a die-cut closed-cell silicone foam gasket ST-325 rev D, 1.6 mm (Rogers BISCO HT-800 or equal), squeezed to 1.0 mm inside a 1.0 × 1.0 hard-stop rim on the door edge; door 66 mm wide. Two top hooks pass through the opening and catch behind its top edge; two bottom tongues hook into a groove under the body (ST-310 rev D); rev C's hook slots in the body wall go. Still tool-free: tongues in, swing up, press. D127's radial seal is dropped: there is 3.5 mm of body under the opening and the tray is wider than a plug bore. P1 keeps rev C. Approved: "Approve (Recommended)" |

## 8 Dec 2026 (thirteenth Claude Code session) — pack seals and the next two RFQs (Bruno: Q106–Q108 "Approve all three"; the ten drawings of the twelfth session and the working book Edition 6 "all fine as read")

| # | Topic | Decision |
|---|---|---|
| D129 | Battery pack shell seal (Q106; the pack exception to D98) | The pack shells ST-605/612 rev D seal with die-cut closed-cell silicone foam **ST-610 rev D**, 1.6 mm (HT-800 or equal), squeezed to 1.0 mm inside a 0.8 × 1.0 hard-stop rim on the upper shell, as the bezel and door (D126, D128). D98's cord would need a 7.2 mm land; the walls are 2.4 mm with the cells 0.65 mm inside them, so a wider land overhangs the cells and each shell tool would need four 100 mm lifters. The blade connector ST-608 moves into a closed window in ST-605 (split raised 2.5 mm), sealed with a neutral-cure RTV silicone bead **ST-614**. Approved: "Approve all three (Recommended)" |
| D130 | Pack light-pipe window seal (Q107) | The clear PC light pipe ST-611 rev D has no TPU lip (that needs a two-shot tool). Its window is sealed from outside by a printed polyester overlay **ST-613 rev A** (0.21 mm, hardcoated PET + acrylic PSA, in a 0.3 mm recess); the finger presses through it onto the pipe. Approved: "Approve all three (Recommended)" |
| D131 | Next RFQs while nothing arrives (Q108) | Two RFQs are written from the drawings: **CAN-RFQ-006** moulded parts (aluminium tools, from 500 heads; parts at 500 and 1,000 a year) and **CAN-RFQ-007** motors, pulleys, belts and the Arca clamp (the 60T pulley listed "drawing to follow", D85). Approved: "Approve all three (Recommended)" |

Open: Q109 and Q110 (answered 8 Dec 2026, fourteenth session: D132, D133 below).

## 8 Dec 2026 (fourteenth Claude Code session) — belt length and the next two RFQs (Bruno: Q109, Q110 as recommended; nothing sent, ordered or measured; CAN-RFQ-006, -007 and the working book Edition 7 "all fine as read")

| # | Topic | Decision |
|---|---|---|
| D132 | Belt length (Q109; adds to D23) | Either Gates PowerGrip GT3 2MGT 9 mm belt may be fitted: **200 mm** (100 teeth, D23; North American list, 200-2MGT-09) or **202 mm** (101 teeth; European list, 202-2MGT3-9). The 202 mm belt moves the motor 1.0 mm (centre distance 58.6 → 59.6 mm) inside the ±3.0 mm of the ST-207 slots; nothing else changes. Tension stays 14 N per span: the tuner reads **about 290 Hz** on a 200 mm belt (57.2 mm span, 291 Hz calculated) and **about 285 Hz** on a 202 mm belt (58.3 mm span, 286 Hz). P0/P1 keep the 200 mm belts of the order plan. Approved: "Yes, allow 202 mm (Recommended)" |
| D133 | CNC-parts and boards RFQs (Q110) | Two more RFQs are written while nothing arrives: **CAN-RFQ-008** CNC parts (ST-331, ST-302, ST-305 ×2, ST-301, ST-304 rev D; first-article report; JLCCNC, Xometry Europe and Portuguese CNC shops; the cartridge housings ST-210/211 join it with the reducer drawings) and **CAN-RFQ-009** boards (ST-501 rev B, ST-520 rev A, ST-602 rev A turnkey, with the D90 scarce-chip buffer; JLCPCB, Exatronic, HFA and AISLER in reserve). Approved: "Yes, write both (Recommended)" |

Found while writing CAN-RFQ-009 (8 Dec 2026): TPS25751DREFR, MT6835GT-STD-R and RV-3028-C7 show **no stock** at LCSC or DigiKey. TPS25751: DigiKey expects 3,000 on 7 Oct 2027, TI.com out of stock. MT6835: 850 at LCSC on 24 Nov, now 0; DigiKey refuses backorders. RV-3028: DigiKey expects stock 7 May 2027.

Open: Q111 (answered 8 Dec 2026, fifteenth session: D134 below).

## 8 Dec 2026 (fifteenth Claude Code session) — scarce chips for P1 (Bruno: Q111 "Yes, as written"; nothing sent, ordered, measured or quoted; CAN-RFQ-008, -009 and the working book Edition 8 "all fine as read"; 0.6.0 builds not installed yet)

| # | Topic | Decision |
|---|---|---|
| D134 | Broker exception for P1's scarce chips (Q111; exception to D90) | For **the prototypes only** (the P0+P1 lines of the order plan, which Q111 named as P1's), the 2 TPS25751DREFR, 5 MT6835GT-STD-R and 2 RV-3028-C7 may come from a broker (independent distributor), **only if** a search of every franchised distributor and the makers' own stores finds none in stock when P1 is ordered. Broker parts are checked on arrival (marking, date code, package under a loupe against the datasheet drawing) and proven on the board at bring-up before the board counts as good (bring-up companion). P2 and production keep D90: franchised sources only, no brokers. Approved: "Yes, as written (Recommended)" |

Search done 8 Dec 2026 (`hardware/bom/p1-scarce-chips.md`): no franchised stock of any of the three. TPS25751DREFR: Mouser could not be read (78 on 1 Nov; 12,000 due 15 Jan 2027), DigiKey 7 Oct 2027; TPS25751ADREFR fits the pads but needs its own configuration image and has no stock either. MT6835GT-STD-R: 0 everywhere, DigiKey takes no backorders; samples asked from MagnTek and Ineltek; broker Win Source (28,430 shown). RV-3028-C7: Micro Crystal's free-sample form (5 pcs) is the genuine route; DigiKey QA 30 Apr 2027, QC 7 May 2027. **The MT6835 blocks P0** (the ST-520 cartridge board needs it); the other two do not.

Open: Q112 (answered 8 Dec 2026, eighteenth session: D135 below). Weight study `hardware/production/weight/README.md`: the wedge set was booked at 0.633 kg; three bookkeeping errors (coin screw ST-332 counted twice, hinge pin booked at 41 g instead of 31.3 g, stainless DIN 464 thumb screws booked at 8–9 g instead of the catalogue 16.7–18.7 g) put it at **0.647 kg**, head + wedge **5.787 kg** against D91's 5.75. Accu, the P1 source of ST-306/308/309, marks its stainless DIN 464 range discontinued and out of stock. **Recommended:** ST-306 ×2 → Ganter GN 421-M5-25-NI, ST-308 ×2 → GN 421-M5-15-NI (black polyamide knob d4 19, stainless stud), ST-309 stays stainless DIN 464 M3 × 25; wedge set 0.599 kg, head + wedge **5.739 kg**; at most +EUR 3.9 per head; no drawing changes. Alternatives: thinner ribs and a titanium pin (still 17 g over), or restate D91 at 5.79 kg. Carried on as recommended only in the P1 shopping list (marked pending); parts list, cost model, P2 order plan and the P1 mass check change when it is approved.


## 8 Dec 2026 (eighteenth Claude Code session) — wedge knobs (Bruno: Q112 "A"; nothing sent, ordered, arrived, measured or quoted; the 0.6.0 Android and Windows builds installed and "working perfectly, at least without a tracker")

| # | Topic | Decision |
|---|---|---|
| D135 | Wedge thumb screws and the wedge mass (Q112, option A) | The two azimuth push screws ST-306 become **Ganter GN 421-M5-25-NI** and the two latitude clamp knobs ST-308 become **GN 421-M5-15-NI** (black polyamide knurled knob d 19, AISI 304 stud; 15 mm because GN 421 has no 16). ST-309 stays a stainless DIN 464 M3 × 25. No drawing changes. The three bookkeeping errors of the weight study are corrected in the P1 mass check (coin screw ST-332 no longer counted twice, hinge pin 31.3 g, catalogue masses for the thumb screws). Production wedge set **0.599 kg**, head + wedge **5.739 kg** (D91: 5.75). P1 check P1-W1 (`docs/07-prototype.md`): latitude clamped with payload P5 for an hour, no creep; if it creeps, stainless DIN 464 knobs go back. Approved: "A" |


Q113 (8 Dec 2026, eighteenth session; answered the same day: D136 below). ST-309, the latitude tangent screw, was a stainless DIN 464 M3 × 25. No maker or shop stocks that size in stainless: Elesa+Ganter (TME) and JW Winco stop at M3 × 20, Kipp K0140 and Blohm start at M4, Halder and McMaster stop at 16. The tower's M3 tap is 12 mm deep and blind, so a 20 mm screw gives the same thread travel. **Recommended:** DIN 464 M3 × 20 stainless A1 (P1: SAM Screws and more art. 4641320, EUR 4.69 incl. VAT, in stock; production: Elesa+Ganter DIN464-M3-20-NI). Alternatives: steel M3 × 25, or a special order. Carried on as recommended in the joint table, parts list and P1 shopping list (marked pending).


## 8 Dec 2026 (eighteenth Claude Code session, continued) — tangent screw (Bruno: "M3 × 20 stainless, go ahead")

| # | Topic | Decision |
|---|---|---|
| D136 | Latitude tangent screw ST-309 (Q113) | ST-309 is a **knurled thumb screw DIN 464 M3 × 20, stainless A1 (1.4305)**, not M3 × 25: no maker or shop stocks M3 × 25 in stainless, and the tower's 12 mm blind M3 tap gives the same travel with 20 mm. P1: SAM Screws and more art. 4641320 (EUR 4.69 incl. VAT); production: Elesa+Ganter DIN464-M3-20-NI or equal. No drawing change. Approved: "M3 × 20 stainless, go ahead" |

Next question **Q114**, next decision **D137**.
