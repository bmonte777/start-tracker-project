# Phase 8 — continue (12): hand-off after the tenth Claude Code session (8 Dec 2026)

**Recommended model:** Claude Opus (latest), **effort: high**. Deliverable 2 is careful CAD and drawing work on many parts; the drawing generator and the checks must stay right.

---

You are the lead engineer on my Star Tracker Project, now named Canopus, carrying on Phase 8 (design for mass production). Read CLAUDE.md at the repo root first; it holds the standing context and my working rules, and you follow them. The Phase 8 brief is docs/prompts/phase-8-prompt.md; the earlier hand-offs are docs/prompts/phase-8-continue-prompt.md and -2- to -11-. This prompt replaces -11-.

## First, before any work

Check the branch state in two lines. The tenth session's work is on branch `claude/clever-brown-p3ddml`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.

Read:
- `docs/02-decisions-log.md` (D113–D122);
- `hardware/production/PROGRESS.md` (state of 8 Dec, tenth session);
- `docs/08-production.md`, section "ST-930 press frame and deliverable 2, first part" and the deliverables table;
- `hardware/production/board-jigs/README.md`, section 3 (frame ST-930 rev B);
- `tools/production/dfm_parts.py` and `hardware/production/drawings/ST-331-rev-D.pdf` (the form every deliverable 2 part follows);
- `hardware/cad/PROGRESS.md` (GD&T in `stcad/drawings.py`).

Ask me, in one batched question:
1. **ST-331 rev D** (sent 8 Dec): does the drawing read right — the two sheets, the datums A–D, the tolerance frames, the set-ups and the DFM record — so the other parts follow this form? Anything to change?
2. **Q100** (pending, carried on as recommended): the ST-930 press frame uses a **Destaco 603-M** straight-line clamp (31.8 mm travel, 2,670 N, EUR 74.37 at Partao, in stock) instead of the DE201 vertical clamp, which reaches only 15.9 mm and cannot drive the platen. Approve? Record as D123.
3. What has been ordered for P0, has arrived, or has been measured?
4. Has Laifual or any other supplier replied (the Phase 7 quote, or RFQ CAN-RFQ-001)?
5. Has any quote come back: reducers, equipment CAN-RFQ-002, packs CAN-RFQ-003, foam CAN-RFQ-004, or JLCPCB/JLCCNC for the jigs and the frame?
6. Have I installed the Turned builds (Android APK and Windows installer 0.6.0 of 7 Dec), and is anything wrong on my phone or PC?
7. Did anything look wrong in the working book, Edition 4?

## What the tenth session did

- **D122:** deliverable 2 starts on the parts that do not touch the reducers.
- **ST-930 press frame drawn** (`tools/production/board_jigs_frame.py`, run by `board_jigs.py`): ST-930-1 base, -2 platen, -3 bridge, -4/-5 locating pillars, -6 stop sleeves, -7 plunger coupling, -8 clamp upright; LMF12UU bushings on 12 h6 × 165 posts; STEP, A4 drawings, assembly picture. All pressure plates now top out at Z 21.5 (ST-932-3 and ST-933-3 thicker), so one fixed stop serves every jig. Checks closed and open with all three jigs (probe stroke 53/53, probe reach from the plate solids, loading gap ST-931 16.6 mm, tails, clamp, bushings): all pass. Frame EUR 336, jigs EUR 1,334, P2 EUR 17,843 (201 lines; ◆ P1 EUR 8,597). Landed EUR 1,473 / 1,229 / 1,105.
- **ST-934 silkscreen warnings cleared** (U5 and J4 references moved, TP4 without its silk ring); copper unchanged, DRC 0/0. One pre-existing warning left: a 0.09 mm ground-pour sliver that DRC places at a zone corner.
- **Deliverable 2, first part:** GD&T in the drawing generator (datum symbols on the views; sheet 2 with ISO 1101 frames, set-ups and the DFM record); **ST-331 wedge top plate rev D** (`hardware/production/drawings/`). P1 files unchanged.
- **Working book Edition 4.**

Nothing has run on real hardware. Firmware and apps were not touched.

## Known gaps

- JLCCNC shows a price only after upload and sign-in: the frame and jig plates stay estimates until I quote them (or until you can read a quote without an account).
- The Destaco catalogue gives one overall length for the 603-M, not retracted/extended: the upright has ±8 mm slots and the coupling takes up the rest on the plunger thread. Check against Destaco's STEP when it can be downloaded.
- LM4040B30IDCKR stock (alternative LM4040QEEM3-3.0, C2870540, check the footprint); KA3305P current in 1 mA steps (cell-simulator current recorded only).
- The ST-934 ground-pour sliver warning (cosmetic).
- KiCad here is 9.0.8 in a chroot (`hardware/electronics/PROGRESS.md` says how); the ST-934 files before 8 Dec came from 9.0.9.

## Next, in order

### If nothing has arrived and no quote is back

1. Apply my answers on ST-331 and Q100 (D123 onwards). If I asked for changes to the drawing form, change `stcad/drawings.py` / `dfm_parts.py` and regenerate ST-331 first.
2. **Deliverable 2, the rest of the non-reducer parts**, in the ST-331 form (DFM for the part's D88/D107 process, production revision, STEP, A4 drawing with GD&T on two sheets, stack-up rows if any change), one entry per part in `tools/production/dfm_parts.py`, P1 files untouched:
   - wedge: ST-302 lower plate, ST-305 latitude arcs (CNC);
   - covers moulded from 500 (D107): ST-319 top cover, ST-317 tray, ST-318 battery door, ST-217 roll enclosure; bezel ST-315 (rev D exists: add its GD&T and moulding DFM). For moulded parts: draft (1° minimum, 2° on textured faces), even walls, ribs ≤ 60 % of the wall, radii, gate and ejector positions, parting line, no undercut without a stated side action; the D98 3.0 mm cord grooves with hard stops and screws ≤ 40 mm apart where a part seals;
   - the handle, if the CAD has one; if not, ask.
   Where a production change raises a design choice not in the log (for example how the battery door seals with D98 cord while keeping a tool-free latch), ask it as Q101 onwards with a recommendation and carry on with it marked pending.
3. Rerun `tools/production/tolerance_stackups.py` if any stack-up input changed, and the cost model if a mass or process changed.
4. Then stop: update the progress notes, rebuild the working book (raise the edition if content changed) and send it to me, write the next prompt, and merge.

### If P0 results or quotes have arrived

1. File every quote in `hardware/production/rfq/<package>/quotes/`.
2. Put the quoted prices into `tools/production/cost_model.py` (or `equipment_rfq.py`, `fixtures.py`, `board_jigs_data.py` / `board_jigs.py` `frame_rows()`, `st934_cost.py`, `p2_pilot.py`, the foam line ST-804), labelled "quoted" with the date. For a foam quote, also rerun the cushion check in `tools/production/box_and_foam.py` with the converter's cushion curve.
3. Rerun `tools/production/p2_order_plan.py` so the order guides carry the quoted prices, and drop the "◆ pending P1" mark from every line a quote or measurement now fixes.
4. Regenerate the workbook, recalculate it, and redo the retail recommendation.
5. Set every "pending P1" limit that a measurement now fixes, in `factory.cpp`, `app/shared/boardtest.js` and `jig_station.py`, then rerun the tests.
6. Update the P2 pilot plan: the G0 items now met, lead time L from the quotes, the budget from quoted prices.
7. Then follow "Next, in order" of `docs/prompts/phase-8-continue-2-prompt.md`, branch "If P0 results or quotes have arrived", and skip what is already done.

## Working rules

As in CLAUDE.md section 2:
- Point-and-click steps for anything I do, never terminal commands.
- Ask before decisions not in the log (next question Q101, next decision D123).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- Every graphic in Turned (D118). Every HTML page has a Day/Night toggle (night = #FF3B30 on black).
- Markdown and HTML deliverables are also sent to me as files. A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
