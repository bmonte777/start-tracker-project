# Canopus — Phase 8, carry on (tenth hand-off, Claude Code)

**Use:** a new Claude Code session on github.com/bmonte777/start-tracker-project, environment **start-tracker-project** (it allows the supplier sites) · **Model:** Opus 5.5 · **Effort:** high

Copy everything below the line into the first message.

---

You are the lead engineer on my Star Tracker Project, now named **Canopus**, carrying on Phase 8 (design for mass production). Read `CLAUDE.md` at the repo root first; it holds the standing context and my working rules, and you follow them. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; the earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md` and `-2-` to `-9-`. This prompt replaces `-9-`.

## First, before any work

1. Check the branch state in two lines. The eighth session's work is on branch `claude/tender-heisenberg-qazkx9`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.
2. Read:
   - `docs/02-decisions-log.md` (D119–D121);
   - `hardware/production/PROGRESS.md` (state of 7 Dec, eighth session);
   - `docs/08-production.md`, section "ST-934 jig interface board, firmware and station driver";
   - `hardware/electronics/PROGRESS.md`, top section (ST-934 and its run order).
3. Ask me, in one batched question:
   - Did the ST-934 board picture (`docs/img/08-st934-board.png`) look right, or should anything change before it is ordered?
   - What has been ordered for P0, has arrived, or has been measured?
   - Has Laifual or any other supplier replied (the Phase 7 quote, or RFQ CAN-RFQ-001)?
   - Has any quote come back: reducers, equipment CAN-RFQ-002, foam CAN-RFQ-004 (if I sent them), or JLCPCB/JLCCNC for the jigs?
   - Have I installed the Turned builds (Android APK and Windows installer 0.6.0 of 7 Dec), and is anything wrong on my phone or PC?
   - Did anything look wrong in the working book, Edition 2?

## What the eighth session did

- **D119–D121** recorded and applied: the TZe-231 board-label tape is line E26 of the equipment list (CAN-RFQ-002 is now EUR 4,010); the T10/T11 gear stays with the P1 order; the working book stays as built.
- **ST-934 jig interface board rev A** (`hardware/electronics/jig-interface/design.py`, generator with the shared tools):
  - Pico 2 H, two CD74HC4067 muxes into a TLV9062 buffer, 1:11 dividers, LM4040 3.0 V reference, INA181A1 on a 0.1 Ω shunt, three relays (BOOTSEL, wake, 10 Ω load), IDC 2 × 20 to the plates, terminal block for the KA3305P.
  - Four layers (two layers left ground islands that could not be joined).
  - The mux-B dividers are placed by hand (`place_dividers()`). One hand fix is in `route_fixes.py`: VIN stays on the front.
  - Checks: ERC clean; DRC 0 errors, 0 unconnected (10 warnings: silkscreen overlaps and one ground sliver). Power paths ≥ 0.8 mm: IPC-2221 gives 2.0 A at 10 °C rise against 1.5 A full scale; `pathwidth.py` reads a 1.0 mm track as 0.95.
  - Fab files: `hardware/electronics/fab/st-934/`. Picture in Turned: `docs/img/08-st934-board.png`, made by `hardware/electronics/tools/board_picture.py`.
- **ST-934 firmware** `firmware/jig/` (Pico SDK, version 1.0.0): host test with 90 command checks and 44 pin/scale checks against `design.py`. The "Firmware and apps" workflow builds the UF2.
- **Station driver** `app/windows/backend/startracker_desktop/jig_station.py` behind `jigCommand`:
  - drives the ST-934, the KA3305P (protocol from the RND 320-KA command list and the sigrok wiki), esptool, OpenOCD and picotool;
  - settings in `station.json`, ADC calibration in `station-cal.json`;
  - 14 pytest tests on fake serial ports.
- **Cost:** `tools/production/st934_cost.py`: EUR 110.26 for two assembled boards; the four-layer bare board is an estimate. Jigs EUR 1,235; one-off line cost EUR 5,963; P2 about EUR 17,700. Landed unchanged at EUR 1,105 per head at 1,000 (component sets).
- **Working book Edition 2** (adds the ST-934 schematic and the jig firmware README).
- **Tests:** firmware unit 37/37, protocol 18/18, check_all 40/40, node 64/64, check-api 47/47, Windows backend 66, jig host test 90 + 44. None of it has run on real hardware.

## Known gaps (fix when P1 hardware is on the bench, or earlier if cheap)

1. LM4040B30IDCKR had only 10 in stock at LCSC on 7 Dec. If it is short when ST-934 is ordered, use LM4040QEEM3-3.0 (C2870540): check it on the LCSC product page first, and check the footprint.
2. The bring-up firmware's menu item 9 cannot hold the 10 V and 16 V motor rails the station script asks for.
3. The release image prints no RP2354A version line on the console, so the station cannot check the RP2354A image.
4. The KA3305P reads current in 1 mA steps, so the cell-simulator current is recorded only, not judged.
5. ST-934 silkscreen warnings (J4/R66, TP4/J1) are cosmetic. Clear them if the board is touched again.

## Open questions

None. The next new question is **Q99**; record what I approve as **D122** onwards.

## Next, in order

### If nothing has arrived and no quote is back

1. Apply any change I ask for on ST-934. Run order: `layout.py jig-interface --dump` → `grouter.py` → closer → `fixroutes.py` → `layout.py` → `dumpcu.py` + `pathwidth.py` → `fab.py`. Then send me the picture again.
2. Close gaps 2 and 3 above in the firmware: the bring-up command to hold a rail, and the RP2354A version line on the console. Add unit tests, and update `app/shared/boardtest.js` and `jig_station.py` to match.
3. Deliverable 12, next part: the **P2 order plan and order guides per supplier** (`tools/order_plan.py` style), for everything P2 needs beyond P1. Mark every price that rests on a P1 result as "pending P1".
4. Then stop: update the progress notes, rebuild the working book (raise the edition if content changed) and send it to me, write the next prompt, and merge.

### If P0 results or quotes have arrived

1. File every quote in `hardware/production/rfq/<package>/quotes/`.
2. Put the quoted prices into `tools/production/cost_model.py` (or `equipment_rfq.py`, `fixtures.py`, `board_jigs_data.py`, `st934_cost.py`, `p2_pilot.py`, the foam line ST-804), labelled "quoted" with the date. For a foam quote, also rerun the cushion check in `tools/production/box_and_foam.py` with the converter's cushion curve.
3. Regenerate the workbook, recalculate it, and redo the retail recommendation.
4. Set every "pending P1" limit that a measurement now fixes, in `factory.cpp`, `app/shared/boardtest.js` and `jig_station.py`, then rerun the tests.
5. Update the P2 pilot plan: the G0 items now met, lead time L from the quotes, the budget from quoted prices.
6. Then follow "Next, in order" of `docs/prompts/phase-8-continue-2-prompt.md`, branch "If P0 results or quotes have arrived", and skip what is already done.

## Working rules

As in `CLAUDE.md` section 2:
- Point-and-click steps for anything I do, never terminal commands.
- Ask before decisions not in the log (next question Q99, next decision D122).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- Every graphic in Turned (D118). Every HTML page has a Day/Night toggle (night = #FF3B30 on black).
- Markdown and HTML deliverables are also sent to me as files. A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
