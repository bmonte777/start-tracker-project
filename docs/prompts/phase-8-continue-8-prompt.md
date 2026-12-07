# Canopus — Phase 8, carry on (eighth hand-off, Claude Code)

**Use:** a new Claude Code session on github.com/bmonte777/start-tracker-project, environment **start-tracker-project** (it allows the supplier sites) · **Model:** Opus 5.5 · **Effort:** high

Copy everything below the line into the first message.

---

You are the lead engineer on my Star Tracker Project, now named **Canopus**, carrying on Phase 8 (design for mass production). `CLAUDE.md` at the repo root holds the standing context and my working rules: read it first and follow it. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md` and `-2-` to `-7-`. This prompt says what changed in the sixth Claude Code session (7 Dec 2026, evening) and what comes next.

## First, before any work

1. Check the branch state in two lines. The sixth session's work is on branch `claude/confident-curie-75w7qz`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.
2. Read:
   - `docs/02-decisions-log.md` (D113–D117);
   - `hardware/production/PROGRESS.md` (state of 7 Dec, sixth session);
   - `docs/08-production.md`, section "Board test page, box label, foam RFQ and the P2 test kit", including Q95–Q96;
   - `hardware/production/board-jigs/README.md` sections 3 and 4 (ST-934 spec and the station script, as changed on 7 Dec).
3. Ask me, in one batched question:
   - Do I approve Q95–Q96 (recommendations in that section)?
   - What has been ordered for P0, has arrived, or has been measured?
   - Has Laifual or any other supplier replied (Phase 7 quote, or RFQ CAN-RFQ-001)?
   - Has any quote come back (reducers, equipment CAN-RFQ-002, foam CAN-RFQ-004, if I sent them)?

## Where it stands (7 Dec 2026, evening)

- Phase 7: nothing ordered, nothing measured, no supplier reply. Phase 8 goes on only with work worth doing before P0.
- D113–D117 (Q90–Q94 approved as recommended): board tests at S1 on our own jigs; pack fitted in the head; six P2 heads; loaded check on all six; heads 0004–0006 lent for field use.
- **Station app, Board test page (S1):** `app/ui/screens/boards.js`, logic `app/shared/boardtest.js`, simulated station `app/shared/jigsim.js` (ST-934, supply, flashers and a board with faults). The script talks in one-line commands (ST-934 set + `psu`, `flash`, `uart`). Reports JSON/PDF per board serial, `board-log.csv`, 24 × 12 mm board label. Windows backend `boardSave`, `boardOpenFolder`; `jigCommand` is a stub that says the real driver is not there.
- ST-934 spec changed: K3 load relay and `vload` input, plate-ID resistor read by `id`; the ST-602 wake step also needs the gauge to answer on SMBus (VCC reads about 6.8 V through the charge FET body diode even asleep).
- **Station app, Box label page (S6):** `app/ui/screens/boxlabel.js`, `app/shared/boxlabel.js`, 100 × 150 mm.
- **Foam RFQ CAN-RFQ-004** ready to send: `hardware/production/rfq/foam/` (Epoli in Portuguese, Polyformes, GWP Protective; ZFoam reserve). Reply by 15 Jan 2027. To beat: EUR 53.87 / 32.15 / 31.70 per set.
- **P2 test kit** priced (`tools/production/p2_pilot.py` `TEST_KIT` → `hardware/production/pilot/p2-test-kit.csv`): EUR 813 at G0 (IPX4 nozzle USD 700 ex China + freight est; import duty not priced). EUR 483 of T10/T11 gear (fan, anemometer, heated box, thermocouple logger) moved to the P1 order plan, wave 3 (`tools/order_plan.py`, Q96). The claude.ai order-plan Sheet artifact does not show those six lines yet.
- P2 plan rev B: EUR 14,779 floor / 17,606 estimate before VAT.
- Cost model unchanged: landed case 1 EUR 1,471 / 1,229 / 1,105; case 2 1,764 / 1,480 / 1,314 at 100 / 500 / 1,000 heads.
- Tests: firmware unit 37/37, protocol 18/18, check_all 40/40, node 63/63, check-api 47/47, Windows backend 52 passed; measure, stack-up, line, P2 and foam-RFQ self-tests pass. ESP-IDF build and CI workflows not run.
- Tools per session (not saved): `pip install --break-system-packages build123d openpyxl matplotlib numba ezdxf shapely reportlab pypdfium2`; build the simulator with `cmake -S firmware/sim -B firmware/sim/build && cmake --build firmware/sim/build` and point `ST_SIM` at `firmware/sim/build/startracker-sim`; protocol tests need it running (`--speed 10`); run `npm test` on its own.

## Open questions (carried on as "pending approval")

- **Q95:** board serials: the JLCPCB 2D code where the board has one; otherwise a 24 × 12 mm station label `ST501-<batch>-<nnnn>` (ST520-, ST602-) on TZe-231 tape; linked into the head's report.
- **Q96:** buy the T10/T11 gear with the P1 order (wave 3, EUR 483) and reuse it in P2.

Record what I approve as D118 onwards. The next new question is **Q97**.

## Next, in order

### If nothing has arrived and no quote is back

1. Record Q95–Q96 as decisions and apply any change I make (board-label tape TZe-231 into the equipment list if approved; the order-plan Sheet artifact republished with the wave-3 lines, if a Projects/artifact tool is available).
2. **ST-934 jig interface board in KiCad, to the Phase 4 standard**: generator in `hardware/electronics/jig-interface/design.py` with the shared tools of `hardware/electronics/tools/` (schematic, placement, routing, ERC clean, DRC 0/0, power paths), fab files in `hardware/electronics/fab/st-934/` (Gerbers, BOM with LCSC numbers checked on the LCSC product API, CPL, STEP, schematic PDF). Spec: `hardware/production/board-jigs/README.md` section 3 (Pico 2 module, two 16-way muxes into one ADC through a 1:10 divider, a shunt amplifier on the supply line, relays K1 BOOTSEL, K2 wake pulse, K3 10 Ω load with `vload`, SPI and I²C to the 40-way IDC, PWM input, plate-ID resistor). Install KiCad here for ERC/DRC as the Phase 4 sessions did (see `hardware/electronics/PROGRESS.md`). Show me a picture of the routed board before the fab files.
3. **ST-934 Pico firmware** (`firmware/jig/`, Pico SDK, from scratch): the command set of the README (`id`, `mux`, `adc`, `ishunt`, `relay`, `vload`, `spi`, `smb`, `pwm`, `pin`), one JSON line per answer, with a host unit test for the command parser; and the **Windows driver** behind `jigCommand` in `app/windows/backend/` (ST-934 over USB serial; the Korad supply over its serial commands, checked against the KA3305P manual; esptool and OpenOCD run as subprocesses), with pytest tests against fake serial ports. The Board test page then runs on the real station unchanged.
4. Price ST-934 from its BOM (JLCPCB assembled) and update `tools/production/board_jigs_data.py` and the jig cost (now EUR 45 estimated for the board).
5. Then stop, update the progress notes and write the next prompt.

### If P0 results or quotes have arrived

1. File every quote in `hardware/production/rfq/<package>/quotes/`.
2. Put the quoted prices into `tools/production/cost_model.py` (or `equipment_rfq.py`, `fixtures.py`, `board_jigs_data.py`, `p2_pilot.py`, the foam line ST-804), labelled "quoted" with the date. For a foam quote, also re-run the cushion check in `tools/production/box_and_foam.py` with the converter's cushion curve.
3. Regenerate the workbook, recalculate it, and redo the retail recommendation.
4. Set every "pending P1" limit in `factory.cpp` and in `app/shared/boardtest.js` that a measurement now fixes, and rerun the tests.
5. Update the P2 pilot plan: G0 items now met, lead time L from the quotes, the budget from quoted prices.
6. Then follow "Next, in order" of `docs/prompts/phase-8-continue-2-prompt.md`, branch "If P0 results or quotes have arrived", skipping what is already done.

## Working rules

As in `CLAUDE.md` section 2:
- Point-and-click steps for anything I do, never terminal commands.
- Ask before decisions not in the log (next question Q97, next decision D118).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- A Day/Night toggle on every HTML page (night = #FF3B30 on black).
- Markdown and HTML deliverables also sent to me as files.
- A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
