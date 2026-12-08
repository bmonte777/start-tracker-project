# Phase 8 — continue (16): hand-off after the fourteenth Claude Code session (8 Dec 2026)

**Recommended model:** Claude Opus (latest), **effort: high**. If nothing has arrived, the work is a careful sourcing search for the three chips that went out of stock (franchised distributors, makers' stores, stock and dates to read and cite), the P1 order plan, and two small checks. If quotes arrive, it is filing them and pushing the prices through every script, which needs care more than speed.

---

You are the lead engineer on my Star Tracker Project, now named Canopus. You are carrying on Phase 8, design for mass production. Read `CLAUDE.md` at the repo root first: it holds the standing context and my working rules, and you follow them. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; the earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md` and `-2-` to `-15-`. This prompt replaces `-15-`.

## First, before any work

Check the branch state in two lines. The fourteenth session's work is on branch `claude/upbeat-bardeen-24gns1`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.

A fresh container lacks the Python packages for the CAD, drawing and book scripts: `pip install --break-system-packages build123d matplotlib ezdxf numba brotli markdown mdx_truly_sane_lists` (see `CLAUDE.md`).

Read:
- `docs/02-decisions-log.md` (D132–D133, the stock finding and the open Q111 under them);
- `hardware/production/PROGRESS.md` (state of 8 Dec, fourteenth session);
- `docs/08-production.md`, section "The CNC-parts RFQ and the boards RFQ", and the deliverables table;
- `hardware/production/rfq/README.md`, `rfq/cnc-parts/README.md` (CAN-RFQ-008) and `rfq/boards/README.md` (CAN-RFQ-009);
- `tools/order_plan.py` and `hardware/bom/order-plan-p0-p1.csv` (the P0/P1 order: lines ST-506, ST-513, ST-521);
- `docs/04-electronics.md` section 8.3 and `hardware/electronics/PROGRESS.md` (the board parts).

Ask me, in one batched question:
- **Q111** (pending, recommended as written): P1 needs 2 TPS25751DREFR, 5 MT6835GT-STD-R and 2 RV-3028-C7. On 8 Dec all three showed 0 at LCSC and DigiKey (TPS25751: DigiKey expects 3,000 on 7 Oct 2027; MT6835: 850 at LCSC on 24 Nov, now 0). If no franchised source has them when I order P1, may these small quantities come from a broker, as an exception to D90 for P1 only, tested on arrival? Recommended: first search every franchised source and the makers' own stores; a broker only for P1 and only if that search finds nothing. Record it as **D134**.
- Have I sent any RFQ (CAN-RFQ-001 to -009)? Has anything come back?
- What has been ordered for P0, has arrived, or has been measured?
- Has Laifual or any other supplier replied (the Phase 7 quote, or CAN-RFQ-001)?
- Have I installed the Turned builds (Android APK and Windows installer 0.6.0 of 7 Dec), and is anything wrong on my phone or PC?
- Did anything look wrong in the two new RFQs (CAN-RFQ-008, -009) or in the working book, Edition 8?

## What the fourteenth session did

- **D132 (Q109):** either Gates 2MGT 9 mm belt, 200 mm or 202 mm. The tuner reads about 290 Hz on 200 mm and about 285 Hz on 202 mm (291 / 286 Hz calculated, 14 N per span). Changed in:
  - mechanical design, spec, joints table, P0 build guide;
  - line model and line plan;
  - parts list name (cost model), P2 order plan, `params.BELT_L_ALT`.
  - P0/P1 keep the 200 mm belts they order.
- **D133 (Q110):** two more RFQs.
- **CAN-RFQ-008 CNC parts** (`hardware/production/rfq/cnc-parts/`, `tools/production/cnc_rfq.py`):
  - Lines: C1 ST-331, C2 ST-302, C3 ST-305 ×2, C4 ST-301 (hard anodise), C5 ST-304 (turned, ground).
  - Material with a 3.1 certificate; set-ups and every tolerance frame from the drawings; laser-marked scales.
  - Also asked: FA first article (5 parts per line, measured report), option P to press the dowels and bushing, option M logo. ST-210/211 later as C6/C7.
  - Price to beat: EUR 66.43 / 46.78 / 40.22 per head.
  - Suppliers: JLCCNC (C1–C4 only: no 303, no stainless passivation, no grinding, no inspection report), Xometry Europe, Techmatic (Águeda), Tecnisata (Sintra); Rodrimaq, SISMA, Micronorma in reserve; anodiser Caetano Coatings.
  - The self-test ties every drawn metal part to one line.
- **CAN-RFQ-009 boards** (`hardware/production/rfq/boards/`, `tools/production/boards_rfq.py`):
  - Lines: A1 ST-501 rev B (6 layers, via-in-pad, 321 parts), A2 ST-520 rev A ×3, A3 ST-602 rev A; turnkey.
  - The 22 lines without an LCSC number go to the assembler to propose or buy.
  - Buffer X of the four D90 chips; options F functional test on our jigs (D113) and D serial 2D code (D119).
  - Price to beat: EUR 72.08 / 63.12 / 60.23 per head.
  - Suppliers: JLCPCB, Exatronic (Aveiro); HFA and AISLER in reserve.
- **Stock finding:** TPS25751DREFR, MT6835GT-STD-R and RV-3028-C7 show no stock at LCSC or DigiKey (8 Dec). The P0/P1 order plan lines say so.
- **Cost model:** notes point the five CNC parts and three boards at the new RFQs. Landed cost unchanged: **EUR 1,483 / 1,242 / 1,112** at 100 / 500 / 1,000 (component sets); housed 1,776 / 1,493 / 1,322. Workbook recalculated, 0 errors. P2 EUR 17,900.
- **Working book Edition 8** (adds CAN-RFQ-008 and -009).
- Nothing has run on real hardware. Firmware and apps were not touched.

## Known gaps

- **Scarce chips** (above): the P1 order cannot be completed until a source is found. P0 runs from the bench supply without the TPS25751 (order plan note).
- **Weight:** head plus wedge about 5.77 kg against D91's 5.75 kg; the CNC reducer housings must win it back.
- **Moulds:** every tool price is an estimate until CAN-RFQ-006 is answered; CNC parts and boards until CAN-RFQ-008/-009.
- **Clamp:** no current catalogue clamp within 13 mm and 75 g other than the discontinued DDC-60i.
- **MISUMI pulley code** GPA20GT2090-A-P5 not confirmed (the site refused automated reading).
- **JLCPCB pages** refuse automated reading; its facts in CAN-RFQ-009 come from search-engine text of its pages.
- Carried over: Destaco 603-M lengths not checked against its STEP; LM4040B30 stock; KA3305P current in 1 mA steps; the ST-934 ground-pour sliver warning; ST-613 overlay price; P1 assembly model shows the +Y cell holder unturned.

## Next, in order

### If nothing has arrived and no quote is back

1. Apply my answer to Q111 → D134.
2. **Sourcing search for P1's scarce chips**, with sources and the date read:
   - TPS25751DREFR, MT6835GT-STD-R (and the variants that fit the ST-520 footprint), RV-3028-C7 (and its QA grade, D90).
   - Where: Mouser, Farnell, RS, TME, Arrow, Rutronik, Future, TI's own store, NOVOSENSE's distributors, Micro Crystal's distributors; the JLCPCB parts library.
   - Then: update `tools/order_plan.py` (supplier, link, stock, price) and rerun it; update `docs/04-electronics.md` section 8.3 and the P2 order plan if a source changes.
   - If D134 allows a broker, name one with stock, price and how the parts get tested on arrival (bring-up companion).
3. If the pages load: check the **Destaco 603-M** lengths against its STEP (D123) and the **MISUMI** pulley code; record either result.
4. Then stop:
   - update the progress notes;
   - rebuild the working book if the content changed (raise the edition) and send it to me;
   - write the next prompt;
   - merge.

### If P0 results or quotes have arrived

1. File every quote in `hardware/production/rfq/<package>/quotes/`.
2. Put the quoted prices into the matching script, labelled "quoted" with the date:
   - `tools/production/cost_model.py` (gaskets in `FOAM_EUR`, ST-613, ST-614; motors, pulleys, belts, clamp; moulded pieces `MOULD_USD`, `MOULD_SMALL_USD`; CNC parts ST-331/302/305/301/304; boards ST-501/520/602 and their chips; remove the matching `RFQ_ASKED` note);
   - `moulding_rfq.py` `TOOL_EST_USD` (the cost model reads the tool total from its `rfq.json`);
   - `equipment_rfq.py`;
   - `fixtures.py`;
   - `board_jigs_data.py` / `board_jigs.py` `frame_rows()`;
   - `st934_cost.py`;
   - `p2_pilot.py` and `pack_plan.py`;
   - the foam line ST-804.

   Check each kind of quote:
   - **Foam:** rerun the cushion check in `tools/production/box_and_foam.py` with the converter's cushion curve.
   - **Gaskets:** check the thickness they promise against 1.6 ± 0.25.
   - **Moulding or CNC:** check their DFM comments against the drawings; change the drawings (not the tools) where they are right.
   - **Boards:** check the parts they propose for the generic lines against the schematic, and the scarce-chip stock and dates they give.
3. Rerun `tools/production/p2_order_plan.py`, so the order guides carry the quoted prices. Remove the "◆ pending P1" mark from every line a quote or measurement now fixes.
4. Regenerate the workbook, recalculate it, and redo the retail recommendation.
5. Set every "pending P1" limit that a measurement now fixes, in `factory.cpp`, `app/shared/boardtest.js` and `jig_station.py`. Then rerun the tests.
6. Update the P2 pilot plan: the G0 items now met, lead time L from the quotes, and the budget from quoted prices.
7. If the reducer drawings came with a reply:
   - start the cartridge housings ST-210/211, ST-205 and the carriers ST-212/216, with the weight target in mind (D91);
   - then the ST-310/311 production revisions (with the interface list in `hardware/production/drawings/README.md`) and ST-217;
   - add M7 and the carrier cavities to CAN-RFQ-006, and C6/C7 (ST-210/211) to CAN-RFQ-008;
   - send ST-205's drawing to the pulley suppliers of CAN-RFQ-007.
8. Then follow "Next, in order" of `docs/prompts/phase-8-continue-2-prompt.md`, branch "If P0 results or quotes have arrived", and skip what is already done.

## Working rules

As in CLAUDE.md section 2:
- Point-and-click steps for anything I do, never terminal commands.
- Ask before decisions not in the log (next question Q112, next decision D134).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- Every graphic in Turned (D118). Every HTML page has a Day/Night toggle (night = #FF3B30 on black).
- Markdown and HTML deliverables are also sent to me as files. A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
