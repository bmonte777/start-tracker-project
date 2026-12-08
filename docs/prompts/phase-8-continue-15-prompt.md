# Phase 8 — continue (15): hand-off after the thirteenth Claude Code session (8 Dec 2026)

**Recommended model:** Claude Opus (latest), **effort: high**. If nothing has arrived, the work is two more RFQs from finished drawings and board files (careful reading of drawings, fab files and the cost model). If quotes arrive, it is filing them and pushing the prices through every script, which needs care more than speed.

---

You are the lead engineer on my Star Tracker Project, now named Canopus. You are carrying on Phase 8, design for mass production. Read `CLAUDE.md` at the repo root first: it holds the standing context and my working rules, and you follow them. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; the earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md` and `-2-` to `-14-`. This prompt replaces `-14-`.

## First, before any work

Check the branch state in two lines. The thirteenth session's work is on branch `claude/happy-keller-w6q47i`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.

A fresh container lacks the Python packages for the CAD, drawing and book scripts: `pip install --break-system-packages build123d matplotlib ezdxf numba brotli markdown mdx_truly_sane_lists` (see `CLAUDE.md`).

Read:
- `docs/02-decisions-log.md` (D129–D131, and the open Q109–Q110 line under them);
- `hardware/production/PROGRESS.md` (state of 8 Dec, thirteenth session);
- `docs/08-production.md`, section "The moulding RFQ and the drive-parts RFQ", and the deliverables table;
- `hardware/production/rfq/README.md`, `rfq/moulded-parts/README.md` (CAN-RFQ-006) and `rfq/motors-pulleys-belts-clamp/README.md` (CAN-RFQ-007);
- `tools/production/moulding_rfq.py`, `drive_rfq.py`, `gasket_rfq.py` (the form every RFQ follows);
- `hardware/production/drawings/README.md` (the drawn parts) and `hardware/electronics/PROGRESS.md` (the board fab files).

Ask me, in one batched question:
- **Q109** (pending, carried on as recommended): Gates' European 2MGT list has no 200 mm belt (it goes 194 → 202; 200-2MGT-09 is on the North American list only). A 202 mm belt moves the motor 1.0 mm, and the ST-207 motor-plate slots allow ±3.0 mm, so it fits as drawn; the tension check becomes about 285 Hz instead of 290 Hz. Allow 202 mm as well as D23's 200 mm? Record it as **D132**.
- **Q110** (pending, asked 8 Dec; recommended yes): while nothing arrives, write **CAN-RFQ-008 CNC parts** for the five drawn metal parts (ST-331, ST-302, ST-305 × 2, ST-301, ST-304 rev D) to JLCCNC, Xometry Europe and two Portuguese CNC shops, and **CAN-RFQ-009 boards** for ST-501 rev B (fab files done) with ST-520 and ST-602 at their P1 revisions, to JLCPCB and one EU assembler. Approve? Record it as **D133**.
- Have I sent any RFQ (CAN-RFQ-001 to -007)? Has anything come back?
- What has been ordered for P0, has arrived, or has been measured?
- Has Laifual or any other supplier replied (the Phase 7 quote, or CAN-RFQ-001)?
- Have I installed the Turned builds (Android APK and Windows installer 0.6.0 of 7 Dec), and is anything wrong on my phone or PC?
- Did anything look wrong in the two new RFQs or in the working book, Edition 7?

## What the thirteenth session did

- **D129–D131** (Q106–Q108 approved): pack sealed by die-cut foam ST-610 with the blade connector in an RTV-sealed window (ST-614); the light-pipe window sealed by the overlay ST-613; the next two RFQs written. The pack drawings were rebuilt with D129/D130 in their notes (no size or mass change; pack fit 78 pairs, 0 overlaps).
- **CAN-RFQ-006 moulded parts** (`hardware/production/rfq/moulded-parts/`, `tools/production/moulding_rfq.py`). Six tools, eight parts:
  - M1 top cover, M2 bezel, M3 tray + door (4 lifters), M4 pack shells (2 slides), M5 cell holder × 2, M6 light pipe; ST-217 later as M7.
  - Asked: T1 samples, DFM review, insert and ASA options, 10,000 shots per cavity.
  - The self-test ties every moulded drawing to one tool, with matching slides, lifters, material and quantity.
  - Findings: the light pipe needs its own tool (clear PC cannot share a family tool with PA66); glass-filled PA66 wears aluminium, so M3 and M5 ask for steel.
  - Suppliers: Socem (Martingança), MBB Mold (Barcelona), Ineo (Terrassa); DRT, Erofio, Vangest in reserve; Protolabs as a benchmark.
- **CAN-RFQ-007 drive parts** (`hardware/production/rfq/motors-pulleys-belts-clamp/`, `tools/production/drive_rfq.py`):
  - Lines: R1/R2 steppers with an OEM lead option (80 mm, JST PHR-4 crimped), R3 NTC bead option, P1 20T pulley (TIR ≤ 0.03), P2 60T "drawing to follow", B1 belt 200 or 202 mm (Q109), C1 Arca clamp ≤ 13 mm high, ≤ 75 g.
  - Suppliers: StepperOnline, JKONGMOTOR (motors); JLCMC, RobotDigg, MISUMI Europe (pulleys); KeilriemenExpress, Rodavigo (belts); Sunwayfoto, Leofoto, Fotopro (clamp).
  - Findings: the DDC-60i is no longer in Sunwayfoto's own store; StepperOnline prices above 100 pieces come from a sales representative against a blanket order.
- **Line model:** the pack RTV bead (30 s) and overlay (15 s), and the door gasket ST-325 (missing since D128). Labour 3.31 / 2.54 / 2.29 h; own pack EUR 53.94 / 36.72 / 32.91.
- **Cost model:** moulds read from `moulded-parts/rfq.json`: seven tools USD 30,000 (was 6 × 4,000) from 500 heads; drive-part notes point to CAN-RFQ-007. Landed **EUR 1,483 / 1,242 / 1,112** at 100 / 500 / 1,000 heads (component sets); housed 1,776 / 1,493 / 1,322. P2 pilot EUR 17,900 (unchanged).
- **Working book Edition 7** (adds CAN-RFQ-006 and -007).

Nothing has run on real hardware. Firmware and apps were not touched.

## Known gaps

- **Weight:** head plus wedge about 5.77 kg against D91's 5.75 kg; the CNC reducer housings must win it back.
- **Moulds:** every tool price is an estimate (USD 3,000–6,000 each) until CAN-RFQ-006 is answered.
- **Clamp:** no current catalogue clamp found within 13 mm and 75 g other than the discontinued DDC-60i (DDC-60X: 75 g, height not stated). If no maker offers one, the clamp seat height (D20) or our own clamp is a question for later.
- **MISUMI pulley code** GPA20GT2090-A-P5 is not confirmed (the site refused automated reading).
- **ST-613 overlay:** price still an estimate; the gasket converters are asked first.
- **P1 assembly model** shows the +Y cell holder unturned (the drawing is right).
- JLCCNC shows a price only after upload and sign-in, so the frame, jig and wedge plates stay estimates (Q110's CNC RFQ would fix the wedge and base).
- Carried over: Destaco 603-M lengths not checked against its STEP; LM4040B30 stock; KA3305P current in 1 mA steps; the ST-934 ground-pour sliver warning.

## Next, in order

### If nothing has arrived and no quote is back

1. Apply my answers: Q109 → D132 (if yes: the belt-tension text in `docs/03-mechanical-design.md`, section "Belt tension", gives both 290 Hz for 200 mm and about 285 Hz for 202 mm; check the tuner value in the bring-up companion and the factory-test notes). If no, keep 200 mm only and change line B1 of `drive_rfq.py`.
2. If Q110 is approved:
   - **CAN-RFQ-008 CNC parts**, in the form of `moulding_rfq.py`: one line per part (ST-331, ST-302, ST-305 × 2, ST-301, ST-304), material, finish (anodise, hard anodise, laser marking), the set-ups and frames from each drawing, prices at 100 / 500 / 1,000 heads, first-article report, lead time. Attach the rev D PDFs and STEPs. Suppliers: JLCCNC and Xometry Europe (upload), and two CNC shops in Portugal, found on the web with sources. The cartridge housings ST-210/211 join it when the reducer drawings arrive.
   - **CAN-RFQ-009 boards**: ST-501 rev B (`hardware/electronics/fab/st-501-prod/`) plus ST-520 and ST-602 (their P1 fab files), assembled, at 100 / 500 / 1,000 sets; the scarce parts of D90 (TPS25751DREFR, MT6835, RV-3028) consigned or bought by the assembler; test points for the jigs ST-931–933; JLCPCB and one EU assembler, with sources.
   - Put both into `hardware/production/rfq/README.md`, the cost model sources and the working book.
3. Then stop:
   - update the progress notes;
   - rebuild the working book, raising the edition if the content changed, and send it to me;
   - write the next prompt;
   - merge.

### If P0 results or quotes have arrived

1. File every quote in `hardware/production/rfq/<package>/quotes/`.
2. Put the quoted prices into the matching script, labelled "quoted" with the date:
   - `tools/production/cost_model.py` (gaskets in `FOAM_EUR`, ST-613, ST-614; motors, pulleys, belts, clamp; moulded pieces `MOULD_USD`, `MOULD_SMALL_USD`);
   - `moulding_rfq.py` `TOOL_EST_USD` (the cost model reads the tool total from its `rfq.json`);
   - `equipment_rfq.py`;
   - `fixtures.py`;
   - `board_jigs_data.py` / `board_jigs.py` `frame_rows()`;
   - `st934_cost.py`;
   - `p2_pilot.py` and `pack_plan.py`;
   - the foam line ST-804.

   For a foam quote, also rerun the cushion check in `tools/production/box_and_foam.py` with the converter's cushion curve. For a gasket quote, check the thickness they promise against 1.6 ± 0.25. For a moulding quote, check their DFM comments against the drawings and change the drawings (not the tools) where they are right.
3. Rerun `tools/production/p2_order_plan.py`, so the order guides carry the quoted prices. Remove the "◆ pending P1" mark from every line a quote or measurement now fixes.
4. Regenerate the workbook, recalculate it, and redo the retail recommendation.
5. Set every "pending P1" limit that a measurement now fixes, in `factory.cpp`, `app/shared/boardtest.js` and `jig_station.py`. Then rerun the tests.
6. Update the P2 pilot plan: the G0 items now met, lead time L from the quotes, and the budget from quoted prices.
7. If the reducer drawings came with a reply: start the cartridge housings ST-210/211, ST-205 and the carriers ST-212/216, with the weight target in mind (D91). Then the ST-310/311 production revisions (with the interface list in `hardware/production/drawings/README.md`) and ST-217; add M7 and the carrier cavities to CAN-RFQ-006, and send ST-205's drawing to the pulley suppliers of CAN-RFQ-007.
8. Then follow "Next, in order" of `docs/prompts/phase-8-continue-2-prompt.md`, branch "If P0 results or quotes have arrived", and skip what is already done.

## Working rules

As in CLAUDE.md section 2:
- Point-and-click steps for anything I do, never terminal commands.
- Ask before decisions not in the log (next question Q111, next decision D132).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- Every graphic in Turned (D118). Every HTML page has a Day/Night toggle (night = #FF3B30 on black).
- Markdown and HTML deliverables are also sent to me as files. A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
