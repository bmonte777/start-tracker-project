# Phase 8 — continue (14): hand-off after the twelfth Claude Code session (8 Dec 2026)

**Recommended model:** Claude Opus (latest), **effort: high**. The next work is either the two moulding and stock-part RFQs, built from the deliverable 2 drawings, or, if the reducer drawings arrive, the CNC cartridge housings. Both need careful reading of the drawings and the cost model.

---

You are the lead engineer on my Star Tracker Project, now named Canopus. You are carrying on Phase 8, design for mass production. Read CLAUDE.md at the repo root first: it holds the standing context and my working rules, and you follow them. The Phase 8 brief is docs/prompts/phase-8-prompt.md; the earlier hand-offs are docs/prompts/phase-8-continue-prompt.md and -2- to -13-. This prompt replaces -13-.

## First, before any work

Check the branch state in two lines. The twelfth session's work is on branch `claude/dreamy-mccarthy-vran9u`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.

Read:
- `docs/02-decisions-log.md` (D128, and the open Q106–Q107 line under it);
- `hardware/production/PROGRESS.md` (state of 8 Dec, twelfth session);
- `docs/08-production.md`, section "Deliverable 2: battery pack, base plate, hinge pin and the gaskets", and the deliverables table;
- `hardware/production/drawings/README.md` (part index, seals, the ST-310 rev D interface list, open items);
- `tools/production/dfm_parts.py`, `hardware/cad/stcad/parts_pack.py` and `parts_mould.py`;
- `hardware/production/rfq/gaskets/README.md` (CAN-RFQ-005) and `hardware/production/rfq/README.md`.

Ask me, in one batched question:
1. **Q106** (pending, carried on as recommended): the pack shells cannot take D98's O-ring cord. The cord needs a 7.2 mm land; the pack walls are 2.4 mm with the cells 0.65 mm inside them, so a wider land overhangs the cells and each shell tool would need four 100 mm lifters. The pack is drawn with the bezel's seal instead: die-cut foam ST-610 rev D, 1.6 → 1.0 inside a 0.8 × 1.0 hard-stop rim, and the blade connector moved into a closed window sealed with RTV (ST-614). Approve? Record it as D129.
2. **Q107** (pending, carried on as recommended): the clear PC light pipe ST-611 cannot carry rev C's TPU lip without a two-shot tool. Its window is sealed by a printed polyester overlay ST-613 rev A (0.21 mm, adhesive-backed, in a 0.3 recess), which the finger presses through. Approve? Record it as D130.
3. **Q108** (pending, asked 8 Dec; recommended yes): every part that does not touch the reducers is now drawn. While nothing arrives, write the next two RFQs from those drawings: **CAN-RFQ-006 moulded parts** (aluminium tools from 500 heads: cover, bezel, tray + door family, pack shells family, holders + light pipe; parts at 500 and 1,000 a year) and **CAN-RFQ-007 motors, pulleys, belts and the Arca clamp** (the `motors-pulleys-belts-clamp/` folder still "to write"). Approve?
4. The ten new production drawings: ST-605, ST-612, ST-610, ST-606, ST-611, ST-613, ST-325, ST-327, ST-301, ST-304. They are in `hardware/production/drawings/` and Part 8 of the working book Edition 6. Do they read right? Anything to change?
5. What has been ordered for P0, has arrived, or has been measured?
6. Has Laifual or any other supplier replied (the Phase 7 quote, or RFQ CAN-RFQ-001)?
7. Has any quote come back: reducers, equipment CAN-RFQ-002, packs CAN-RFQ-003, foam CAN-RFQ-004, gaskets CAN-RFQ-005, or JLCPCB/JLCCNC for the jigs and the frame?
8. Have I installed the Turned builds (Android APK and Windows installer 0.6.0 of 7 Dec), and is anything wrong on my phone or PC?
9. Did anything look wrong in the working book, Edition 6?

## What the twelfth session did

- **D128:** the battery door is sealed by die-cut foam ST-325 on a hard-stop rim, like the bezel (Q105 approved). D127 dropped.
- **Deliverable 2 for the rest of the non-reducer parts**, in the same form (DFM, STEP, two-sheet A4 drawing with ISO 1101 frames, fit check):
  - Battery pack rev D (`hardware/cad/stcad/parts_pack.py`): shells ST-605/612 in PC/ABS FR V-0 with 0.5° drafts inward (outline never grows), split raised 2.5 mm so the connector sits in a closed window, one slide per shell; foam seal ST-610 (Q106); cell holder ST-606 in PA66-GF30 FR; clear PC light pipe ST-611; new window overlay ST-613 (Q107). Pack fit: 78 pairs, 0 overlaps, outline 50 × 103 × 50 as rev C.
  - ST-301 base plate rev D: six ribs under the tripod ring, hard anodise.
  - ST-304 hinge pin rev D: turned 303, 8 h6 (the Misumi shaft is f8).
  - ST-325 and ST-327 gaskets drawn, with DXF files.
  - ST-306, 308, 309, 330 and 332 are bought: not drawn.
- **Gasket RFQ CAN-RFQ-005** (`hardware/production/rfq/gaskets/`): bezel, door and pack gaskets, to Stokvis Celix (Braga), Marian Europe and Dr. Dietrich Müller; Silex in reserve. The key question is thickness: Rogers lists 1.6 ± 0.51, the rims need 1.6 ± 0.25.
- **Cost model:** gaskets priced from the Silex sheet (about EUR 90 per m²): ST-327 0.95 / 0.60 / 0.45, ST-325 0.60 / 0.40 / 0.30, ST-610 0.75 / 0.45 / 0.35; new lines ST-613 overlay (estimate) and ST-614 RTV162. Landed **EUR 1,482 / 1,231 / 1,106** at 100 / 500 / 1,000 heads, component sets.
- **P2 order plan rev E:** the gaskets and overlay in a new order W; 203 lines, 23 orders; pilot **EUR 17,900**.
- **Pack build plan and CAN-RFQ-003** follow the rev D pack (its zip now holds the rev D drawings); own pack EUR 53.48 / 36.37 / 32.62.
- **P1 door tape fix: not needed.** T12 (IPX4) is a P2-only test, and P2 has the rev D door without hook slots.
- **Working book Edition 6.**

Nothing has run on real hardware. Firmware and apps were not touched.

## Known gaps

- **Weight:** head plus wedge is about 5.77 kg against D91's 5.75 kg (the ribbed base adds 9.3 g; the head alone has been 5.14 kg since ST-313 rev D). The CNC reducer housings must win the weight back.
- **Pack tooling:** each shell needs one slide; the cost model keeps USD 4,000 for the pack family tool until the moulding quote (Q108 would ask for it).
- **Pack line minutes:** the RTV bead on the connector (about 0.5 min) is not yet in the assembly line model (`hardware/production/assembly/`).
- **ST-613 overlay:** price is an estimate; no supplier asked yet. The pack order guide asks the gasket converter first.
- **P1 assembly model** shows the +Y cell holder unturned (the drawing is right).
- JLCCNC shows a price only after upload and sign-in, so the frame, jig and wedge plates stay estimates.
- Carried over: Destaco 603-M retracted/extended lengths not checked against its STEP; LM4040B30 stock; KA3305P current in 1 mA steps; the ST-934 ground-pour sliver warning.

## Next, in order

### If nothing has arrived and no quote is back

1. Apply my answers: Q106 → D129, Q107 → D130, and any drawing changes. If I asked for changes, change `parts_pack.py`, `parts_struct.py`, `stcad/drawings.py` or `dfm_parts.py`, and regenerate first. If I said no to Q106 or Q107, redraw those parts the other way and rerun the cost model, the P2 plan and the pack plan.
2. If Q108 is approved:
   - **CAN-RFQ-006 moulded parts**, in the form of `gasket_rfq.py` and `foam_rfq.py`: one line per tool (family tools as one line), the parts it makes, material, tool life, side actions and lifters from each drawing's `mould` record, piece price at 500 and 1,000 a year, tool price, T1 samples, lead time. Attach the rev D/E drawings and STEPs. Find three moulders in Portugal or nearby (Marinha Grande is the obvious place to look) with sources.
   - **CAN-RFQ-007 motors, pulleys, belts and clamp**: StepperOnline OEM, the 20T and 60T pulleys (60T waits on the reducer drawing: quote the 20T now, list the 60T as "drawing to follow"), Gates 2MGT belts, Arca clamp OEM.
   - Put both into `hardware/production/rfq/README.md`, the cost model sources and the working book.
3. Add the RTV bead to the assembly line model if it is a small change, and rerun the labour figures.
4. Then stop:
   - update the progress notes;
   - rebuild the working book, raising the edition if the content changed, and send it to me;
   - write the next prompt;
   - merge.

### If P0 results or quotes have arrived

1. File every quote in `hardware/production/rfq/<package>/quotes/`.
2. Put the quoted prices into the matching script, labelled "quoted" with the date:
   - `tools/production/cost_model.py` (gaskets in `FOAM_EUR`, ST-613, ST-614);
   - `equipment_rfq.py`;
   - `fixtures.py`;
   - `board_jigs_data.py` / `board_jigs.py` `frame_rows()`;
   - `st934_cost.py`;
   - `p2_pilot.py` and `pack_plan.py`;
   - the foam line ST-804.

   For a foam quote, also rerun the cushion check in `tools/production/box_and_foam.py` with the converter's cushion curve. For a gasket quote, check the thickness they promise against 1.6 ± 0.25.
3. Rerun `tools/production/p2_order_plan.py`, so the order guides carry the quoted prices. Remove the "◆ pending P1" mark from every line a quote or measurement now fixes.
4. Regenerate the workbook, recalculate it, and redo the retail recommendation.
5. Set every "pending P1" limit that a measurement now fixes, in `factory.cpp`, `app/shared/boardtest.js` and `jig_station.py`. Then rerun the tests.
6. Update the P2 pilot plan: the G0 items now met, lead time L from the quotes, and the budget from quoted prices.
7. If the reducer drawings came with a reply: start the cartridge housings ST-210/211, ST-205 and the carriers ST-212/216, with the weight target in mind (D91). Then the ST-310/311 production revisions (with the interface list in `hardware/production/drawings/README.md`) and ST-217.
8. Then follow "Next, in order" of `docs/prompts/phase-8-continue-2-prompt.md`, branch "If P0 results or quotes have arrived", and skip what is already done.

## Working rules

As in CLAUDE.md section 2:
- Point-and-click steps for anything I do, never terminal commands.
- Ask before decisions not in the log (next question Q109, next decision D129).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- Every graphic in Turned (D118). Every HTML page has a Day/Night toggle (night = #FF3B30 on black).
- Markdown and HTML deliverables are also sent to me as files. A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
