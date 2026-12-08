# Phase 8 — Design for mass production: progress notes

So a new chat can carry on. Brief: `docs/prompts/phase-8-prompt.md` (Project `claude/phase-8-prompt.md`). Document: `docs/08-production.md` (Project copy `claude/09-production.md`; Docs version "Phase 8 — Design for mass production", https://claude.ai/artifact/SLxdWy4yw5mBx9BivGkV6M).

**7 Dec 2026 (seventh session):** documents follow Turned (D118): the four RFQs (HTML + PDF), pack build plan, box dieline and panel label, quick-start card, box label, foam-layer sheets, probe maps and fixture/jig drawings regenerated from their scripts; fonts embedded (base64 WOFF2 in the HTML via `tools/style/turned_doc.py`, TrueType in the PDFs); no content, price or part number changed.

## State (8 Dec 2026 — twenty-second Claude Code session)

- **Still on hold for P0.** Bruno, 8 Dec: nothing yet on any front (mouser.pt, samples, LCSC alert, Destaco STEP, RFQs, orders, replies); working book Ed. 16 approved as read. No new question or decision.
- **Repo:** branch `claude/trusting-bohr-oke4qo` from `main` (after PR 37).
- **Scarce chips, seventh re-check** (LCSC feed 14:31 UTC): all five codes 0, prices unchanged; LM4040B30 / C30 10 each. `hardware/bom/p1-scarce-chips.md`, `tools/order_plan.py` (rerun), Phase 8 doc. Broker step still 22 Dec 2026.
- Landed EUR 1,488 / 1,246 / 1,117; P2 EUR 17,934 (unchanged). Firmware, apps, CAD not touched.
- **Working book Edition 17.** Next question **Q114**, next decision **D137**. Hand-off prompt: `docs/prompts/phase-8-continue-24-prompt.md`.

## State (8 Dec 2026 — twenty-first Claude Code session)

- **Still on hold for P0.** Bruno, 8 Dec: nothing yet on any front (mouser.pt, samples, LCSC alert, Destaco STEP, RFQs, orders, replies); working book Ed. 15 approved as read. No new question or decision.
- **Repo:** branch `claude/focused-mccarthy-8t3v28` from `main` (after PR 36).
- **Scarce chips, sixth re-check** (LCSC feed 14:11 UTC): all five codes 0, prices unchanged; LM4040B30 / C30 10 each. `hardware/bom/p1-scarce-chips.md`, `tools/order_plan.py` (rerun), Phase 8 doc. Broker step still 22 Dec 2026.
- Landed EUR 1,488 / 1,246 / 1,117; P2 EUR 17,934 (unchanged). Firmware, apps, CAD not touched.
- **Working book Edition 16.** Next question **Q114**, next decision **D137**. Hand-off prompt: `docs/prompts/phase-8-continue-23-prompt.md`.

## State (8 Dec 2026 — twentieth Claude Code session)

- **Still on hold for P0.** Bruno, 8 Dec: nothing yet on any front (mouser.pt, samples, LCSC alert, Destaco STEP, RFQs, orders, replies); working book Ed. 14 approved as read. No new question or decision.
- **Repo:** branch `claude/happy-hawking-vj3k7s` from `main` (after PR 35).
- **Scarce chips, fifth re-check** (LCSC feed 12:46 UTC): all five codes 0, prices unchanged; LM4040B30 / C30 10 each. `hardware/bom/p1-scarce-chips.md`, `tools/order_plan.py` (rerun, 69 lines, totals unchanged), Phase 8 doc. Broker step still 22 Dec 2026.
- Landed EUR 1,488 / 1,246 / 1,117; P2 EUR 17,934 (unchanged). Firmware, apps, CAD not touched.
- **Working book Edition 15.** Next question **Q114**, next decision **D137**. Hand-off prompt: `docs/prompts/phase-8-continue-22-prompt.md`.

## State (8 Dec 2026 — nineteenth Claude Code session)

- **Still on hold for P0.** Bruno, 8 Dec: nothing sent, ordered, arrived, measured or quoted; no supplier reply; mouser.pt, samples, LCSC alert and Destaco STEP not done; working book Ed. 13 approved as read.
- **Repo:** branch `claude/happy-cerf-u7oa10` from `main` (after PR 34).
- **Print plate:** `hardware/fab/print-plates.csv` regenerated (`build_all.py --only fab`): ST-611 is the P1 rev C printed pipe, 8.0 mm tall (the 11.0 was the pre-D59 long pipe). Totals unchanged (6 plates, 727 g, 44.4 h).
- **CNC PDFs** `hardware/fab/cnc/*.pdf` (10 files) were stale: old title block from before D118. Regenerated; text identical to `hardware/drawings/` page for page. Committed.
- **Scarce chips, fourth re-check** (LCSC feed 12:36 UTC): all five codes 0, prices unchanged; LM4040B30 / C30 10 each. `hardware/bom/p1-scarce-chips.md`, `tools/order_plan.py` (rerun, totals unchanged). Broker step still 22 Dec 2026.
- **Not done:** Destaco STEP check (no file); KA3305P 1 mA steps (recorded only).
- Landed EUR 1,488 / 1,246 / 1,117; P2 EUR 17,934 (unchanged). Firmware and apps not touched.
- **Working book Edition 14.** Next question **Q114**, next decision **D137**. Hand-off prompt: `docs/prompts/phase-8-continue-21-prompt.md`.

## State (8 Dec 2026 — eighteenth Claude Code session)

- **Still on hold for P0.** Bruno, 8 Dec: Q112 → **A** (D135). Nothing sent, ordered, arrived, measured or quoted; no supplier reply; mouser.pt, samples, LCSC alert and Destaco STEP not done. The 0.6.0 Android and Windows builds are installed and work (no head to connect yet).
- **Repo:** branch `claude/friendly-brahmagupta-u5lgut` from `main` (after PR 32).
- **D135 applied:** ST-306 / ST-308 → Ganter GN 421-M5-25-NI / -M5-15-NI in `stcad/bom.py` (JW Winco list USD 1.96 / 1.47), `tools/production/cost_model.py` (override, label "list price"), `stcad/fab.py` (pending mark removed). `stcad/joints.py`: new `CATALOGUE_G` (GN 421 6.0 / 5.0 g, DIN 464 M3 5.0 g, coin 3/8 × 10 = 0 because ST-332 is modelled); joint std "GN 421" (key "none"; `assembly_line.py` times it as a thumb screw). `stcad/assembly.py`: hinge pin 31.3 g.
- **P1 mass check rerun** (`build_all.py --only bom,checks`, 5 min): wedge 0.619 → **0.585 kg**, head + wedge 6.846 → **6.812 kg**, head alone 6.227 (unchanged), all checks pass. Phase 3 doc: joint rows and a dated mass note.
- **Weight study** frozen as a record (`BOOKED_JOINTS`, `_booked_screw_g` keep the pre-D135 figures); new section 5 "Applied"; `--check` now tests that the P1 check moved by the corrections + option A (ok).
- **Cost:** landed **EUR 1,488 / 1,246 / 1,117** (sets), 1,781 / 1,498 / 1,326 (housed); workbook recalculated, 0 errors in 1,020 formulas. P2 order plan **EUR 17,934** (ST-306/308 in order J). Line model unchanged.
- **Phase 7 doc:** new P1 check **P1-W1** (latitude clamp with P5, 1 h, no creep; fallback stainless DIN 464 knobs).
- **ST-309 (Q113 → D136, approved "M3 × 20 stainless, go ahead"):** no stainless DIN 464 M3 × 25 stocked anywhere (Elesa+Ganter/TME and JW Winco stop at M3 × 20; Kipp K0140 and Blohm start at M4; Halder and McMaster stop at 16). The tower tap is 12 deep blind, so M3 × 20 gives the same travel. Applied: joint M3 × 20, parts list and shopping list SAM Screws and more 4641320 (EUR 4.69 incl. VAT, in stock), production Elesa+Ganter DIN464-M3-20-NI.
- **Scarce chips, third re-check** (LCSC feed 11:25 UTC): all five codes 0, prices unchanged; LM4040B30 / C30 10 each. Recorded in `hardware/bom/p1-scarce-chips.md`, `tools/order_plan.py` (rerun). Broker step still 22 Dec 2026.
- **Noticed, not changed:** `build_all.py --only fab` regenerates `hardware/fab/print-plates.csv` with ST-611 tallest 8.0 instead of 11.0 (committed file is stale against the code); reverted to keep this change scoped; check with the next P1 print-order review.
- **Working book Edition 12, then 13 with D136.** Next question **Q114**, next decision **D137**. Hand-off prompt: `docs/prompts/phase-8-continue-20-prompt.md`.

## State (8 Dec 2026 — seventeenth Claude Code session)

- **Still on hold for P0.** Bruno, 8 Dec: nothing yet on any front: mouser.pt not looked at, no sample requests sent, no LCSC stock alert, Destaco STEP not downloaded, no RFQ sent, nothing ordered/arrived/measured, no supplier reply, 0.6.0 not installed, nothing wrong reported in the sixteenth session's work. He approved the recommended path (re-check, weight study as Q112).
- **Repo:** branch `claude/quirky-curie-i5z6l3` from `main` (after PR 31).
- **Scarce chips, second same-day re-check** (LCSC feed, 10:55 UTC): C30169739, C2932578, C2984637, C3019759, C3304278 all 0, prices unchanged; LM4040B30 C2156877 and LM4040C30 C701882 10 each. Recorded in `hardware/bom/p1-scarce-chips.md` and the notes of `tools/order_plan.py` (rerun: 69 lines, totals unchanged). Win Source step still **22 Dec 2026**.
- **Weight study** (`tools/production/weight_study.py --check` ok → `hardware/production/weight/`, figure `docs/img/08-weight-study.png`): wedge set built part by part; booked 0.633 kg (reproduces the documented figure). **Three bookkeeping errors:** coin screw ST-332 counted twice (−14.0 g), hinge pin booked 41 g vs 31.3 g drawn (−9.7 g), stainless DIN 464 thumb screws booked 8–9 g vs catalogue 16.7–18.7 g (+38.4 g) → **0.647 kg, 5.787 kg together**. **Q112 (pending):** GN 421-M5-25-NI / -M5-15-NI for ST-306 / ST-308 → 0.599 kg, **5.739 kg**, ≤ +EUR 3.9 per head; option B (ribs 4 mm, Ti pin) still 17 g over; option C restate D91. `parts_struct.build_wedge_lower/upper(rib=)` and `build_base(rib_w=)` take the rib width as an argument (defaults unchanged; drawings not rebuilt).
- **Found:** Accu marks its stainless DIN 464 range discontinued and out of stock (P1 source of ST-306/308/309). P1 shopping list (`stcad/fab.py` → `hardware/fab/shopping-list.csv`) names the GN 421 screws, marked pending Q112; ST-309 stays stainless DIN 464 M3 × 25 (new source still to find).
- **Not changed until Q112 is approved:** parts list, cost model, P2 order plan, `stcad/joints.py` / `assembly.py` masses and the P1 mass check (`out/checks.json`).
- **Not done:** Destaco STEP check (no file); KA3305P 1 mA steps (recorded only).
- Landed EUR 1,483 / 1,242 / 1,112; P2 EUR 17,900 (unchanged). Firmware and apps not touched.
- **Working book Edition 11.** Next question **Q113**, next decision **D135**. Hand-off prompt: `docs/prompts/phase-8-continue-19-prompt.md`.

## State (8 Dec 2026 — sixteenth Claude Code session)

- **Still on hold for P0.** Bruno, 8 Dec: nothing sent, ordered, arrived, measured or quoted; no supplier reply; no samples asked yet; Destaco STEP not downloaded; 0.6.0 not installed; nothing wrong reported in the fifteenth session's work. No new question or decision.
- **Repo:** branch `claude/hopeful-feynman-790yfn` from `main` (after PR 30).
- **Scarce chips re-checked** (same day, LCSC product-data feed read directly): C30169739, C2932578, C2984637, C3019759, C3304278 all 0 (C3304278 read for the first time). Mouser still unreadable here; search-engine copies of its pages disagree and are undated (8,627 / 2,012), so Bruno's look at mouser.pt is the only reliable reading. MT6835 broker step dated **22 Dec 2026**. Recorded in `hardware/bom/p1-scarce-chips.md` ("Re-check"), `tools/order_plan.py` (notes only; 69 lines, totals unchanged), Phase 7 doc S5 and guide B2.
- **ST-934 sliver fixed:** the neck was R16 pin 2's lower thermal spoke on a 0.09 mm strip of F.Cu pour (DRC placed it at the zone corner). `design.py` `solid_tracked_gnd_pads()`: SMD ground pads with their own ground track join the pours solidly (58 pads). DRC 0 errors / **0 warnings** / 0 unconnected, parity 0; `pathwidth.py` all ok; fab files and KiCad renders regenerated. Turned picture `08-st934-board.png` not redrawn (pour change at pad edges only).
- **LM4040B30** (ST-934 U6): 10 at LCSC on 8 Dec. Same-pad alternative **LM4040C30IDCKR C701882** (±0.5 %, 10 in stock; the station's per-channel calibration absorbs it). Named in `design.py` and the P2 order guide (order F, step 8).
- **ST-613 overlay price:** no public price list (Maverick Label, Express Corp, MPC: quote forms; Labelprint24 calculator has no polyester). Estimate kept; cost-model note updated; workbook regenerated and recalculated (0 errors), totals unchanged.
- **P1 assembly:** the +Y cell holder turned 180° about Z (`stcad/assembly.py`), as in the production fit check; no overlaps; `out/checks.json` unchanged; assembly STEPs regenerated.
- **P2 order plan** rerun: takes in ST-930 rev C's stud and nuts (text; EUR 15 unchanged).
- **Not done:** Destaco STEP check (Bruno downloads it); KA3305P 1 mA current steps (recorded only).
- Landed EUR 1,483 / 1,242 / 1,112; P2 EUR 17,900; jigs EUR 1,334. Firmware and apps not touched.
- **Working book Edition 10.** Next question **Q112**, next decision **D135**. Hand-off prompt: `docs/prompts/phase-8-continue-18-prompt.md`.

## State (8 Dec 2026 — fifteenth Claude Code session)

- **Still on hold for P0.** Bruno, 8 Dec: nothing sent, ordered, arrived, measured or quoted; no supplier reply; 0.6.0 not installed; CAN-RFQ-008, -009 and working book Ed. 8 read right. **Q111 → D134** (broker for the prototypes' scarce chips, only after a franchised search finds nothing; checked on arrival; P2 and production keep D90).
- **Repo:** branch `claude/wonderful-davinci-7on8mb` from `main` (after PR 29).
- **Sourcing search** (`hardware/bom/p1-scarce-chips.md`, read 8 Dec, four research passes; many distributor sites refuse automated reading, each figure says how it was read):
  - TPS25751DREFR: no franchised stock found; Mouser unreadable (78 on 1 Nov; 12,000 due 15 Jan 2027 = earliest); DigiKey 7 Oct 2027. TPS25751ADREFR fits the pads but needs its own config image (liquid detect on GPIO0/2), no stock. Brokers HS-Electronik, HQ Online.
  - MT6835GT-STD-R: 0 everywhere, DigiKey no backorders; A10K sold out. Samples: MagnTek form, Ineltek. Broker Win Source 28,430 at USD 1.40–1.80. **Blocks P0** (ST-520 U1): order ST-520 with U1 unticked if needed.
  - RV-3028-C7: 0 everywhere (DigiKey QA 30 Apr, QC 7 May 2027); Micro Crystal free samples (5 pcs). Order codes QC 203591-MG01, QA 203603-MG01; LCSC QA C3304278.
- **Applied:** `tools/order_plan.py` lines ST-506/513/521 (supplier, link, stock, date; prices unchanged, totals unchanged), Phase 4 doc 8.3 (`compose_doc.py`, `status.json`, `docs/04-electronics.md`), Phase 7 doc S1/S3/S5 and order guide B2, bring-up companion section "Chips bought from a broker (D134, prototypes only)". P2 sources unchanged (JLCPCB Global sourcing, D90).
- **Destaco 603-M** checked against data sheet MC-SLA-7/8 and destaco.com: plunger **tapped** M8 × 25.4 (spindle not supplied); handle drops past the flange plane when open. **ST-930 rev C** (`board_jigs_frame.py`): M8 × 65 stud, ST-930-7 bore 8.5 + hex nut pocket, upright 92 high with ±5 slots; new check `clamp_reach` ok (tip 32.5 above coupling, 17 needed; handle clear 9.2; 18 mm in the plunger). Jigs EUR 1,333.66 unchanged. STEP not downloadable automatically (Vercel bot check): Bruno downloads it.
- **MISUMI:** code list (snippets) shows only GPA20GT2090-A-H4/H5/H6 for 20T; -P5 not listed. CAN-RFQ-007 README updated.
- **Working book:** Edition 9 (610 pages; adds the sourcing record).
- **Checks:** board jigs `--check` all ok; order plan rerun (69 lines, wave totals unchanged); bring-up companion 39 checks; book built. Cost model, P2 plan, firmware and apps not touched (no input changed).
- Next question **Q112**, next decision **D135**. Hand-off prompt: `docs/prompts/phase-8-continue-17-prompt.md`.

## State (8 Dec 2026 — fourteenth Claude Code session)

- **Still on hold for P0.** Bruno, 8 Dec: nothing sent, ordered, arrived, measured or quoted; no supplier reply; 0.6.0 not installed; CAN-RFQ-006, -007 and working book Ed. 7 read right. **Q109–Q110 → D132–D133** (belt 200 or 202 mm; the CNC and boards RFQs).
- **Repo:** branch `claude/upbeat-bardeen-24gns1` from `main` (after PR 28).
- **D132 applied:** belt-tension text (290 Hz on 200 mm, 285 Hz on 202 mm; 291 / 286 Hz calculated) in `docs/03-mechanical-design.md`, `docs/02-engineering-spec.md`, `stcad/joints.py`, `docs/guides/p0-build-guide.html`, `assembly_line.py` and the line plan; `params.BELT_L_ALT = 202.0`; ST-206 renamed in the cost model; P2 order plan text.
- **CAN-RFQ-008 CNC parts** (`tools/production/cnc_rfq.py` → `hardware/production/rfq/cnc-parts/`):
  - Lines C1 ST-331, C2 ST-302, C3 ST-305 ×2, C4 ST-301, C5 ST-304 rev D. Set-ups and tolerance frames come from `dfm_parts.PARTS`.
  - FA first article (5 per line, 3.1 certificate), options P (press dowels and bushing) and M (logo); C6/C7 ST-210/211 later.
  - Price to beat EUR 66.43 / 46.78 / 40.22 per head.
  - Suppliers: JLCCNC (C1–C4 only), Xometry Europe, Techmatic, Tecnisata; reserves Rodrimaq, SISMA, Micronorma; anodiser Caetano Coatings.
  - `--check` passes.
- **CAN-RFQ-009 boards** (`tools/production/boards_rfq.py` → `hardware/production/rfq/boards/`):
  - Lines A1 ST-501 rev B, A2 ST-520 rev A ×3, A3 ST-602 rev A, turnkey; 22 lines without an LCSC number listed.
  - Buffer X of the D90 chips; options F (function test on our jigs, D113) and D (2D code, D119).
  - Price to beat EUR 72.08 / 63.12 / 60.23 per head.
  - Suppliers: JLCPCB, Exatronic (Aveiro); reserves HFA, AISLER.
  - `--check` passes. JLCPCB pages refuse automated reading (facts from search-engine text).
- **Finding:** TPS25751DREFR (LCSC C30169739), MT6835GT-STD-R (C2932578; 850 on 24 Nov) and RV-3028-C7 (C3019759) are at 0 at LCSC and DigiKey on 8 Dec. P0/P1 order plan notes updated (`tools/order_plan.py` rerun). **Q111** asks about a broker for P1's few pieces.
- **Cost model:** `RFQ_ASKED` notes point the CNC parts, boards and two chips at the RFQs. Landed unchanged: **EUR 1,483 / 1,242 / 1,112** (component sets), 1,776 / 1,493 / 1,322 (housed). Workbook recalculated, 0 errors (1,020 formulas). P2 EUR 17,900.
- **Working book:** Edition 8 (adds CAN-RFQ-008 and -009).
- **Checks:**
  - RFQ self-tests: drive, moulding, gasket, CNC, boards.
  - Stack-up self-test (outputs unchanged), measure 30 results, P2 order plan self-test (203 lines, EUR 17,900.33), cost workbook 0 errors.
  - Firmware and apps not touched.
- **Open: Q111.** Next question **Q112**, next decision **D134**. Hand-off prompt: `docs/prompts/phase-8-continue-16-prompt.md`.

## State (8 Dec 2026 — thirteenth Claude Code session)

- **Still on hold for P0.** Bruno, 8 Dec: the ten drawings of the twelfth session and working book Ed. 6 read right; nothing ordered, arrived, measured or quoted; no supplier reply; 0.6.0 not installed. **Q106–Q108 → D129–D131** (pack foam seal and RTV connector window; light-pipe overlay; the next two RFQs). The "nothing arrived" path of `docs/prompts/phase-8-continue-14-prompt.md` ran.
- **Repo:** branch `claude/happy-keller-w6q47i` from `main` (after PR 27).
- **Environment:** this container needed `pip install --break-system-packages build123d matplotlib ezdxf numba brotli markdown mdx_truly_sane_lists` (build123d is 0.14 now; drawings unchanged in size and mass).
- **D129/D130 applied:** text in `dfm_parts.py`, `parts_pack.py`, cost model, pack plan, P2 plan, book list, READMEs; pack drawings ST-605/612/610/606/611/613 rebuilt (masses unchanged; pack fit 78 pairs, 0 overlaps); the gasket and pack RFQ zips carry them. ST-612's mould record now says `slides=1` (was only in the text).
- **CAN-RFQ-006 moulded parts** (`tools/production/moulding_rfq.py` → `hardware/production/rfq/moulded-parts/`): M1 top cover, M2 bezel, M3 tray + door (4 lifters), M4 pack shells (2 slides), M5 cell holder ×2, M6 light pipe; T1 samples, DFM review, insert and ASA options; 10,000 shots asked. Self-test: every moulded drawing in one tool; slides, lifters, material, quantity match. **Findings:** the light pipe needs its own tool (clear PC); PA66-GF30 wears aluminium, so M3/M5 ask for steel. Suppliers Socem, MBB Mold, Ineo; DRT, Erofio, Vangest reserve; Protolabs benchmark.
- **CAN-RFQ-007 drive parts** (`tools/production/drive_rfq.py` → `hardware/production/rfq/motors-pulleys-belts-clamp/`): R1/R2 motors with OEM leads (JST PHR-4 crimped), R3 NTC option, P1 20T pulley, P2 60T "drawing to follow", B1 belt 200 or 202 mm, C1 clamp ≤ 13 mm / ≤ 75 g. **Findings:** 200 mm 2MGT is on Gates' North American list only (Europe: 194, 202) → **Q109** (allow 202; ST-207 slots ±3.0 take +1.0 mm; tuner ≈ 285 Hz); DDC-60i gone from Sunwayfoto's store; StepperOnline prices above 100 via sales rep on a blanket order.
- **Line model:** pack RTV bead 30 s, overlay 15 s, door gasket ST-325 (missing since D128). Labour **3.31 / 2.54 / 2.29 h**; own pack EUR 53.94 / 36.72 / 32.91.
- **Cost model:** moulds from `moulded-parts/rfq.json`: seven tools USD 30,000 (was 6 × 4,000) from 500; drive-part notes point at CAN-RFQ-007. Landed **EUR 1,483 / 1,242 / 1,112** (component sets), 1,776 / 1,493 / 1,322 (housed). Workbook recalculated, 0 errors. P2 EUR 17,900 (unchanged; belt name in the order plan updated).
- **Working book:** Edition 7 (adds CAN-RFQ-006 and -007).
- **Checks:** moulding and drive RFQ self-tests, line model, stack-up self-test 13/13, measure 30 results, P2 plan and pilot self-tests, pack plan self-test, cost workbook 0 errors. Firmware and apps not touched.
- **Open: Q109; Q110** (CNC-parts RFQ CAN-RFQ-008 and boards RFQ CAN-RFQ-009 next). Next question **Q111**, next decision **D132**. Hand-off prompt: `docs/prompts/phase-8-continue-15-prompt.md`.

## State (8 Dec 2026 — twelfth Claude Code session)

- **Still on hold for P0.** Bruno, 8 Dec: the six drawings of the eleventh session and working book Ed. 5 read right; nothing ordered, arrived, measured or quoted; 0.6.0 not installed. **Q105 → D128** (door sealed by foam ST-325 like the bezel). The "nothing arrived" path of `docs/prompts/phase-8-continue-13-prompt.md` ran.
- **Repo:** branch `claude/dreamy-mccarthy-vran9u` from `main`.
- **Deliverable 2, rest of the non-reducer parts** (`tools/production/dfm_parts.py`, now 17 entries; index `hardware/production/drawings/README.md`):
  - **Battery pack**, new module `hardware/cad/stcad/parts_pack.py`: ST-605 lower and ST-612 upper shell rev D (PC/ABS FR V-0, 0.5° drafts inward so the outline never grows, split raised 77.5 → 80 so the blade connector sits in a closed window with RTV, two backstop posts, one slide each, label recess); ST-610 rev D foam seal 1.6 → 1.0 inside a 0.8 × 1.0 rim (**Q106 pending**); ST-606 rev D cell holder (PA66-GF30 FR, 44.6 C1.5, pockets open to the edge); ST-611 rev D clear PC pipe without lip; **ST-613 rev A** window overlay (V150 + 467MP, 0.21; **Q107 pending**). Pack fit: 78 pairs, 0 overlaps, outline 50 × 103 × 50 as rev C.
  - **ST-301 rev D** base plate (six ribs 4 wide, hard anodise, lead-in) and **ST-304 rev D** turned 303 pin (8 h6; Misumi PSSFGW is f8).
  - **ST-325 and ST-327 rev D** die-cut gaskets drawn, with DXF. ST-318 rebuilt (D128 text).
  - Bought, not drawn: ST-306, 308, 309, 330, 332.
- **Gasket RFQ CAN-RFQ-005** (`tools/production/gasket_rfq.py` → `hardware/production/rfq/gaskets/`): G1 ST-327, G2 ST-325, G3 ST-610, S 10 sample sets, D dies, O own grade; Stokvis Celix (PT), Marian Europe, Dr. Dietrich Müller, reserve Silex. `--check` passes.
- **Cost model:** FOAM_EUR from the Silex sheet price (GBP 71.36 per 0.915 m²): ST-327 0.95 / 0.60 / 0.45, ST-325 0.60 / 0.40 / 0.30, ST-610 0.75 / 0.45 / 0.35 (was cord); new lines ST-613 overlay (est 0.60 / 0.30 / 0.20) and ST-614 RTV162 (0.10 / 0.08 / 0.06, Bürklin EUR 22 per 83 ml); pack masses from the STEPs; ST-301/304 notes. Landed **EUR 1,482 / 1,231 / 1,106**; workbook recalculated, 0 errors.
- **P2 order plan rev E:** gaskets and overlay in new order **W**; RTV in order L; 203 lines, 23 orders; pilot **EUR 17,900** (floor 15,061); ◆ P1 EUR 8,649. Also picks up the cover masses of the eleventh session (`p2_pilot.py` had not been rerun).
- **Pack build plan and CAN-RFQ-003** follow the rev D pack (step 8: foam seal, RTV-bonded connector, overlay; zip of rev D drawings, 16 files); own pack EUR 53.48 / 36.37 / 32.62 (was 50.18 / 35.68 / 32.12). The RTV bead (about 0.5 min) is not yet in the line minutes.
- **P1 door tape fix:** not needed. T12 is a P2-only test (spec) and P2 has the rev D door without slots.
- **Weight:** pack −1 g, ST-301 +9.3 g; head + wedge about 5.77 kg (D91 ≤ 5.75); head alone 5.14 kg since ST-313 rev D. The CNC reducer housings must win it back.
- **Working book:** Edition 6 (576 pages).
- **Checks:** dfm_parts 17 entries (fit ok, pack fit ok), stack-up self-test (no input changed), measure 30 results, cost model, gasket and foam RFQ self-tests, P2 plan self-test OK. Firmware and apps not touched.
- **Open: Q106, Q107, Q108** (moulding RFQ CAN-RFQ-006 and motors/pulleys/belts/clamp RFQ CAN-RFQ-007 next). **Next question Q109, next decision D129.** Hand-off prompt: `docs/prompts/phase-8-continue-14-prompt.md`.

## State (8 Dec 2026 — eleventh Claude Code session)

- **Still on hold for P0.** Bruno, 8 Dec: ST-331 rev D reads right; nothing ordered, arrived or measured; no supplier reply; no quote; 0.6.0 not installed; working book Ed. 4 fine. **Q100 → D123** (Destaco 603-M); **Q101–Q104 → D124–D127** (no handle; cover 12 screws with the cord inside; bezel foam; door radial seal). The "nothing arrived" path of `docs/prompts/phase-8-continue-12-prompt.md` ran.
- **Repo:** branch `claude/fervent-einstein-6ayndx` from `main`.
- **Deliverable 2 done for every non-reducer part** (`tools/production/dfm_parts.py`, index `hardware/production/drawings/README.md`):
  - **CNC:** ST-302 rev D (true arc slots, slot ends, R3.2 pockets, thread depths) and ST-305 rev D (R2 corners, one solid with true arcs).
  - **Moulded, in `hardware/cad/stcad/parts_mould.py`:**
    - ST-319 rev D: O-ring 3.0 × ID 117–119 in a 4.2 × 2.27 groove on a 1.0 rim; 12 screws.
    - ST-315 rev E: foam 1.6 → 1.0, D99 chamfer, 6.0 bosses. Rev D files removed; `bezel_prod.py` now only writes the port figure.
    - ST-317 rev D: open slots, drafted rails, M3 × 6.
    - ST-318 rev D: foam, top hooks inside the opening, bottom tongues.
  - Each moulded drawing shows the parting line, gates, ejectors and lifters (PartDef `mould`).
  - The fit check runs against the P1 assembly. Its one hit is expected: the door tongue groove in ST-310 rev D.
- **D127 does not fit** (3.5 mm of body under the opening; the tray is wider than a plug bore). The door is drawn with the foam seal: **Q105 pending**. P1's door hook slots are a leak path, outside the gasket.
- **D98 depth corrected:** 2.15 → 2.27 ± 0.08 (S12b-FIX; 2.15 gives 32.8 % at worst case). The stack-up is unchanged; self-test ok.
- **ST-310 rev D interface list** (ledge, 12 bosses, flat foam faces, tongue grooves, no hook slots) is in the drawings README. It is drawn with the CNC housings. **ST-217 is deferred** with the cartridge parts: it sits on the sleeve and the pad, and as a closed shell it needs a split.
- **Cost model:**
  - `QTY_PROD`: ST-723 18, ST-760 79, ST-721 16, ST-722 14.
  - Foam seals ST-325/327 at EUR 1.20 / 0.70 / 0.55 (est, from the Zoro sheet price).
  - ST-324 at 390 mm.
  - MJF masses from the STEPs.
  - Landed **EUR 1,479 / 1,230 / 1,106**; workbook recalculated, 0 errors.
- **Working book:** Edition 5.
- **Checks:** dfm_parts (7 parts, fit ok), stack-up self-test, measure 30 results, cost model. The P1 part volumes are unchanged (checked before and after). Firmware and apps not touched.
- **Next question Q106, next decision D128.** Hand-off prompt: `docs/prompts/phase-8-continue-13-prompt.md`.

## State (8 Dec 2026 — tenth Claude Code session)

- **Still on hold for P0.** Bruno, 7–8 Dec: the P2 order guides and working book Edition 3 read right; nothing ordered, arrived or measured; no supplier reply; no quote; 0.6.0 builds not installed. **Q99 approved → D122** (deliverable 2 now on the parts that do not touch the reducers). The "nothing arrived" path of `docs/prompts/phase-8-continue-11-prompt.md` ran.
- **Repo:** branch `claude/clever-brown-p3ddml` from `main` (after PR 24).
- **ST-930 press frame drawn** (rev B of the jigs): `tools/production/board_jigs_frame.py`, run by `board_jigs.py`; ST-930-1 to -8 (base, platen, bridge, pillars ×4, stop sleeves ×2, coupling, clamp upright), STEP, A4 drawings, picture `iso/ST-930-assembly.png`. Pressure plates now all top out at Z 21.5 (ST-932-3, ST-933-3 thicker) so one fixed stop serves every jig. Checks (closed height, probe stroke 53/53, probe reach from the plate solids, loading gap ≥ 15 mm: ST-931 16.6, tails, pattern, clamp, bushings): all ok.
- **Q100 (pending, carried on as recommended):** Destaco **603-M** straight-line clamp (31.8 mm, 2,670 N, EUR 74.37 Partao) instead of the DE201 (201-U: 440 N, 15.9 mm reach; cannot drive the platen). Next question **Q101**, next decision **D123**.
- **Cost:** frame EUR 336 (was 237 est); jigs EUR 1,334; P2 EUR 17,843 (floor 15,009); order plan 201 lines, ◆ P1 EUR 8,597; landed EUR 1,473 / 1,229 / 1,105. Workbooks recalculated (0 errors). JLCCNC gives prices only after upload and sign-in: plates stay estimates.
- **ST-934 silkscreen cleared:** U5 and J4 references moved, TP4 uses `ST:TestPoint_Pad_D1.0mm_NoSilk`; DRC 0 errors / 0 unconnected; 2 warnings left (0.09 mm ground-pour sliver, pre-existing; DRC marks the zone corner, not the sliver). Fab files regenerated with KiCad 9.0.8 (a resolute chroot at `/opt/kc`; the earlier files were 9.0.9). Picture not re-sent (no visible change).
- **Deliverable 2 started (D122):** GD&T in `hardware/cad/stcad/drawings.py` (PartDef `datums`, `gdt`, `dfm`, `make`; datum symbols on the views; sheet 2 with ISO 1101 frames, set-ups and the DFM record). `tools/production/dfm_parts.py` → `hardware/production/drawings/ST-331-rev-D.*` (wedge top plate; pocket R3.2, dowel holes through, tap depths, set-ups; datums A–D, 8 frames). Sent to Bruno for review. P1 files unchanged.
- **Working book:** Edition 4 (frame drawings, ST-331 rev D, D122).
- **Checks:** board jigs (all), p2_pilot and p2_order_plan self-tests, cost model recalculated. Firmware and apps not touched (not rerun).
- **Hand-off prompt:** `docs/prompts/phase-8-continue-12-prompt.md`.

## State (7 Dec 2026 — ninth Claude Code session)

- **Still on hold for P0.** Bruno, 7 Dec: ST-934 picture looks right (no change); nothing ordered, arrived or measured; no supplier reply; no quote; the 0.6.0 Turned builds not installed yet; nothing wrong in the working book Edition 2. The "nothing arrived" path of `docs/prompts/phase-8-continue-10-prompt.md` ran in full.
- **Repo:** branch `claude/exciting-hypatia-k1jvfr` from `main` (after PR 23).
- **Station gaps 2 and 3 closed** (firmware, station script, driver): bring-up menu item H holds the motor rail (RP2354A test 16); the release image prints `RP2354A firmware x.y.z (MOTR), link protocol n`. **Found and fixed:** the ESP32 console was on USB port A only, so the station on J5 would have seen nothing; console now UART0 + USB. Details in `firmware/PROGRESS.md` and `app/PROGRESS.md`.
- **Deliverable 12, next part:** `tools/production/p2_order_plan.py` → `hardware/production/pilot/p2-order-plan.csv/.xlsx/.json` and `p2-order-guides.md/.html/.pdf` (27 pages). 198 lines, 22 supplier orders A–V in four waves, **EUR 17,745** before VAT (self-test: equals the pilot budget); **EUR 8,597 (48 %) ◆ P1** with the reason per line. Pilot README rev C (section 12).
- **Fix in `p2_pilot.py`:** the spare mainboard and cartridge board had no chips (7 boards / 6 sets, 19 / 18); now ordered (+EUR 49) and self-tested. P2 parts EUR 7,915 floor / 10,750 est; total EUR 14,910 / 17,745.
- **Other findings in the plan:** D98 cord gaskets = 3.0 mm NBR 70 cord, two 8.5 m reels RS PRO 159-1490; the ST-930 press-frame plates are priced but not drawn (draw before G0); ITV4030 fuse not placed by JLCPCB (DigiKey, hand-fitted).
- **Landed cost unchanged:** EUR 1,472 / 1,229 / 1,105 (component sets).
- **Working book:** Edition 3, 518 pages (adds the P2 order plan and guides).
- **Open (for P1):** LM4040B30 stock (alternative LM4040QEEM3-3.0 C2870540); KA3305P current in 1 mA steps (cell-simulator current recorded only); ST-934 silkscreen warnings; ST-930 frame plates to draw. No new question: next question **Q99**, next decision **D122**.
- **Checks:** firmware unit 43/43, check_all 40/40, node 64/64, check-api 47/47, Windows backend 64 passed + 3 skipped, p2_pilot and p2_order_plan self-tests OK, workflow run 47931520392 all green (RP2354A, ESP32-S3, apps). Nothing has run on hardware.
- **Hand-off prompt:** `docs/prompts/phase-8-continue-11-prompt.md`.

## State (7 Dec 2026 — eighth Claude Code session)

- **Still on hold for P0.** Bruno, 7 Dec: Q95–Q96 and Q98 approved → D119–D121; nothing ordered, arrived or measured; no supplier reply; no quote; Turned builds 0.6.0 not installed yet. The "nothing arrived" path of `docs/prompts/phase-8-continue-9-prompt.md` ran in full.
- **Repo:** branch `claude/tender-heisenberg-qazkx9` from `main`.
- **D119:** TZe-231 board-label tape as line E26 of the equipment list (CAN-RFQ-002 now EUR 4,010). **D120:** T10/T11 gear with the P1 order (already in the order plan). **D121:** working book as built.
- **ST-934 jig interface board rev A:** `hardware/electronics/jig-interface/`, fab files `hardware/electronics/fab/st-934/`. Four layers; ERC clean, DRC 0/0, power paths ≥ 0.8 mm. Picture in Turned `docs/img/08-st934-board.png`, sent to Bruno before the fab files. Details in `hardware/electronics/PROGRESS.md`.
- **ST-934 firmware:** `firmware/jig/` (Pico SDK, 1.0.0): host test 90 + 44 checks; UF2 built by the "Firmware and apps" workflow (artifact `st934-jig-firmware`).
- **Station driver:** `app/windows/backend/startracker_desktop/jig_station.py` behind `jigCommand`: ST-934, KA3305P, esptool, OpenOCD, picotool; 14 pytest tests on fake serial ports; `pyserial` added.
- **Cost:** ST-934 EUR 110.26 for two assembled four-layer boards (`tools/production/st934_cost.py`, LCSC snapshot `st934_lcsc.json`). Jigs EUR 1,235; one-off line cost EUR 5,963; P2 EUR 14,870 floor / 17,696 est. Landed: case 1 EUR 1,472 / 1,229 / 1,105 (EUR 1 more at 100 heads); case 2 1,765 / 1,480 / 1,315.
- **Working book:** Edition 2 (adds the ST-934 schematic and the jig firmware README).
- **Open (for P1):** LM4040B30 stock (10 at LCSC; alternative LM4040QEEM3-3.0 C2870540); bring-up menu item 9 cannot hold 10/16 V; the release image prints no RP2354A version line; KA3305P current is read in 1 mA steps, so the cell-simulator current is recorded only. No new question: next question **Q99**, next decision **D122**.
- **Checks:** firmware unit 37/37, protocol 18/18, check_all 40/40, node 64/64, check-api 47/47, Windows backend 66 passed, jig host test 90 + 44, measure tests pass, stack-ups self-test ok. ESP-IDF build and the CI workflows not run.
- **Hand-off prompt:** `docs/prompts/phase-8-continue-10-prompt.md`.

## State (7 Dec 2026 — sixth Claude Code session)

- **Still on hold for P0.** Bruno, 7 Dec: Q90–Q94 approved ("Approve all") → D113–D117; nothing ordered, arrived or measured; no supplier reply; no quote. The "nothing arrived" path of `docs/prompts/phase-8-continue-7-prompt.md` ran, except task 5 (ST-934 in KiCad), left for the next session.
- **Repo:** branch `claude/confident-curie-75w7qz` from `main` (after PR 20).
- **D113–D117 applied:** line model, P2 plan, packaging README, user guide, jig README carry decisions instead of "pending". Approved as recommended, so no number changed.
- **Station app, Board test page (S1, D113):** `app/ui/screens/boards.js`, `app/shared/boardtest.js` (station script of the jig README, limits, MT6835 frame decode, reports JSON/PDF, CSV row, 24 × 12 mm board label), `app/shared/jigsim.js` (simulated station: ST-934 + supply + flashers + board, fault injection). Windows backend `boardSave`, `boardOpenFolder`, `jigCommand` (says the real driver is not there yet). Jig spec changes: K3 load relay + `vload`, plate-ID resistor, wake step needs the gauge to answer on SMBus (VCC alone reads ~6.8 V through the charge FET body diode).
- **Station app, Box label page (S6):** `app/ui/screens/boxlabel.js`, `app/shared/boxlabel.js` (100 × 150 mm, same layout as `box_print.py`).
- **Foam RFQ CAN-RFQ-004:** `tools/production/foam_rfq.py` → `hardware/production/rfq/foam/` (PDF 3 pages, xlsx form, zip of 8 DXF + STEP + layer PDF + picture, message EN and PT, README with contacts and sources). Epoli, Polyformes, GWP Protective; ZFoam reserve. Reply by 15 Jan 2027.
- **P2 test kit:** in `tools/production/p2_pilot.py` (`TEST_KIT`) → `hardware/production/pilot/p2-test-kit.csv`. EUR 813 at G0 (nozzle USD 700 + freight est, stand, clamp, hose, scale, feeler gauges) + EUR 483 of T10/T11 gear moved to the P1 order plan wave 3 (`tools/order_plan.py`, Q96). Field shipping EUR 164 added. P2 plan rev B: total EUR 14,779 floor / 17,606 est.
- **Cost model:** unchanged (no quotes). Landed case 1 EUR 1,471 / 1,229 / 1,105; case 2 1,764 / 1,480 / 1,314.
- **Open questions (pending approval, carried on as recommended):** Q95 board serials (JLCPCB code or station label `ST501-<batch>-<nnnn>`); Q96 T10/T11 gear with the P1 order. Next question **Q97**, next decision **D118**.
- **Checks:** firmware unit 37/37, protocol 18/18, check_all 40/40, node 63/63 (49 + 14 new), check-api 47/47, Windows backend 52 passed, measure tests pass, stack-ups self-test, line model self-test, P2 self-test, foam RFQ self-test. ESP-IDF build and the CI workflows not run.
- **Not done:** ST-934 in KiCad, its Pico firmware and the Windows jig driver; the claude.ai order-plan Sheet artifact does not show the six new wave-3 lines (republish when the P1 order is placed).
- **Hand-off prompt:** `docs/prompts/phase-8-continue-8-prompt.md`.

## State (7 Dec 2026 — fifth Claude Code session)

- **Still on hold for P0.** Bruno, 7 Dec: Q88 and Q89 approved ("Approve both") → D111, D112; nothing new ordered, arrived or measured; no quote. The "nothing arrived" path of `docs/prompts/phase-8-continue-6-prompt.md` ran in full.
- **Repo:** branch `claude/zen-cerf-7k1n1f` from `main`.
- **D111 loaded sample check:** `factory.start {"loaded":true}` (six steps), station-app preset; firmware unit 37/37, node 49/49. Limits `balance.shift` ≥ 0.030 and loaded tracking pending P1 (row 20). **D112** serials `CAN-<batch>-<nnnn>`, `CANPK-…` in the station app and box label.
- **Deliverable 4, rest — board jigs:** `tools/production/board_jigs.py` (+ `board_jigs_data.py` sourced prices, `board_jigs_pads.py` KiCad reader) → `hardware/production/board-jigs/` (README with station-script spec and limits, probe maps, A4 drawings, STEP, iso, cost CSV/JSON). ST-930 frame, ST-931 mainboard (33 probes, 17 from above), ST-932 encoder board (9 + magnet spindle), ST-933 battery board (11), ST-934 interface board (Pico 2). All checks pass (`--check`). EUR 1,168.91 (replaces USD 3,000). Line: +130 s at S1 (Q90). `params.py` gained material POM-C.
- **Deliverable 10 — packaging:** `tools/production/box_and_foam.py` (renamed from packaging.py: name clash with the Python `packaging` module) and `box_print.py` → `hardware/production/packaging/` (README, foam DXF L0–L7, `foam-insert.step`, `foam-layers.pdf`, artwork, `quick-start-card.pdf`, `label/box-label-template.pdf`, images). RAJA CAD4535AES, PE foam 39.9 L, cushion 38–50 g at 1 m (energy method, 50 g fragility assumed), gross 9.2 kg. Box + foam + labels EUR 58.53 / 36.30 / 35.32 (foam: Scatole upper estimate). Pack inside the head (Q91).
- **Deliverable 12, draft — P2 pilot plan:** `hardware/production/pilot/README.md`; `tools/production/p2_pilot.py` (self-test) → `p2-order-quantities.csv`, `p2-tests.csv`, `p2-pilot.json`. Six heads (Q92), gates G0 (P1 report) / G1 first article / G2 sign-off, test allocation, the 20 pending rows mapped, budget parts EUR 7,875 floor / 10,701 est + EUR 5,873 one-off ≈ EUR 16,600. Loaded check on all P2 heads (Q93), field use (Q94). IPX4 nozzle parameters from vendor summaries (no standard text read).
- **Cost model:** tooling EUR 5,873 at every volume (equipment, fixtures, board jigs, label printer); dies USD 1,800 and flexo plate EUR 300 from 500. Labour 3.27 / 2.52 / 2.27 h. Landed case 1: **EUR 1,471 / 1,229 / 1,105**; case 2: 1,764 / 1,480 / 1,314. Reducer target at 1,000 now ≤ EUR 136–186 per head.
- **Docs updated:** `docs/08-production.md` (seventh instalment, new section, cost table, deliverables table), line plan, fixtures README, user guide "What is in the box" (21 pending-P1 items left).
- **App test fix:** the EQ end-to-end test failed by the clock (Capella at 0.3°, refraction rate 0.67″/s); the rate tolerance within 5° of the horizon is now 2″/s.
- **Open questions (pending approval, carried on as recommended):** Q90 board tests at S1; Q91 pack inside the head; Q92 P2 batch of six; Q93 loaded check on every P2 head; Q94 field use. Next question **Q95**, next decision **D113**.
- **Checks:** firmware unit 37/37, protocol 18/18, check_all 40/40, node 49/49, check-api 47/47, measure tests pass, stack-ups self-test, line model self-test, board jigs checks, P2 self-test. Windows backend not rerun (no change; 39 + 3 skipped last run).
- **Hand-off prompt:** `docs/prompts/phase-8-continue-7-prompt.md`.

## State (7 Dec 2026 — fourth Claude Code session)

- **Still on hold for P0.** Bruno, 7 Dec: nothing new ordered, arrived or measured; no supplier reply; no quote. So the "nothing arrived" path of `docs/prompts/phase-8-continue-5-prompt.md` ran in full.
- **Repo:** branch `claude/trusting-brown-s7ahr0` from `main`.
- **PEC run-in (D110):** step 15 `pec` in `factory.cpp` (roll to mid-travel, altitude 30°, three axes at sidereal with flags 0, 20 s lead-in, 2 × 862 s recorded, harmonics 1–12, `pec_install` saves `pec0`–`pec2`, park). Limits `pec.pp` ≤ 60″, `pec.noise_rms` ≤ 8″ (pending P1, row 19), `pec.faults` 0, `pec.saved` 1. Motion-core fix: the encoder error no longer contains the PEC offset (`pec_us`). Firmware unit 35/35. EOL head time 42.5 min.
- **Station app (deliverable 8 part 2):** `app/ui/screens/factory.js`, `app/shared/factory.js`, `qr.js`, `pdfmini.js`; Windows backend `factorySave`/`factoryOpenFolder`; simulator `--station`. Label 62 × 36 mm on TZe-261. Node 47/47, backend 39 + 3 skipped, check-api 47/47. Samples in `hardware/production/assembly/station/`.
- **Equipment RFQ CAN-RFQ-002 (D108):** `tools/production/equipment_rfq.py` → `hardware/production/rfq/equipment/`. One set EUR 3,985.80 excl. VAT (EUR 1,477.73 of it not read on the shop page), +EUR 661 at 1,000 heads. To Bechtle PT, Bürklin, RS, keenlab.
- **Packs (D109):** `tools/production/pack_plan.py` → `hardware/production/packs/` (build plan, cost, record template) and `hardware/production/rfq/battery-pack/` (CAN-RFQ-003 to Jauch and AceOn; drawings zip). Own pack EUR 50.18 / 35.68 / 32.12; break-even bought pack EUR 22.48 / 20.44 (their cells) or 5.18 / 4.37 (ours). Line model: new op "program and calibrate the gauge" (120 s).
- **Fixtures ST-9xx (deliverable 7):** `tools/production/fixtures.py` → `hardware/production/fixtures/` (STEP, STL, A4 drawings, iso, CSV/JSON, fit check). ST-901/902 cartridge nests, ST-903 test plates ×2, ST-904/905 payload dummy, ST-911–913 insert nests, ST-921 pack nest, ST-922 spec only. EUR 648. Needs `numba` for the drawings' iso renders. ST-901/902 pockets must be re-cut from the CNC housing (deliverable 2).
- **Cost model:** tooling lines now equipment (from `equipment_rfq.py`), fixtures (from `fixtures.json`), board jigs USD 3,000 est, electric driver at 1,000. Labour 3.22 / 2.48 / 2.23 h. Landed case 1: EUR 1,424 / 1,191 / 1,068; case 2: 1,717 / 1,443 / 1,278.
- **Open questions (pending approval, carried on as recommended):** Q88 loaded sample check with the payload dummy (1 in 25); Q89 serial and label format (`CAN-<batch>-<nnnn>`, `CANPK-…`, 62 × 36 mm TZe-261). Next question **Q90**, next decision **D111**.
- **Checks:** firmware unit 35/35, check_all 40/40, node 47/47, backend 39 + 3 skipped, check-api 47/47, measure tests pass, stack-ups self-test, line model self-test, pack plan self-test, fixtures fit check 6/6.
- **Hand-off prompt:** `docs/prompts/phase-8-continue-6-prompt.md`.

## State (6 Dec 2026, night — third Claude Code session)

- **Still on hold for P0.** Bruno, 6 Dec (night): nothing ordered, arrived or measured; no supplier reply; no quote. Q82–Q84 approved → D105–D107.
- **Repo:** work on branch `claude/eloquent-mendel-9iphde` from `main` (after PR 17).
- **D105 sealed USB-C, done in design:** ST-501 rev B in `hardware/electronics/mainboard-prod/` (`design.py` runs the rev A design with replacements; GCT USB4725-03-C at J3/J4; D4, R21, TP12, TP15, TP20, TP21 moved; hand tracks redrawn; re-routed; ERC clean, DRC 0 errors, every power path at width). Pictures `docs/img/08-st501-prod-usbc.png` (rev A vs rev B) and `docs/img/08-st501-prod-board.png` (render) were shown to Bruno. Bruno approved the routed board on 7 Dec; fab files in `hardware/electronics/fab/st-501-prod/` (Gerbers, BOM 93 lines, CPL 321 parts, STEP, schematic PDF; only J3/J4 differ from rev A in the BOM). USB4725-03-C has no LCSC number: JLCPCB global sourcing or consigned. ST-315 rev D (production bezel: openings 9.14 × 3.36 R1.43, seal lands 11.00 × 5.50 × 0.15, plug recess 27.0 × 7.5 × 1.0) in `hardware/production/drawings/ST-315-rev-D.*` (`tools/production/bezel_prod.py`, figure `docs/img/08-st315-prod.png`); P1 keeps rev C.
- **D106:** TMC2209 → C2150710 in the P0 order files, the order plan and the parts list. The claude.ai order-plan Sheet artifact still shows the old number until it is republished.
- **D107:** covers moulded from 500 in the cost model.
- **Deliverable 8 part 1 done:**
  - Factory-test mode in the portable firmware (`st_factory.h`, `factory.cpp`; API 1.2 ops `factory.start/status/confirm/abort/limits`), 14 steps, 24 limits (11 pending P1), customer settings saved and put back. 4 new simulator tests; firmware unit 33/33, protocol 18/18, app 40/40, check-api 47/47, check_all 40/40. EOL machine time 12.8 min (calibration 7.1 min of it).
  - Assembly line plan `hardware/production/assembly/assembly-line-plan.md`, generator `tools/production/assembly_line.py` → `operations.csv`, `stations.csv`, `line.json`, `eol-limits.csv`, figure `docs/img/08-line-balance.png`. Six stations S1–S6 for Bruno and one helper; 127.2 operator min per head (146.3 with 15 % allowance); Bruno 74.4 min, helper 71.9 min (balanced); labour 3.17 / 2.44 / 2.19 h per head at 100 / 500 / 1,000; 4.3 / 5.6 / 6.3 heads per day.
  - Cost model now reads its labour hours from `line.json`. Landed per head, case 1 sets: EUR 1,414 / 1,189 / 1,066 at 100 / 500 / 1,000 (was 1,410 / 1,178 / 1,051); case 2 housed: 1,707 / 1,440 / 1,275.
- **Q85–Q87 approved 7 Dec → D108 (equipment list, RFQ, buy at P2 gate), D109 (packs in-house to 100, assembler RFQ from 500), D110 (PEC trained at the factory run-in).** No open questions. Next question **Q88**, next decision **D111**.
- **Hand-off prompt:** `docs/prompts/phase-8-continue-5-prompt.md`.

## State (6 Dec 2026, second Claude Code session)

- **Still on hold.** Bruno, 6 Dec (evening): nothing ordered, arrived or measured; no supplier reply; no quote. Only the two pre-P0 tasks of `docs/prompts/phase-8-continue-3-prompt.md` were done.
- **Repo:** PR 16 merged into `main` (6 Dec 11:01 UTC). Work on branch `claude/focused-mayer-fibvkf` from `main`.
- **Sealed USB-C (D89) → proposal Q82, nothing changed on the board or bezel.** Recommended GCT USB4725-03-C + gasket USBTJ-04 (IP67, 6.55 ± 0.15 mm, 24 pads at 0.50 pitch, rows 2.60 apart, shell slots and pegs at the GT-USB-7051A positions; 5 A, 48 V, 20,000 cycles; DigiKey 3,347; same footprint from Amphenol LTW, Stewart, Kycon). Gasket shoulder 5.05 + 1.50 vs bezel inner face 6.0 → squeeze 0.55 (37 %), RSS ± 0.27 → bezel seal land set from P2 parts. Bezel: openings 9.14 × 3.36 R1.43, 1.0 mm recess around both ports for plug overmoulds (face 2.45 below the outer face). Board: footprint swap, D4 ~0.6 mm east, R21 ~0.2 mm north, redo the hand tracks at J3/J4, re-route, ERC/DRC/pathwidth. Figure `docs/img/08-usbc-fit.png` (`tools/production/usbc_fit.py`). GCT drawing sheets 1–2 checked by eye. Not at LCSC (JLCPCB global sourcing / consigned). Alternatives: SHOU HAN C3020055 (LCSC, 3.0 A only), Same Sky UJ20-…-X7.
- **Deliverable 11 done on list prices:** `hardware/production/cost/canopus-cost-model.xlsx` (formulas, recalc clean, 1,003 formulas), `hardware/bom/production-parts-list.csv` (122 lines), `cost_model.json`; generator `tools/production/cost_model.py` (needs openpyxl; recalc with the xlsx skill's `recalc.py` after regenerating). Landed per head, case 1 component sets: EUR 1,410 / 1,178 / 1,051 at 100 / 500 / 1,000; case 2 housed: 1,703 / 1,429 / 1,260. Case 1 needs sets + bearings ≤ EUR 185 per head (≤ 236 with moulded body/tower) to reach the EUR 800 the working retail figure needs. Market 6 Dec: Polaris Astro USD 999 (EU RRP EUR 1,270 incl. VAT), AM3N USD 1,499 list / 1,349 sale (EU EUR 1,790 incl. VAT), Asterra Z+ USD 699. Recommended price: wait for CAN-RFQ-001; keep EUR 1,700 before VAT as the target.
- **Findings:** TPS25751DREFR 0 at TI, DigiKey, LCSC (DigiKey next 7 Oct 2027); TMC2209-LA-T reel C2150710 11,466 in stock (BOM's C465949: 21) → Q83; MAX-M10S/M10M 0 at DigiKey; Sunwayfoto DDC-60i gone from Sunwayfoto's store.
- **Open questions:** Q82 (sealed USB-C + bezel), Q83 (TMC2209 LCSC number), Q84 (moulded covers at 500). Carried on as "pending approval" in the model.
- **Blocked sites from this container:** NKON, Alibaba (captcha), Mouser, Farnell, RS, DigiKey (curl; WebFetch on digikey.pt/.ie works), Newegg, B&H, Agena, Astroshop.eu. LCSC product API and jlcsearch.tscircuit.com work; LCSC search API does not.
- **Hand-off prompt:** `docs/prompts/phase-8-continue-4-prompt.md`.

## State (6 Dec 2026, first Claude Code session)

- **Still on hold.** Bruno, 6 Dec: nothing ordered, nothing arrived or measured, no supplier reply, no quote. Only the two pre-P0 tasks were done.
- **Repo:** PRs 13, 14, 15 merged into `main` on 6 Dec. Work on branch `claude/laughing-volta-0q7kxh` (from `main`).
- **Environment:** personal cloud environment `start-tracker-project` (created 6 Dec) allows the supplier/datasheet hosts; the default one blocked them. RS (rs-online) answers 403 to scripts.
- **Altitude seal (D95) → D104, approved 6 Dec:** V-65A (Trelleborg/Forsheda table XL: shaft 63–68, d 58, c 5.0, A 5.5, B 9.0, d3 min d1 + 15, B1 7.0 ± 1.0; Simply Bearings VA65 listing the same, FKM £3.11 ex VAT, sold out on 6 Dec) on a Ø65 h11 seat ring of the arm (bore Ø62.4) with a 1.0 mm back-face pocket R32.5–R38.5: fitted width 7.0, WC 6.85–7.15. Same seal as ST-219. ST-312 → rev D (`params.ALT_SEAL*`, `PART_REV`); ST-311 unchanged (pad = labyrinth). CAD rebuilt (`--only parts,assembly,checks`, build123d 0.14): no new interference; seal touches only the reducer face, 4.5 mm to the tower opening, 4.2 mm to the cartridge housing; ST-312 −8.4 g, head alone 6.227 kg (was 6.238). Stack-ups rerun, self-test 13/13. Figure `docs/img/08-alt-seal-d95.png/.html` (`tools/production/alt_seal_figure.py`). ST-312 drawing PDF, drawing set and CNC fab files rebuilt after approval. Drawing title blocks now read "Canopus" on every sheet (footer in `stcad/drawings.py`); the iso pictures of unchanged parts were not recommitted (render noise only).
- **Reducer RFQ CAN-RFQ-001 ready to send:** `hardware/production/rfq/reducers/` — PDF (4 pages), Excel quote form, message, send steps; generator `tools/production/reducer_rfq.py`. Asks for the size-17 housing front-face flatness/Ra (D95) and every drawing/STEP (D85). Reply by 8 Jan 2027.
- **Open questions:** none (Q81 → D104). PR 16 merged into `main`.
- **Hand-off prompt:** `docs/prompts/phase-8-continue-3-prompt.md`.

## State (24 Nov 2026)

- **ON HOLD (24 Nov, Bruno):** no Phase 7 orders yet (still comparing suppliers). Phase 8 resumes when P0 is measured or quotes arrive; only D95 (altitude seal) and sending the reducer RFQs are worth doing before then. Meanwhile Phase 9a (name, user guide operating chapters, website design study) runs from `docs/prompts/phase-9a-prompt.md` (Project `claude/phase-9a-prompt.md`).

- **GitHub:** branch `phase-8-production`, made from `phase-7-prototype` (Phase 7 not finished, so its PR 13 is not merged). Draft PR open. The first attach was refused; Bruno fixed access the same day.
- **Phase 7:** order stage, nothing measured. Every number that waits on P0/P1 is in the "Numbers pending P1" table of `docs/08-production.md` (18 rows).
- **Hand-off prompt:** `docs/prompts/phase-8-continue-prompt.md` (rewritten 24 Nov night, after the stack-ups) (Project `claude/phase-8-continue-prompt.md`) carries Phase 8 on in a new chat.
- **Decisions:** Q67–Q72 approved 24 Nov → D87–D92; Q73–Q76 (stack-ups) approved 24 Nov → D93–D99, in `docs/02-decisions-log.md` and Project `claude/02-decisions-log.md`. Open: the altitude seal itself (D95: smaller seal on a smaller arm seat, e.g. VA-65 size on a 65 seat outside the R31 output flange, lip on the reducer's fixed face inside the tower's Ø84 opening at 6.0 mm; show Bruno before changing ST-311/312).
- **Access:** the second session's push attach was refused first, then worked once Bruno authorised it in chat (24 Nov).

| Deliverable (brief) | State |
|---|---|
| 1 Process per part | done (doc section 3, D88) |
| 2 DFM revisions, STEP, drawings, GD&T | started 8 Dec (D122): GD&T drawings, ST-331 rev D; before that: build123d 0.13 installs here (`pip install --break-system-packages build123d`) and `build_all.py --only parts,assembly,checks` reproduces Phase 3 (6 min); waits on reducer drawings (D87) and the Laifual drawing (D85) |
| 3 Tolerance stack-ups | done: `tools/production/tolerance_stackups.py` (+ test 12/12) → `hardware/production/tolerances/stackups.md/.json`; doc section "Tolerance stack-ups". Led to ST-303 and ST-313 rev D (D94; `params.PART_REV` puts rev D on their drawings), checks clean (no interference) |
| 4 Production board revisions | sourcing plan done (D90); sealed USB-C done (D105); ST-501 rev B fab files 7 Dec; board jigs ST-930–934 (7 Dec, D113) and the station Board test page; ST-934 rev A routed with fab files, firmware and station driver (7 Dec, eighth session) |
| 5 Reducer and bought-part quotes | list prices found; reducer RFQ CAN-RFQ-001 ready to send (6 Dec); no quotes yet |
| 6 RFQ folders | reducers (CAN-RFQ-001), equipment (CAN-RFQ-002), packs (CAN-RFQ-003), foam (CAN-RFQ-004), gaskets (CAN-RFQ-005), moulded parts (CAN-RFQ-006) and drive parts (CAN-RFQ-007) complete (PDF, Excel form, message, steps) |
| 7 Tooling and fixtures ST-9xx | assembly and test fixtures done 7 Dec (`hardware/production/fixtures/`); moulds drawn with deliverable 2 (mould records on sheet 2) and out to quote as CAN-RFQ-006 (8 Dec) |
| 8 Assembly, end-of-line test, factory-test firmware | done in the simulator 7 Dec: line plan rev B, factory test with the PEC run-in, station app, equipment RFQ |
| 9 Pack production | build plan and RFQ CAN-RFQ-003 done 7 Dec |
| 10 Packaging | done 7 Dec; box label in the station app; foam RFQ CAN-RFQ-004 |
| 11 Production parts list (Sheet + CSV), retail price | done on list prices 6 Dec: Excel model + CSV; labour from the line plan (6 Dec night); price recommendation waits for CAN-RFQ-001 |
| 12 P2 pilot plan | draft rev B 7 Dec (D115–D117, test kit priced); order plan and guides wait on P1 and quotes |
| 13 Phase 8 report | the doc is at its fourteenth instalment (8 Dec) |

## Key numbers so far (all estimates or list prices, read 24 Nov)

- Landed cost at 1,000 heads: EUR 1,097 (Phase 4); EUR 1,163 with Laifual's published volume tiers; EUR 782 with component sets (D87, spec 9.3 + EUR 7).
- Covers MJF vs moulding break-even: 610 heads (steel tools), 407 (aluminium tools). Body/tower: 443 heads if two tools cost USD 40,000.
- Market: Benro Polaris Astro USD 999 (Adorama/Newegg), ZWO AM3N USD 1,499 (ZWO US), Asterra Z+ USD 699.
- Working retail figure EUR 1,700 before VAT, only if landed ≤ EUR 800.
- Weight with D87: 5.11 kg head alone, 5.73 kg with wedge (D91 target ≤ 5.1 / ≤ 5.75).

## Stack-up results (24 Nov)

- Phase 3 errors found and fixed for P1: V-ring fitted widths (azimuth 6.7 → 9.0 via ST-303 rev D; roll 6.0 kept, recess blocked by the clamp overhang, R36 support added; altitude 2.5 mm, open as D95), wedge dowels H7/m6 → 4 E7 hole + slot.
- Production (D96–D99): encoder board on 3 pads + 2 pins in the CNC housing, gap 1.5 (WC 1.08–1.92); 60T pulley light press; 3.0 cord in 2.15 groove; bezel window chamfer.
- ST-303 for P0 is ordered as drawn (D93). ST-313 rev D +28 g → head estimate 5.14 kg (D91 5.1).
- The CAD rebuild rewrites every STEP/STL/PDF with new timestamps: commit only the files of parts that changed.
