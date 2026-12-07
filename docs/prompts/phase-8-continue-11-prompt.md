# Canopus — Phase 8, carry on (eleventh hand-off, Claude Code)

**Use:** a new Claude Code session on github.com/bmonte777/start-tracker-project, environment **start-tracker-project** (it allows the supplier sites) · **Model:** Opus 5.5 · **Effort:** high

Copy everything below the line into the first message.

---

You are the lead engineer on my Star Tracker Project, now named **Canopus**, carrying on Phase 8 (design for mass production). Read `CLAUDE.md` at the repo root first; it holds the standing context and my working rules, and you follow them. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; the earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md` and `-2-` to `-10-`. This prompt replaces `-10-`.

## First, before any work

1. Check the branch state in two lines. The ninth session's work is on branch `claude/exciting-hypatia-k1jvfr`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.
2. Read:
   - `docs/02-decisions-log.md` (D113–D121);
   - `hardware/production/PROGRESS.md` (state of 7 Dec, ninth session);
   - `docs/08-production.md`, sections "Board-test station firmware hooks and the P2 order plan" and the deliverables table;
   - `hardware/production/pilot/README.md`, section 12 (order plan and order guides);
   - `hardware/production/board-jigs/README.md` (ST-930 press frame).
3. Ask me, in one batched question:
   - Do the P2 order guides (`hardware/production/pilot/p2-order-guides.pdf`) read right, or should any order, supplier or step change?
   - What has been ordered for P0, has arrived, or has been measured?
   - Has Laifual or any other supplier replied (the Phase 7 quote, or RFQ CAN-RFQ-001)?
   - Has any quote come back: reducers, equipment CAN-RFQ-002, packs CAN-RFQ-003, foam CAN-RFQ-004 (if I sent them), or JLCPCB/JLCCNC for the jigs?
   - Have I installed the Turned builds (Android APK and Windows installer 0.6.0 of 7 Dec), and is anything wrong on my phone or PC?
   - Did anything look wrong in the working book, Edition 3?
   - **Q99** (new): while the reducer drawings are not back, start deliverable 2 (DFM revisions, STEP, A4 drawings with GD&T) on the parts that do not touch the reducers: covers, bezel, battery door, handle, wedge? Recommended: yes, so the reducer reply only changes the cartridge parts. Record my answer as **D122**.

## What the ninth session did

- **Station hooks in the firmware** (closes ST-934 gaps 2 and 3):
  - bring-up menu item **H** on the ESP32 sends RP2354A test 16 `RT_RAIL_HOLD`. It holds the motor rail at 0, 10 or 16 V, checks VMOT against 9.5–10.5 / 15.5–16.5 V (bring-up plan C1), and drops the rail after 120 s (at most 600 s), on abort, or when any other test starts. The logic is in `firmware/rp2354a/motion/rail_hold.c`, tested on the PC;
  - the release image prints `RP2354A firmware x.y.z (MOTR), link protocol n` after the boot check (`st_link_version_line()`, `firmware/esp32s3/components/st_app/ota.cpp`); the bring-up link test prints it too;
  - the ESP32 console is now **UART0 (J5) first, USB-JTAG second** (`sdkconfig.defaults`). Before, the station's CP2102N on J5 would have seen nothing. The bring-up menu reads keys from both;
  - `app/shared/boardtest.js`, `jigsim.js` and `jig_station.py` use menu H and read the version only from that line (`RE_RP_VER`, also checked by the C++ unit test).
- **Deliverable 12, next part:** `tools/production/p2_order_plan.py` → `hardware/production/pilot/p2-order-plan.csv/.xlsx/.json` and `p2-order-guides.md/.html/.pdf` (27 pages):
  - 198 lines in 22 orders A–V, four waves (before G0, at G0, during the pilot, after G2);
  - EUR 17,745 in all, of which EUR 8,597 (48 %) is marked **◆ pending P1** with its reason on every line;
  - point-and-click steps per supplier; self-test checks the total against `p2_pilot.py` and that every part is ordered exactly once.
- **Found while writing it:** the spare P2 mainboard and cartridge board had no chips; `p2_pilot.py` now orders them (+EUR 49). The D98 cord gaskets are one 3.0 mm NBR 70 cord: two 8.5 m reels RS PRO 159-1490. The ST-930 press-frame plates are priced (EUR 139, estimate) but **not drawn**.
- **Working book Edition 3** (518 pages, adds the P2 order guides).
- **Tests:** firmware unit 43/43, protocol 18/18, check_all 40/40, node 64/64, check-api 47/47, Windows backend 64 + 3 skipped; "Firmware and apps" workflow run 47931520392 all green. None of it has run on real hardware. Landed cost unchanged: EUR 1,105 per head at 1,000 (component sets).

## Known gaps (fix when P1 hardware is on the bench, or earlier if cheap)

1. LM4040B30IDCKR had only 10 in stock at LCSC on 7 Dec. If it is short when ST-934 is ordered, use LM4040QEEM3-3.0 (C2870540): check it on the LCSC product page first, and check the footprint.
2. The KA3305P reads current in 1 mA steps, so the cell-simulator current is recorded only, not judged.
3. ST-934 silkscreen warnings (J4/R66, TP4/J1) are cosmetic. Clear them if the board is touched again.
4. **ST-930 press-frame plates** (base, top platen, bridge, 6061) are not drawn. They must be drawn before G0, or order G (JLCCNC) cannot go out.

## Open questions

Q99 above. The next new question after it is **Q100**; record what I approve as **D122** onwards.

## Next, in order

### If nothing has arrived and no quote is back

1. **Draw the ST-930 press frame** in build123d (`hardware/production/board-jigs/`, beside ST-931–933): base, top platen and bridge plates, guide posts 12 h6 × 120 with flanged bushings, Destaco DE201 clamp mounting, hard stops, and the probe-plate standoffs. Check the stroke and that the probes reach the boards' test pads from the plate files. Make the STEP, the A4 drawings in Turned and the JLCCNC files; take a price from the JLCCNC instant quote if it can be read without an account, else keep it marked as an estimate. Update `board_jigs_data.py`, rerun `p2_pilot.py` and `p2_order_plan.py`, and remove "frame plates not drawn" from the plan.
2. Clear the ST-934 silkscreen warnings (run order: `layout.py jig-interface --dump` → `grouter.py` → closer → `fixroutes.py` → `layout.py` → `dumpcu.py` + `pathwidth.py` → `fab.py`). Keep DRC at 0/0 and send me the picture again only if the board changed visibly.
3. If I approved Q99: start deliverable 2 on the parts that do not touch the reducers. Begin with one part end to end (DFM changes for its D88 process, STEP, A4 drawing with GD&T in Turned, stack-up rows if it changes any), show it to me, then do the rest in the same form.
4. Then stop: update the progress notes, rebuild the working book (raise the edition if content changed) and send it to me, write the next prompt, and merge.

### If P0 results or quotes have arrived

1. File every quote in `hardware/production/rfq/<package>/quotes/`.
2. Put the quoted prices into `tools/production/cost_model.py` (or `equipment_rfq.py`, `fixtures.py`, `board_jigs_data.py`, `st934_cost.py`, `p2_pilot.py`, the foam line ST-804), labelled "quoted" with the date. For a foam quote, also rerun the cushion check in `tools/production/box_and_foam.py` with the converter's cushion curve.
3. Rerun `tools/production/p2_order_plan.py` so the order guides carry the quoted prices, and drop the "◆ pending P1" mark from every line a quote or measurement now fixes.
4. Regenerate the workbook, recalculate it, and redo the retail recommendation.
5. Set every "pending P1" limit that a measurement now fixes, in `factory.cpp`, `app/shared/boardtest.js` and `jig_station.py`, then rerun the tests.
6. Update the P2 pilot plan: the G0 items now met, lead time L from the quotes, the budget from quoted prices.
7. Then follow "Next, in order" of `docs/prompts/phase-8-continue-2-prompt.md`, branch "If P0 results or quotes have arrived", and skip what is already done.

## Working rules

As in `CLAUDE.md` section 2:
- Point-and-click steps for anything I do, never terminal commands.
- Ask before decisions not in the log (next question after Q99 is Q100, next decision D122).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- Every graphic in Turned (D118). Every HTML page has a Day/Night toggle (night = #FF3B30 on black).
- Markdown and HTML deliverables are also sent to me as files. A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
