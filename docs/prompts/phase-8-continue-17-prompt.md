# Phase 8 — continue (17): hand-off after the fifteenth Claude Code session (8 Dec 2026)

**Recommended model:** Claude Opus (latest), **effort: medium**. If nothing has arrived, the work is small and careful: follow up the scarce chips with whatever I report (sample replies, Mouser stock), clear a few carried-over gaps with sourced figures, and the Destaco STEP if I send it. If quotes arrive, raise the effort to **high**: filing them and pushing the prices through every script needs care more than speed.

---

You are the lead engineer on my Star Tracker Project, now named Canopus. You are carrying on Phase 8, design for mass production. Read `CLAUDE.md` at the repo root first: it holds the standing context and my working rules, and you follow them. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; the earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md` and `-2-` to `-16-`. This prompt replaces `-16-`.

## First, before any work

Check the branch state in two lines. The fifteenth session's work is on branch `claude/wonderful-davinci-7on8mb`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.

A fresh container lacks the Python packages for the CAD, drawing and book scripts: `pip install --break-system-packages build123d matplotlib ezdxf numba brotli markdown mdx_truly_sane_lists` (see `CLAUDE.md`).

Read:
- `docs/02-decisions-log.md` (D134 and the search result under it);
- `hardware/production/PROGRESS.md` (state of 8 Dec, fifteenth session);
- `hardware/bom/p1-scarce-chips.md` (the sourcing search, with its point-and-click steps for me);
- `docs/08-production.md`, section "Scarce chips for the prototypes, and the clamp checked", and the deliverables table;
- `docs/07-prototype.md` rows S1, S3, S5 and order guide B2;
- `hardware/production/board-jigs/README.md` (ST-930 rev C).

Ask me, in one batched question:
- Did I check **mouser.pt** for TPS25751DREFR? What did it show, and did I buy or backorder?
- Did I send the sample requests (Micro Crystal for RV-3028-C7; MagnTek and Ineltek for MT6835GT-STD-R)? Any reply? Did LCSC's stock alert fire?
- Did I download Destaco's 603-M STEP from its product page (CAD tab)? If yes, ask me to attach it.
- Have I sent any RFQ (CAN-RFQ-001 to -009)? Has anything come back?
- What has been ordered for P0, has arrived, or has been measured? Has Laifual or any other supplier replied?
- Have I installed the Turned builds (Android APK and Windows installer 0.6.0 of 7 Dec), and is anything wrong on my phone or PC?
- Did anything look wrong in the sourcing record, the bring-up companion's new broker section, ST-930 rev C or the working book, Edition 9?

## What the fifteenth session did

- **D134 (Q111):** a broker may supply the prototypes' scarce chips (the P0+P1 lines: 2 TPS25751DREFR, 5 MT6835GT-STD-R, 2 RV-3028-C7), only if a franchised search finds nothing when the order goes in. Broker parts get an incoming check and are proven at bring-up. P2 and production keep D90.
- **Sourcing search** (`hardware/bom/p1-scarce-chips.md`, 8 Dec): no franchised stock of any of the three.
  - **TPS25751DREFR:** Mouser could not be read. It had 78 on 1 Nov, and its 12,000 due 15 Jan 2027 is the earliest restock; DigiKey's is 7 Oct 2027. TPS25751ADREFR fits the pads but needs its own config image (liquid detect on GPIO0/2) and has no stock either.
  - **MT6835GT-STD-R:** 0 everywhere; DigiKey takes no backorders; the A10K variant is sold out. Route: samples (MagnTek, Ineltek), an LCSC alert, then the broker Win Source (28,430 shown, USD 1.40–1.80). **Blocks P0**: ST-520 can be ordered with U1 unticked and the chip soldered by hand.
  - **RV-3028-C7:** 0 everywhere (DigiKey QA 30 Apr 2027, QC 7 May 2027). Route: Micro Crystal's free-sample form (5 pcs).
- **Applied:**
  - `tools/order_plan.py` lines ST-506, ST-513 and ST-521 (prices unchanged);
  - Phase 4 doc 8.3;
  - Phase 7 doc rows S1, S3 and the new S5, with order guide B2;
  - the bring-up companion's new section "Chips bought from a broker".
- **Destaco 603-M** checked against its data sheet: the plunger is tapped M8 × 25.4 and the handle drops past the flange plane when open. **ST-930 rev C**:
  - an M8 × 65 stud joins plunger and coupling (hex nut pocket under ST-930-7);
  - the upright is 92 mm high with ±5 mm slots;
  - a new check, `clamp_reach`, passes.
  - Jigs still EUR 1,334. The STEP could not be downloaded automatically.
- **MISUMI:** only GPA20GT2090-A-H4/H5/H6 are listed for 20 teeth (no -P5); the CAN-RFQ-007 README asks for H5 with an M3 set-screw tap.
- **Working book Edition 9** (610 pages).
- Landed cost and P2 budget unchanged (EUR 1,483 / 1,242 / 1,112; P2 EUR 17,900). Nothing has run on real hardware. Firmware and apps were not touched.

## Known gaps

- **Scarce chips:** the MT6835 blocks P0 until samples, an LCSC restock or a broker lot arrives. TPS25751 waits on Mouser (15 Jan 2027).
- **Weight:** head plus wedge about 5.77 kg against D91's 5.75 kg; the CNC reducer housings must win it back.
- **Estimates until quoted:** moulds (CAN-RFQ-006), CNC parts and boards (CAN-RFQ-008/-009).
- **Clamp:** no current catalogue clamp within 13 mm and 75 g other than the discontinued DDC-60i.
- **Read from search-engine text only:** the MISUMI code list. JLCPCB, Mouser and most distributor pages refuse automated reading.
- **Carried over:**
  - the 603-M handle path still to be checked in Destaco's STEP;
  - LM4040B30 stock;
  - KA3305P current in 1 mA steps;
  - the ST-934 ground-pour sliver warning;
  - the ST-613 overlay price;
  - the P1 assembly model shows the +Y cell holder unturned.

## Next, in order

### If nothing has arrived and no quote is back

1. **Scarce chips:** put what I report into `hardware/bom/p1-scarce-chips.md` and `tools/order_plan.py` (rerun it). Search again where a page might load now, especially Mouser, LCSC C2932578 and C3304278, and note the date. If the MT6835 still has no source two weeks after 8 Dec, walk me through the Win Source quote (D134).
2. **Destaco STEP:** if I send it, check the handle's path and the retracted/extended lengths against ST-930 rev C (`tools/production/board_jigs_frame.py`, check `clamp_reach`). Change the upright if needed, rerun `board_jigs.py --check`.
3. **Carried-over gaps, with sources and dates:**
   - LM4040B30 stock (P1 order plan);
   - ST-613 overlay price from a printed-overlay maker's list or quote form (cost model line ST-613);
   - the ST-934 ground-pour sliver;
   - the +Y cell holder in the P1 assembly model.
   Fix what can be fixed; record the rest.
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
   - **Boards:** check the parts they propose for the generic lines against the schematic, and the scarce-chip stock and dates they give (compare with `hardware/bom/p1-scarce-chips.md`).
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
- Ask before decisions not in the log (next question **Q112**, next decision **D135**).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- Every graphic in Turned (D118). Every HTML page has a Day/Night toggle (night = #FF3B30 on black).
- Markdown and HTML deliverables are also sent to me as files. A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
