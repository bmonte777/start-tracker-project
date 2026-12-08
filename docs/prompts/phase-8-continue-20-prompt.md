# Phase 8 — continue (20): hand-off after the eighteenth Claude Code session (8 Dec 2026)

**Recommended model:** Claude Opus (latest), **effort: medium**. If nothing has arrived, the work is small: Q113's answer, the scarce-chip follow-up (and the Win Source quote if it is 22 Dec or later), the Destaco STEP if I send it, and a check of a stale print-plate line. If quotes arrive, raise the effort to **high**: filing them and pushing the prices through every script needs care more than speed.

---

You are the lead engineer on my Star Tracker Project, now named Canopus. You are carrying on Phase 8, design for mass production. Read `CLAUDE.md` at the repo root first: it holds the standing context and my working rules, and you follow them. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; the earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md` and `-2-` to `-19-`. This prompt replaces `-19-`.

## First, before any work

Check the branch state in two lines. The eighteenth session's work is on branch `claude/friendly-brahmagupta-u5lgut`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.

A fresh container lacks the Python packages for the CAD, drawing and book scripts: `pip install --break-system-packages build123d matplotlib ezdxf numba brotli markdown mdx_truly_sane_lists` (see `CLAUDE.md`). KiCad work needs the chroot in `hardware/electronics/PROGRESS.md` (link the `resolute` debootstrap script to `gutsy` and add `universe`). The P1 mass check (`hardware/cad/build_all.py --only bom,checks`) takes about 5 minutes: run it in the background.

Read:
- `hardware/production/PROGRESS.md` (state of 8 Dec, eighteenth session);
- `hardware/production/weight/README.md`, section 5 "Applied (D135)";
- `hardware/bom/p1-scarce-chips.md`, sections "Third re-check" and "What to do";
- `docs/08-production.md`, section "Wedge knobs applied (D135) and a third re-check";
- `docs/07-prototype.md` row S5, order guide B2 and the P1 check P1-W1.

Ask me, in one batched question:
- **Q113:** ST-309, the latitude tangent screw: no shop stocks a stainless DIN 464 M3 × 25 (stainless M3 stops at 20 mm everywhere). Take **DIN 464 M3 × 20 stainless A1** (SAM Screws and more 4641320 for P1, Elesa+Ganter DIN464-M3-20-NI in production; recommended: the tower's tap is 12 mm deep and blind, so the travel is the same), a steel M3 × 25, or a special order?
- Did I check mouser.pt for TPS25751DREFR? What did it show, and did I buy or backorder?
- Did I send the sample requests (Micro Crystal for RV-3028-C7; MagnTek and Ineltek for MT6835GT-STD-R)? Any reply? Did LCSC's stock alert fire?
- Did I download Destaco's 603-M STEP (product page, CAD tab)? If yes, ask me to attach it.
- Have I sent any RFQ (CAN-RFQ-001 to -009)? Has anything come back?
- What has been ordered for P0, has arrived, or has been measured? Has Laifual or any other supplier replied?
- Did anything look wrong in the working book, Edition 12?

## What the eighteenth session did

I approved Q112 option A and reported nothing else; the 0.6.0 Android and Windows builds are installed and work (no head to connect yet).

- **D135 applied:** ST-306 ×2 → Ganter GN 421-M5-25-NI, ST-308 ×2 → GN 421-M5-15-NI, in `stcad/bom.py`, `stcad/joints.py` (new `CATALOGUE_G`, joint std "GN 421"), `tools/production/cost_model.py`, the P2 order plan and the P1 shopping list. Hinge pin 31.3 g in `stcad/assembly.py`; coin-screw joint no longer counted twice.
- **P1 mass check rerun:** wedge 0.619 → **0.585 kg**, head + wedge 6.846 → **6.812 kg**, head alone 6.227 kg unchanged, all checks pass. Production figures: wedge set 0.599 kg, head + wedge **5.739 kg** (D91: 5.75).
- **Weight study** kept as a record of the figures before D135 (frozen joint rows), with a section "Applied"; `--check` ok.
- **Cost:** landed **EUR 1,488 / 1,246 / 1,117** (sets; GN 421 at list price, was 1,483 / 1,242 / 1,112), workbook 0 errors. P2 **EUR 17,934**. Line model unchanged.
- **Phase 7:** new P1 check **P1-W1** (latitude clamp with P5, one hour, no creep).
- **ST-309 (Q113, pending):** carried on as M3 × 20 stainless in the joint table, parts list and shopping list.
- **Scarce chips, third re-check** (LCSC feed): all five codes 0. Win Source step for the MT6835 still **22 Dec 2026**.
- **Working book Edition 12.**

Firmware and apps not touched. Nothing has run on hardware.

## Known gaps

- **Scarce chips:** the MT6835 blocks P0 until samples, an LCSC restock or a broker lot arrives. TPS25751 waits on Mouser (15 Jan 2027).
- **Weight:** the head alone is 5.14 kg against 5.1 kg; that waits for the CNC cartridge housings (reducer drawings).
- **Estimates until quoted:** moulds (CAN-RFQ-006), CNC parts and boards (CAN-RFQ-008/-009), the ST-613 overlay, GN 421 at volume (list price used).
- **GN 421 mass** is an upper estimate (6.0 / 5.0 g); weigh them when the P1 parts arrive.
- **Clamp:** no current catalogue clamp within 13 mm and 75 g other than the discontinued DDC-60i.
- **Stale file:** `hardware/fab/print-plates.csv` says ST-611 is 11.0 mm tall; the current code gives 8.0 (the regenerated line was not committed). Check which light pipe the P1 print plate should carry, then regenerate it.
- **Read from search-engine text only:** the MISUMI code list and Mouser's stock.
- **Carried over:** the 603-M handle path (Destaco STEP); KA3305P current in 1 mA steps (recorded only); the Turned ST-934 picture was not redrawn.

## Next, in order

### If nothing has arrived and no quote is back

1. **Q113**, as I answer it: record **D136**. If M3 × 20 (recommended): take "pending" off `stcad/joints.py`, `stcad/bom.py`, `stcad/fab.py` and the Phase 3 joint row, and rerun the parts list and shopping list. If steel M3 × 25 or a special order: change the same places, with a source and price found on the web.
2. **Print plate:** settle the ST-611 height in `print-plates.csv` (see Known gaps) and regenerate `hardware/fab/`; commit only the files whose content changed (the CNC PDFs change only their timestamps).
3. **Scarce chips:**
   - Put what I report into `hardware/bom/p1-scarce-chips.md` and `tools/order_plan.py`, then rerun the order plan.
   - Read LCSC again: its product-data feed `wmsc.lcsc.com/ftps/wm/product/detail?productCode=<code>` answers. Record the date.
   - If it is **22 Dec 2026 or later** and the MT6835 still has no source, walk me through the Win Source quote, point and click (D134). Ask for 6 pcs, the date code, photos of the label and a certificate of conformance.
4. **Destaco STEP:** if I send it:
   - check the handle's path and the retracted and extended lengths against ST-930 rev C (`tools/production/board_jigs_frame.py`, check `clamp_reach`);
   - change the upright if needed, and rerun `board_jigs.py --check`.
5. Then stop:
   - update the progress notes and `CLAUDE.md`;
   - rebuild the working book if the content changed (raise the edition) and send it to me;
   - write the next prompt;
   - merge.

### If P0 results or quotes have arrived

1. File every quote in `hardware/production/rfq/<package>/quotes/`.
2. Put the quoted prices into the matching script, labelled "quoted" with the date:
   - `tools/production/cost_model.py`:
     - gaskets in `FOAM_EUR`, ST-613, ST-614;
     - motors, pulleys, belts, clamp;
     - moulded pieces in `MOULD_USD` and `MOULD_SMALL_USD`;
     - CNC parts ST-331/302/305/301/304;
     - boards ST-501/520/602 and their chips;
     - remove the matching `RFQ_ASKED` note;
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
- Ask before decisions not in the log (next question **Q114**, next decision **D136**).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- Every graphic in Turned (D118). Every HTML page has a Day/Night toggle (night = #FF3B30 on black).
- Markdown and HTML deliverables are also sent to me as files. A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
