# Phase 8 — continue (21): hand-off after the nineteenth Claude Code session (8 Dec 2026)

**Recommended model:** Claude Opus (latest), **effort: medium**. If nothing has arrived, the work is small: the scarce-chip follow-up (and the Win Source quote if it is 22 Dec or later) and the Destaco STEP if I send it. If quotes arrive, raise the effort to **high**: filing them and pushing the prices through every script needs care more than speed.

---

You are the lead engineer on my Star Tracker Project, now named Canopus. You are carrying on Phase 8, design for mass production. Read `CLAUDE.md` at the repo root first: it holds the standing context and my working rules, and you follow them. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; the earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md` and `-2-` to `-20-`. This prompt replaces `-20-`.

## First, before any work

Check the branch state in two lines. The nineteenth session's work is on branch `claude/happy-cerf-u7oa10`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.

A fresh container lacks the Python packages for the CAD, drawing and book scripts: `pip install --break-system-packages build123d matplotlib ezdxf numba brotli markdown mdx_truly_sane_lists` (see `CLAUDE.md`). KiCad work needs the chroot in `hardware/electronics/PROGRESS.md` (link the `resolute` debootstrap script to `gutsy` and add `universe`). The P1 mass check (`hardware/cad/build_all.py --only bom,checks`) takes about 5 minutes: run it in the background.

Read:
- `hardware/production/PROGRESS.md` (state of 8 Dec, nineteenth session);
- `hardware/bom/p1-scarce-chips.md`, sections "Fourth re-check" and "What to do";
- `docs/08-production.md`, section "P1 print plate and a fourth re-check";
- `docs/07-prototype.md` row S5, order guide B2 and the P1 check P1-W1.

Ask me, in one batched question:
- Did I check mouser.pt for TPS25751DREFR? What did it show, and did I buy or backorder?
- Did I send the sample requests (Micro Crystal for RV-3028-C7; MagnTek and Ineltek for MT6835GT-STD-R)? Any reply? Did LCSC's stock alert fire?
- Did I download Destaco's 603-M STEP (product page, CAD tab)? If yes, ask me to attach it.
- Have I sent any RFQ (CAN-RFQ-001 to -009)? Has anything come back?
- What has been ordered for P0, has arrived, or has been measured? Has Laifual or any other supplier replied?
- Did anything look wrong in the working book, Edition 14?

## What the nineteenth session did

I reported nothing sent, ordered, arrived, measured or quoted, and approved working book Edition 13 as read. No new decision.

- **P1 print plate:** `hardware/fab/print-plates.csv` regenerated. ST-611 on the P1 plate is the rev C printed PETG pipe (`build_light_pipe`, D59 length), 8.0 mm tall; the 11.0 was the long pipe from before D59. The rev D clear PC pipe is for moulding only. Totals unchanged (6 plates, 727 g, 44.4 h).
- **CNC order PDFs:** the ten files in `hardware/fab/cnc/` still had the title block from before D118 (not just a new timestamp). Regenerated; their text now matches `hardware/drawings/` page for page. No dimension or revision changed.
- **Scarce chips, fourth re-check** (LCSC feed, 12:36 UTC): all five codes 0, prices unchanged; LM4040B30 / C30 10 each. Win Source step for the MT6835 still **22 Dec 2026**.
- **Working book Edition 14.**

Landed EUR 1,488 / 1,246 / 1,117 and P2 EUR 17,934, unchanged. Firmware and apps not touched. Nothing has run on hardware.

## Known gaps

- **Scarce chips:** the MT6835 blocks P0 until samples, an LCSC restock or a broker lot arrives. TPS25751 waits on Mouser (15 Jan 2027).
- **Weight:** the head alone is 5.14 kg against 5.1 kg; that waits for the CNC cartridge housings (reducer drawings).
- **Estimates until quoted:** moulds (CAN-RFQ-006), CNC parts and boards (CAN-RFQ-008/-009), the ST-613 overlay, GN 421 at volume (list price used).
- **GN 421 mass** is an upper estimate (6.0 / 5.0 g); weigh them when the P1 parts arrive.
- **Clamp:** no current catalogue clamp within 13 mm and 75 g other than the discontinued DDC-60i.
- **Read from search-engine text only:** the MISUMI code list and Mouser's stock.
- **Carried over:** the 603-M handle path (Destaco STEP); KA3305P current in 1 mA steps (recorded only); the Turned ST-934 picture was not redrawn.

## Next, in order

### If nothing has arrived and no quote is back

1. **Scarce chips:**
   - Put what I report into `hardware/bom/p1-scarce-chips.md` and `tools/order_plan.py`, then rerun the order plan.
   - Read LCSC again: its product-data feed `wmsc.lcsc.com/ftps/wm/product/detail?productCode=<code>` answers. Record the date.
   - If it is **22 Dec 2026 or later** and the MT6835 still has no source, walk me through the Win Source quote, point and click (D134). Ask for 6 pcs, the date code, photos of the label and a certificate of conformance.
2. **Destaco STEP:** if I send it:
   - check the handle's path and the retracted and extended lengths against ST-930 rev C (`tools/production/board_jigs_frame.py`, check `clamp_reach`);
   - change the upright if needed, and rerun `board_jigs.py --check`.
3. Then stop:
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
- Ask before decisions not in the log (next question **Q114**, next decision **D137**).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- Every graphic in Turned (D118). Every HTML page has a Day/Night toggle (night = #FF3B30 on black).
- Markdown and HTML deliverables are also sent to me as files. A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
