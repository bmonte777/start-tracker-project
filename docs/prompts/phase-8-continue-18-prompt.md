# Phase 8 — continue (18): hand-off after the sixteenth Claude Code session (8 Dec 2026)

**Recommended model:** Claude Opus (latest), **effort: medium**. If nothing has arrived, the work is small: follow up the scarce chips with whatever I report, the Win Source quote for the MT6835 if it is 22 Dec or later, the Destaco STEP if I send it, and one optional weight study. If quotes arrive, raise the effort to **high**: filing them and pushing the prices through every script needs care more than speed.

---

You are the lead engineer on my Star Tracker Project, now named Canopus. You are carrying on Phase 8, design for mass production. Read `CLAUDE.md` at the repo root first: it holds the standing context and my working rules, and you follow them. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; the earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md` and `-2-` to `-17-`. This prompt replaces `-17-`.

## First, before any work

Check the branch state in two lines. The sixteenth session's work is on branch `claude/hopeful-feynman-790yfn`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.

A fresh container lacks the Python packages for the CAD, drawing and book scripts: `pip install --break-system-packages build123d matplotlib ezdxf numba brotli markdown mdx_truly_sane_lists` (see `CLAUDE.md`). KiCad work needs the chroot in `hardware/electronics/PROGRESS.md` (sixteenth-session note: link the `resolute` debootstrap script to `gutsy` and add `universe`).

Read:
- `hardware/production/PROGRESS.md` (state of 8 Dec, sixteenth session);
- `hardware/bom/p1-scarce-chips.md`, sections "Re-check" and "What to do";
- `docs/08-production.md`, section "Re-check, and four carried-over gaps closed", and the deliverables table;
- `docs/07-prototype.md` row S5 and order guide B2.

Ask me, in one batched question:
- Did I check **mouser.pt** for TPS25751DREFR? What did it show, and did I buy or backorder?
- Did I send the sample requests (Micro Crystal for RV-3028-C7; MagnTek and Ineltek for MT6835GT-STD-R)? Any reply? Did LCSC's stock alert fire?
- Did I download Destaco's 603-M STEP (product page, CAD tab)? If yes, ask me to attach it.
- Have I sent any RFQ (CAN-RFQ-001 to -009)? Has anything come back?
- What has been ordered for P0, has arrived, or has been measured? Has Laifual or any other supplier replied?
- Have I installed the Turned builds (Android APK and Windows installer 0.6.0 of 7 Dec), and is anything wrong on my phone or PC?
- Did anything look wrong in the re-check record, the ST-934 fab files or the working book, Edition 10?

## What the sixteenth session did

- I reported nothing sent, ordered, arrived, measured or quoted. No new question or decision.
- **Scarce chips re-checked** the same day through LCSC's product data: all five codes still 0. C3304278, the RV-3028-C7 QA grade, was read for the first time. Mouser is still unreadable from the container; copies of its pages in search results disagree and have no date, so only my own look counts. The broker step for the MT6835 is now dated **22 Dec 2026**.
- **ST-934 ground-pour sliver fixed.** The real neck was R16 pin 2's lower thermal spoke on a 0.09 mm strip of the front pour. SMD ground pads that already have a ground track now join the pour solidly (58 pads). DRC: 0 errors, **0 warnings**, 0 unconnected. Fab files regenerated.
- **LM4040B30** (ST-934 U6): 10 in stock. The same-pad alternative is **LM4040C30IDCKR, LCSC C701882**; the station's calibration absorbs its 0.5 %. It is named in the P2 order guide (order F, step 8).
- **ST-613 overlay price:** no public price list exists. The estimate is kept and the source note updated; workbook totals unchanged.
- **P1 assembly:** the +Y cell holder is turned to face the cells; no overlaps; checks unchanged.
- **P2 order plan** rerun (it picked up ST-930 rev C's stud line).
- **Working book Edition 10.**
- Landed EUR 1,483 / 1,242 / 1,112; P2 EUR 17,900. Firmware and apps not touched. Nothing has run on hardware.

## Known gaps

- **Scarce chips:** the MT6835 blocks P0 until samples, an LCSC restock or a broker lot arrives. TPS25751 waits on Mouser (15 Jan 2027).
- **Weight:** head plus wedge about 5.77 kg against D91's 5.75 kg.
- **Estimates until quoted:** moulds (CAN-RFQ-006), CNC parts and boards (CAN-RFQ-008/-009), the ST-613 overlay.
- **Clamp:** no current catalogue clamp within 13 mm and 75 g other than the discontinued DDC-60i.
- **Read from search-engine text only:** the MISUMI code list and Mouser's stock.
- **Carried over:**
  - the 603-M handle path, to be checked in Destaco's STEP;
  - KA3305P current in 1 mA steps (recorded only);
  - the Turned ST-934 picture `docs/img/08-st934-board.png` was not redrawn (the pour changed only at pad edges).

## Next, in order

### If nothing has arrived and no quote is back

1. **Scarce chips:**
   - Put what I report into `hardware/bom/p1-scarce-chips.md` and `tools/order_plan.py`, then rerun the order plan.
   - Read LCSC again: its product-data feed `wmsc.lcsc.com/ftps/wm/product/detail?productCode=<code>` answers. Record the date.
   - If it is **22 Dec 2026 or later** and the MT6835 still has no source, walk me through the Win Source quote, point and click (D134). Ask for 6 pcs, the date code, photos of the label and a certificate of conformance.
2. **Destaco STEP:** if I send it:
   - check the handle's path and the retracted and extended lengths against ST-930 rev C (`tools/production/board_jigs_frame.py`, check `clamp_reach`);
   - change the upright if needed, and rerun `board_jigs.py --check`.
3. **Optional, only after asking:** a weight study for the 20 g over D91 among the non-reducer parts (base plate ribs, wedge pockets, fasteners). Give it as **Q112** with a recommendation, carry on with the recommended option marked "pending approval", and change no drawing until I approve.
4. Then stop:
   - update the progress notes;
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
- Ask before decisions not in the log (next question **Q112**, next decision **D135**).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- Every graphic in Turned (D118). Every HTML page has a Day/Night toggle (night = #FF3B30 on black).
- Markdown and HTML deliverables are also sent to me as files. A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
