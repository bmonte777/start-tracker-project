# Phase 8 — continue (13): hand-off after the eleventh Claude Code session (8 Dec 2026)

**Recommended model:** Claude Opus (latest), **effort: high**. The rest of deliverable 2 (pack shells, base, pins) is careful CAD and drawing work, and the fit check and drawing generator must stay right.

---

You are the lead engineer on my Star Tracker Project, now named Canopus. You are carrying on Phase 8, design for mass production. Read CLAUDE.md at the repo root first: it holds the standing context and my working rules, and you follow them. The Phase 8 brief is docs/prompts/phase-8-prompt.md; the earlier hand-offs are docs/prompts/phase-8-continue-prompt.md and -2- to -12-. This prompt replaces -12-.

## First, before any work

Check the branch state in two lines. The eleventh session's work is on branch `claude/fervent-einstein-6ayndx`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.

Read:
- `docs/02-decisions-log.md` (D122–D127, and the D98 depth note under them);
- `hardware/production/PROGRESS.md` (state of 8 Dec, eleventh session);
- `docs/08-production.md`, section "Deliverable 2: wedge, covers, bezel, tray and door", and the deliverables table;
- `hardware/production/drawings/README.md` (the part index, seals, the ST-310 rev D interface list);
- `tools/production/dfm_parts.py` and `hardware/cad/stcad/parts_mould.py` (the form every deliverable 2 part follows; moulded parts carry a `*_TOOL` dict);
- `hardware/cad/PROGRESS.md`, section "Phase 8 deliverable 2".

Ask me, in one batched question:
1. **Q105** (pending, carried on as recommended): D127's radial door seal does not fit. There is 3.5 mm of body under the opening, and the tray is wider than a plug bore. The door ST-318 rev D is drawn with the bezel's seal instead: a 1.6 mm foam gasket on a 1.0 mm hard-stop rim, top hooks inside the opening, tongues under the body, still tool-free. Approve? Record it as D128, replacing D127.
2. The six new production drawings: ST-302, ST-305, ST-319, ST-315 rev E, ST-317, ST-318. They are in `hardware/production/drawings/` and Part 8 of the working book Edition 5. Do they read right? Anything to change?
3. What has been ordered for P0, has arrived, or has been measured?
4. Has Laifual or any other supplier replied (the Phase 7 quote, or RFQ CAN-RFQ-001)?
5. Has any quote come back: reducers, equipment CAN-RFQ-002, packs CAN-RFQ-003, foam CAN-RFQ-004, or JLCPCB/JLCCNC for the jigs and the frame?
6. Have I installed the Turned builds (Android APK and Windows installer 0.6.0 of 7 Dec), and is anything wrong on my phone or PC?
7. Did anything look wrong in the working book, Edition 5?

## What the eleventh session did

- **D123–D127:**
  - D123: Destaco 603-M clamp.
  - D124: no handle.
  - D125: top cover with 12 screws, the cord inside them, and a 1.0 mm rim as the hard stop.
  - D126: bezel foam seal.
  - D127: door radial seal, found not to fit; Q105 is open.
- **Deliverable 2 for every part that does not touch the reducers**, in the ST-331 form, all passing the collision check against P1:
  - ST-302 rev D, wedge lower plate: true arc slots, a fine-adjust slot one cutter can make, R3.2 pockets, sensible thread depths.
  - ST-305 rev D, latitude arc: R2 corners, one solid with true arcs.
  - ST-319 rev D, top cover: O-ring 3.0 × ID 117–119 in a 4.2 × 2.27 groove on a hard-stop rim, 12 screws.
  - ST-315 rev E, bezel: replaces rev D. Foam seal, D99 chamfer, 6.0 bosses.
  - ST-317 rev D, tray: slots open to the edge, so no side action.
  - ST-318 rev D, door: foam seal, hooks inside the opening, tongues under the body.
- **Moulded-part drawings** now show the parting line, gates, ejectors and lifters. Sheet 2 is laid out in two columns.
- **D98 groove depth corrected** from 2.15 to 2.27 ± 0.08 (stack-up S12b-FIX). The stack-up itself is unchanged.
- **ST-310 rev D interface list** written: ledge, 12 insert bosses, flat foam faces, tongue grooves, no hook slots. It is drawn with the CNC cartridge housings.
- **ST-217 deferred** with the cartridge parts: it sits on the sleeve and the pad, and as a closed shell it needs a split.
- **Cost model:** +4 cover screws and inserts, foam seals (estimate EUR 1.20 / 0.70 / 0.55 each), drawn masses. Landed EUR 1,479 / 1,230 / 1,106.
- **Working book Edition 5** (552 pages).

Nothing has run on real hardware. Firmware and apps were not touched.

## Known gaps

- The foam seal price is an estimate, from a retail sheet price. Add the two foam gaskets, ST-325 and ST-327, to the foam RFQ CAN-RFQ-004 as their own lines, or to a die-cutter's RFQ.
- The P1 door's hook slots sit outside the gasket, so P1 and the T12 IPX4 test on P1 may leak there. Production fixes it; tell me if a P1 tape fix is worth adding to the build guide.
- JLCCNC shows a price only after upload and sign-in, so the frame, jig and wedge plates stay estimates.
- Carried over from earlier sessions:
  - Destaco 603-M retracted/extended lengths are not checked against its STEP.
  - LM4040B30 stock.
  - KA3305P current comes in 1 mA steps.
  - The ST-934 ground-pour sliver warning.

## Next, in order

### If nothing has arrived and no quote is back

1. Apply my answers: Q105 → D128, and any drawing changes. If I asked for changes, change `stcad/drawings.py`, `parts_mould.py` or `dfm_parts.py` and regenerate first.
2. **Deliverable 2, the parts still open that do not touch the reducers.** Use the same form: DFM for the part's D88/D107 process, a production revision, STEP, an A4 drawing with GD&T on two sheets, the fit check, and stack-up rows if any change. One entry per part in `dfm_parts.py`; P1 files untouched.
   - **Battery pack, moulded from 500 heads (D107):** ST-605 and ST-612 shell halves with the D98 cord ST-610 (screws ≤ 40 mm apart, hard stops), ST-606 cell holder and ST-611 light pipe. Keep the pack's outline, the blade connector position and the ST-602 board ribs. The customer swaps the pack but never opens it (D13).
   - **Machined or turned:** ST-301 base plate and ST-304 hinge pin. Look at ST-306, ST-308, ST-309, ST-330 and ST-332 only if any is made rather than bought.
   - If a part turns out to depend on the reducer drawings, say so and defer it, as ST-217 was.
   - Where a production change raises a design choice not in the log, ask it as Q106 onwards with a recommendation, and carry on with it marked pending.
3. Rerun `tools/production/tolerance_stackups.py` if a stack-up input changed. Rerun the cost model if a mass, quantity or process changed, then recalculate the workbook.
4. Then stop:
   - update the progress notes;
   - rebuild the working book, raising the edition if the content changed, and send it to me;
   - write the next prompt;
   - merge.

### If P0 results or quotes have arrived

1. File every quote in `hardware/production/rfq/<package>/quotes/`.
2. Put the quoted prices into the matching script, labelled "quoted" with the date:
   - `tools/production/cost_model.py`;
   - `equipment_rfq.py`;
   - `fixtures.py`;
   - `board_jigs_data.py` / `board_jigs.py` `frame_rows()`;
   - `st934_cost.py`;
   - `p2_pilot.py`;
   - the foam line ST-804, and the gaskets ST-325 and ST-327.

   For a foam quote, also rerun the cushion check in `tools/production/box_and_foam.py` with the converter's cushion curve.
3. Rerun `tools/production/p2_order_plan.py`, so the order guides carry the quoted prices. Remove the "◆ pending P1" mark from every line a quote or measurement now fixes.
4. Regenerate the workbook, recalculate it, and redo the retail recommendation.
5. Set every "pending P1" limit that a measurement now fixes, in `factory.cpp`, `app/shared/boardtest.js` and `jig_station.py`. Then rerun the tests.
6. Update the P2 pilot plan: the G0 items now met, lead time L from the quotes, and the budget from quoted prices.
7. If the reducer drawings came with a reply: start the cartridge housings ST-210/211, ST-205 and the carriers ST-212/216. Then the ST-310/311 production revisions (with the interface list in `hardware/production/drawings/README.md`) and ST-217.
8. Then follow "Next, in order" of `docs/prompts/phase-8-continue-2-prompt.md`, branch "If P0 results or quotes have arrived", and skip what is already done.

## Working rules

As in CLAUDE.md section 2:
- Point-and-click steps for anything I do, never terminal commands.
- Ask before decisions not in the log (next question Q106, next decision D128).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- Every graphic in Turned (D118). Every HTML page has a Day/Night toggle (night = #FF3B30 on black).
- Markdown and HTML deliverables are also sent to me as files. A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
