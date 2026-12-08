# Phase 8 — Design for mass production

8 Dec 2026 · Bruno · Fourteenth instalment (D129–D131; moulding RFQ CAN-RFQ-006 and drive-parts RFQ CAN-RFQ-007 written; line model with the pack RTV bead)

Live copy: [Phase 8 — Design for mass production](https://claude.ai/artifact/SLxdWy4yw5mBx9BivGkV6M)

## Where Phase 8 stands

Phase 8 has started on paper only. Phase 7 is still at the order stage: on 24 Nov nothing had been ordered, built or measured, and Laifual had not replied. Every number that depends on a measurement is marked *pending P1* and collected in one table near the end.

The repo is attached. Phases 1–9a are merged into `main` (6 Dec); Phase 8 work continues on short branches from `main`.

So far this doc holds the work that does not need the measurements:

- six production decisions (Q67–Q72, approved as D87–D92);
- the tolerance stack-ups (deliverable 3) and the fixes they led to (D93–D99), with ST-303 and ST-313 at rev D;
- the production process for every made part at 100 and 1,000 heads, with the break-even working;
- a production fix for each scarce board part;
- this week's prices for reducers, cells and competitors;
- a first check of cost, retail price and production weight against the spec.

The main finding: at the current cost (landed EUR 1,097 per head at 1,000), the spec's 2.0–3.5× markups give EUR 2,194–3,840 before VAT. A Benro Polaris Astro now sells for USD 999 at US dealers and a ZWO AM3N for USD 1,499 at ZWO's US store. Moving to reducer component sets in our own housings (Q67) is the only change large enough to close most of that gap.

No prices have been quoted to us yet. Every price below is either a list price with the date it was read or an estimate.

**6 Dec 2026 (fourth instalment).** Still nothing ordered, measured or quoted. Done since the third instalment: the production parts list and cost model (deliverable 11) and a proposal for the sealed USB-C sockets (D89, Q82). With today's list prices, the landed cost at 1,000 heads is **EUR 1,051** with component sets (case 1) and **EUR 1,260** with housed units (case 2). Case 1 is EUR 251 above the EUR 800 the working retail figure needs; the gap is almost all in the reducer component sets and their bearings, which no maker publishes. New questions Q82–Q84 are at the end of section "Production cost model".

**6 Dec 2026, night (fifth instalment).** Still nothing ordered, measured or quoted. You approved Q82–Q84 (D105–D107). Done: the production mainboard **ST-501 rev B** with the sealed GCT USB4725 sockets (footprint, six parts moved, both sockets re-tracked, routed and checked: ERC clean, DRC 0 errors and 0 unconnected, all 17 power paths wide enough; fab files made on 7 Dec after you approved the routed-board picture: `hardware/electronics/fab/st-501-prod/`), the production bezel **ST-315 rev D** (openings, seal lands, plug recess; drawing), the TMC2209 number C2150710 in the P0 files and order plan (D106), and **deliverable 8, part 1**: the assembly line for you and one helper, the end-of-line test and a factory-test mode in the firmware, tested in the simulator. The timed labour (2.44 h per head at 500) is now in the cost model: landed **EUR 1,066** at 1,000 heads with component sets, **EUR 1,275** with housed units. You approved Q85–Q87 on 7 Dec (D108–D110): equipment list, packs built by us until 500, PEC trained at the factory.

**7 Dec 2026 (sixth instalment).** Still nothing ordered, measured or quoted. You approved Q85–Q87 (D108–D110). Done, all in the simulator or on paper: the **station app** (a Factory test page in the Windows app: serial, prompts with Pass/Fail, live progress, report as JSON and PDF per serial, 62 × 36 mm serial label with a QR code); the **PEC run-in** in the factory test (D110, 30 min, all three axes at once); the **equipment RFQ** CAN-RFQ-002 (D108, one set EUR 3,986 excl. VAT at list prices); the **pack build plan** and the pack RFQ CAN-RFQ-003 to Jauch and AceOn (D109; our own pack EUR 35.68 at 500 heads); and **deliverable 7**, nine fixtures ST-901 to ST-921 cut from the product CAD, with drawings and STEP/STL (EUR 648). The end-of-line test now takes 42.5 min of head time, labour is 3.22 / 2.48 / 2.23 h per head and landed cost **EUR 1,424 / 1,191 / 1,068** at 100 / 500 / 1,000 heads with component sets. Two new questions, Q88 and Q89, are carried on as "pending approval" (section "Station app, equipment, packs and fixtures").

**7 Dec 2026 (seventh instalment).** Still nothing ordered, measured or quoted. You approved Q88–Q89 (D111, D112). Done: the **loaded sample check** in the factory test and the station app; **deliverable 4, the rest**: pogo-pin board test and programming jigs ST-930 to ST-934 for all three boards, generated from the KiCad files (EUR 1,169, replacing the USD 3,000 estimate); **deliverable 10**: box, foam insert, box artwork, quick-start card and box label (EUR 35–59 per head, foam an upper estimate); **deliverable 12, draft**: the P2 pilot plan (six heads, gates G0–G2, about EUR 16,600). Labour 3.27 / 2.52 / 2.27 h per head; landed cost **EUR 1,471 / 1,229 / 1,105** at 100 / 500 / 1,000 heads with component sets. Five questions, Q90–Q94, are carried on as "pending approval" (section "Loaded sample check, board jigs, packaging and the P2 pilot").

**7 Dec 2026 (eighth instalment).** Still nothing ordered, measured or quoted. You approved Q90–Q94 (D113–D117). Done: the station app's **Board test** page (S1), which runs the jig script on a simulated station until ST-934 exists, and its **Box label** page (S6); the foam **RFQ CAN-RFQ-004** to Epoli, Polyformes and GWP Protective; the **P2 test kit** priced (EUR 813 at G0, plus EUR 483 of T10/T11 gear moved to the P1 order); the P2 pilot plan at rev B (about **EUR 17,600** before VAT). Landed cost unchanged: **EUR 1,471 / 1,229 / 1,105**. Two new questions, Q95 and Q96 (section "Board test page, box label, foam RFQ and the P2 test kit").

**7 Dec 2026 (ninth instalment).** Still nothing ordered, measured or quoted. You approved Q95–Q96 and Q98 (D119–D121; D119 adds the TZe-231 board-label tape to the equipment list as line E26). Done: the **ST-934 jig interface board** rev A, designed, routed and checked (four layers, ERC clean, DRC 0 errors / 0 unconnected, power paths ≥ 0.8 mm), with fab files for JLCPCB; its **Pico 2 firmware** (`firmware/jig/`, tested on the host); and the **Windows station driver** behind the Board test page (`jig_station.py`: ST-934, the Korad KA3305P, esptool, OpenOCD and picotool), tested against fake serial ports. ST-934 is priced from its own BOM: EUR 110 for two assembled boards, so the jigs come to **EUR 1,235** and the P2 pilot to about **EUR 17,700**. Landed cost: **EUR 1,472 / 1,229 / 1,105** (EUR 1 more at 100 heads). Nothing has run on real hardware. No new question.

**7 Dec 2026 (tenth instalment, ninth Claude Code session).** Still nothing ordered, measured or quoted; ST-934 rev A approved as drawn. Done: the two firmware gaps of the board-test station closed (bring-up menu item **H** holds the motor rail at 0/10/16 V; the release image prints the line `RP2354A firmware x.y.z (MOTR), link protocol n`), and a third one found and fixed: the ESP32 console was on USB port A only, so the station's adapter on J5 would have seen nothing. The console is now UART0 (J5) with USB as a second output. **Deliverable 12, next part:** the **P2 order plan** (198 lines, 22 supplier orders, EUR 17,745 before VAT, EUR 8,597 of it ◆ P1) and the **order guides** per supplier (PDF, 27 pages). The spare boards of P2 now get their chips (+EUR 49). Landed cost unchanged. Firmware unit tests 43/43. No new question.

**8 Dec 2026 (eleventh instalment, tenth Claude Code session).** Still nothing ordered, measured or quoted; the 0.6.0 builds not installed yet; the P2 order guides and the working book Edition 3 read right. You approved Q99 (D122: deliverable 2 starts on the parts that do not touch the reducers). Done: the **ST-930 press frame** drawn (eight 6061 parts, STEP, A4 drawings, JLCCNC steps; checked closed and open with all three jigs), with a **Destaco 603-M** straight-line clamp in place of the DE201, which cannot drive the platen (Q100, pending approval); the jigs come to **EUR 1,334** and the P2 pilot to **EUR 17,843**. The **ST-934 silkscreen warnings** are cleared (copper unchanged, DRC 0/0). **Deliverable 2 started:** GD&T in the drawing generator, and the first part end to end, **ST-331 wedge top plate rev D**, sent to you for review. Landed cost: EUR 1,473 / 1,229 / 1,105 (EUR 1 more at 100 heads).

**8 Dec 2026 (twelfth instalment, eleventh Claude Code session).** Still nothing ordered, measured or quoted. The 0.6.0 builds are not installed yet. ST-331 rev D reads right, and the working book Edition 4 is fine. You approved:

- **Q100** (D123): the Destaco 603-M clamp.
- **Q101** (D124): no handle.
- **Q102** (D125): top cover with 12 screws and the cord inside them.
- **Q103** (D126): foam seal on the bezel.
- **Q104** (D127): radial seal on the door.

**Deliverable 2 done for every part that does not touch the reducers.** Each part below is drawn in the ST-331 form, and each passes the collision check against P1:

- **Wedge, machined:** ST-302 and ST-305.
- **Moulded:** ST-319 top cover, ST-315 bezel (now rev E), ST-317 tray and ST-318 door.

Three things came up while drawing them:

- **D127 cannot be built.** There is not enough body under the door opening for a sealing collar. The door is drawn with the bezel's foam seal instead: **Q105, pending**.
- **P1's door hook slots let water in.** They sit outside the gasket. Production moves the hooks inside the opening.
- **D98's groove depth of 2.15 mm is wrong.** At worst case it gives 32.8 % squeeze. The stack-up's 2.27 mm is now used.

ST-217 waits for the cartridge parts. Landed cost per head with component sets: **EUR 1,479 / 1,230 / 1,106** at 100 / 500 / 1,000 heads (was EUR 1,473 / 1,229 / 1,105). The rise comes from 4 more screws and 4 more inserts, two foam gaskets, and the drawn masses.

**8 Dec 2026 (thirteenth instalment, twelfth Claude Code session).** Still nothing ordered, measured or quoted; the 0.6.0 builds not installed yet; the six drawings of the twelfth instalment and the working book Edition 5 read right. You approved **Q105** (D128: the door is sealed like the bezel). Done:

- **Deliverable 2 for the rest of the parts that do not touch the reducers:** the battery pack (shells ST-605/612, seal ST-610, cell holder ST-606, light pipe ST-611 and a new window overlay ST-613), the base plate ST-301 (ribbed) and the hinge pin ST-304 (turned), and the bezel and door gaskets ST-327 and ST-325 as drawn parts with DXF files. The pack keeps its outline, connector position and board ribs; its parts fit each other with no overlap.
- **Two pack questions, carried on as recommended:** **Q106** seal the pack with the same die-cut foam instead of D98's cord (the cord's land would overhang the cells); **Q107** seal the light-pipe window with a printed overlay instead of a TPU lip. And **Q108**: write the moulding RFQ and the motors/pulleys/belts/clamp RFQ next.
- **Gasket RFQ CAN-RFQ-005** (`hardware/production/rfq/gaskets/`), ready to send to three Rogers BISCO converters.
- **Cost:** gaskets from a sheet price (about a third of the old retail estimate), overlay and RTV added: landed **EUR 1,482 / 1,231 / 1,106** at 100 / 500 / 1,000 heads. The P2 order plan buys the gaskets in a new order W: pilot **EUR 17,900**. The pack build plan and the pack RFQ CAN-RFQ-003 now carry the rev D pack (foam seal, RTV, overlay; its drawing zip holds the rev D files): own pack EUR 53.48 / 36.37 / 32.62.
- The P1 door's hook slots need no tape: T12 is a P2-only test.

**8 Dec 2026 (fourteenth instalment, thirteenth Claude Code session).** Still nothing ordered, measured or quoted; the 0.6.0 builds not installed yet; the ten drawings of the thirteenth instalment and the working book Edition 6 read right. You approved **Q106–Q108** (D129 pack foam seal, D130 light-pipe overlay, D131 the next two RFQs). Done:

- **Moulding RFQ CAN-RFQ-006** (`hardware/production/rfq/moulded-parts/`): six tools, eight parts, from the drawings' mould records; to Socem, MBB Mold and Ineo. The light pipe needs its own tool, and the glass-filled PA66 tools ask for steel: moulds now USD 30,000 for seven tools (was 24,000).
- **Drive-parts RFQ CAN-RFQ-007** (`hardware/production/rfq/motors-pulleys-belts-clamp/`): motors with an OEM lead option, the 20T pulley, the 60T pulley as "drawing to follow", Gates belts, the 60 mm Arca clamp.
- **Line model:** the pack RTV bead and overlay, and the door gasket, are in; labour 3.31 / 2.54 / 2.29 h.
- **Cost:** landed **EUR 1,483 / 1,242 / 1,112** at 100 / 500 / 1,000 heads (component sets).

**8 Dec 2026 (fifteenth instalment, fourteenth Claude Code session).** Still nothing ordered, measured or quoted; no supplier reply; the 0.6.0 builds not installed yet; CAN-RFQ-006, -007 and the working book Edition 7 read right. You approved **Q109–Q110** (D132 belt 200 or 202 mm, D133 the next two RFQs). Done:

- **CNC-parts RFQ CAN-RFQ-008** (`hardware/production/rfq/cnc-parts/`): the five drawn metal parts with their set-ups, tolerance frames, finishes and a first-article report. To JLCCNC, Xometry Europe, Techmatic and Tecnisata. To beat: EUR 66.43 / 46.78 / 40.22 per head.
- **Boards RFQ CAN-RFQ-009** (`hardware/production/rfq/boards/`): the three boards turnkey, with a buffer of the scarce chips. To JLCPCB and Exatronic. To beat: EUR 72.08 / 63.12 / 60.23 per head.
- **Finding:** TPS25751DREFR, MT6835GT-STD-R and RV-3028-C7 are out of stock at LCSC and DigiKey. This touches the P1 order first (**Q111**).
- **Cost:** unchanged, landed **EUR 1,483 / 1,242 / 1,112**.

## Decisions Q67–Q72 → D87–D92 (approved 24 Nov)

Bruno approved all six recommendations on 24 Nov ("Q67-Q72 - Approved recommendations"). They are D87–D92 in `docs/02-decisions-log.md` and the Project's `claude/02-decisions-log.md`.

| # | Question | Decision | Why | Customer-handled parts (D13) |
| --- | --- | --- | --- | --- |
| Q67 → D87 | Reducers in production: keep the housed Laifual LHT units (D18), or use hollow component sets (circular spline, flexspline, wave generator) in our own housings with a crossed-roller bearing? | Design the production cartridges for hollow component sets. Ask for quotes on both. Decide at the P2 gate from the measured periodic error | The spec's mass budget saves 1.10 kg (2.70 kg to 1.60 kg, spec 3.10). The spec's landed cost falls from about EUR 1,090 to about EUR 775 at 1,000 heads (spec 9.3). It is the only change big enough for the price gap (section 6). Risk: we have to hold the bearing and the concentricity ourselves | The cartridge keeps its interface: 4 + 4 screws and one plug, the same hex keys |
| Q68 → D88 | Process for housings and covers at 100 and 1,000 heads | Cartridge housings ST-210/211 in CNC 6061 from P2 on, at every volume. Body and tower ST-310/311 in MJF PA12 at 100; re-quote MJF, CNC and moulding with the 1,000 order. Covers, bezel, tray, door, pack shells and carriers in MJF PA12 at 100 and injection-moulded in aluminium tools at 1,000. Gaskets as die-cut flat seals or O-ring cord | Printed nylon cannot hold an H7 reducer register and creeps under belt tension (risk R6). For the covers, moulding pays above about 410–610 heads (section 3) | Door, tray, covers and pack shell keep their snap latch and screws. No new tool for the customer |
| Q69 → D89 | Sealing class in production: IPX6 (D9) or IPX4 (as your Phase 8 brief says) | Keep D9: design for IPX6, sign off IPX4 on P2, then test IPX6 on the first production sample. That means sealed USB-C sockets on ST-501 in production, which changes D49 and the board footprints | The Polaris is rated IPX6. The open sockets of D49 would fail either test | The sockets look the same; cables plug in the same way |
| Q70 → D90 | Second sources for the scarce chips | No board change. Buy buffer stock of TPS25751DREFR. Add MAX-M10M-00B as the GNSS alternate and the RV-3028-C7 QA grade as the clock alternate | Details and stock in section 4 | None |
| Q71 → D91 | Production weight target (D28 says ≤ 5.1 kg with wedge and battery) | Restate it as ≤ 5.1 kg for the head alone, with the 0.62 kg wedge extra (≤ 5.75 kg together) | With Q67 the estimate is 5.11 kg for the head alone; 5.1 kg with the wedge would need another 0.6 kg cut (section 7) | None |
| Q72 → D92 | Where the heads are assembled and tested | In Portugal, by you and one helper, from kits of finished parts | This sets freight, import and labour in the cost model. The spec assumed 12 % freight and import and 1.5–3 h of labour | None |

## Production process per part (D88)

The metal parts stay CNC at every volume up to 1,000 heads. The plastic covers switch from MJF to moulding somewhere between about 410 and 610 heads. Part names and P1 processes are from Phase 3 rev C and D80. Anodise colour is left to Phase 9 (branding); clear in the meantime.

| Part | P1 (now) | 100 heads | 1,000 heads | Material and finish | Why |
| --- | --- | --- | --- | --- | --- |
| ST-312 altitude arm, ST-313 roll shelf | CNC | CNC | CNC | 6061-T6, bead-blast, hard anodise | Stiffness (spec 3.7). Too few parts for die casting, which pays above about 2,000 heads (spec 9.2) |
| ST-301, 302, 303, 331 plates, ST-305 arcs | CNC | CNC | CNC | 6061-T6, bead-blast, hard anodise | As above. Fixturing faces and set-ups are added in the CAD revision |
| ST-207 motor plate (×3) | CNC | CNC | CNC | 6061-T6, anodise | Small and simple; a batch run is cheap |
| ST-208, ST-215 encoder tubes | Turned | Turned | Turned (bar-fed lathe) | 6061 (D35), clear anodise | Concentricity sets the encoder run-out |
| ST-210, ST-211 cartridge housings | FDM PA12-CF (D80) | **CNC** | **CNC** | 6061-T6, anodise | H7 reducer register; no creep under belt tension (R6). With Q67 they also carry the crossed-roller bearing |
| ST-310 body, ST-311 tower | MJF PA12 | MJF PA12, dyed black | MJF, or moulded PA66-GF30 if the quote is right | PA12 / PA66-GF30 | EUR 92 per head in MJF; moulding pays above about 440 heads if two tools cost USD 40,000 (estimate) |
| ST-315 bezel, ST-317 tray, ST-318 door, ST-319 top cover, ST-605/612 pack shells, ST-217 roll enclosure | Printed | MJF PA12 | **Moulded**, aluminium tools | PC/ABS or ASA (UV), chosen at the RFQ | Break-even below |
| ST-212, ST-216 carriers, ST-606 cell holders | Printed | MJF PA12 | Moulded (family tool) | PA66-GF30 | Each encoder board must stay within 0.1 mm of its magnet (D48) |
| ST-611 light pipe | PETG | Clear resin print | Moulded | Clear PC | Must be clear |
| ST-316 button caps, ST-320 cable guides, ST-322 bumpers | TPU | Printed TPU | Printed TPU | TPU 95A | Too small to pay for tools; re-check at 2,000 |
| ST-323–325, 327, 328, 610 gaskets | TPU | Die-cut or O-ring cord | Same | Silicone or EPDM | Printed TPU is not a reliable IPX6 seal; needs groove changes (Q68) |
| ST-205 60T pulley | Waits for Laifual drawing (D85) | CNC | CNC or configured bought pulley | 6061 or 7075, anodise | Run-out ≤ 0.03 mm (spec 3.5) |
| ST-501, 520, 602 boards | JLCPCB | JLCPCB, panelised | JLCPCB and one EU assembler quoted | As Phase 4 | Same files; jig programming added |
| ST-050 pack | Battery shop | Pack assembler | Pack assembler | 4 × P50B + ST-602 | Spot welding and pack test at the assembler |

**Covers: MJF against moulding (estimate).** The moulded set is the bezel, tray, door, top cover, two pack shells, roll enclosure, carriers and cell holders. That is 9 pieces from 6 tools, with family tools for tray + door, pack halves and carriers + cell holders (the spec's 6 tools, 9.2).

1. Mass as printed (Phase 3 table): 24 + 17 + 15 + 26 + 30 + 32 + 111 + 3 × 7 + 2 × 2 = 280 g. MJF parts are solid, so this is a lower bound.
2. MJF: 280 g × USD 0.275/g = USD 77.00 = EUR 70.07 per head (JLC3DP list price used in the spec, read 20 Nov).
3. Moulded: 9 pieces × USD 2.00 = USD 18.00 = EUR 16.38 per head (estimate, inside a published band of USD 0.60–4.00 per part).
4. Saving per head: 70.07 − 16.38 = EUR 53.69.
5. Steel tools, 6 × USD 6,000 = USD 36,000 = EUR 32,760: break-even 32,760 ÷ 53.69 = **610 heads**.
6. Aluminium tools, 6 × USD 4,000 = USD 24,000 = EUR 21,840: break-even 21,840 ÷ 53.69 = **407 heads**.
7. Over 1,000 heads with aluminium tools: 1,000 × 53.69 − 21,840 = EUR 31,850 saved.

Aluminium tools usually last several thousand shots, well beyond the first 1,000 heads, so they are the recommendation. The exchange rate is the spec's USD 1 = EUR 0.91.

**Body and tower (estimate).** MJF: 368 g × USD 0.275 = USD 101.20 = EUR 92.09 per head. If the two moulds cost USD 40,000 (EUR 36,400) and the moulded pair costs EUR 10, break-even is 36,400 ÷ (92.09 − 10) = **443 heads**. The real mould price decides this, so it goes in the 1,000-head RFQ.

## Scarce board parts in production (D90)

None of the three needs a board change: one needs buffer stock, one gets a same-footprint alternate, and the third is in stock at JLCPCB. Stock was read on 24 Nov 2026 and moves daily.

**Update, 8 Dec 2026:** TPS25751DREFR, MT6835GT-STD-R and RV-3028-C7 (C3019759) all showed **0 at LCSC and DigiKey**. The buffer is asked of the assemblers in CAN-RFQ-009. For P1's few pieces, see Q111 (fifteenth instalment).

| Part | What was found | Production fix | Check before adopting |
| --- | --- | --- | --- |
| TPS25751DREFR, port A (U3) | LCSC [C30169739](https://www.lcsc.com/product-detail/C30169739.html) pages show anything from out of stock to 5,039 depending on the day. TI's [own page](https://www.ti.com/product/TPS25751/part-details/TPS25751DREFR) limits orders to protect samples until more stock comes. DigiKey gives a 12-week standard lead time at GBP 2.17. One broker lists 14,860 at USD 9.92, about 4× the distributor price | Buy 110 pieces (100 heads + 10 %) as soon as a franchised distributor shows stock. For 1,000 heads, place a scheduled order at least 12 weeks ahead. No brokers. The TPS25750 is pin-for-pin compatible ([TI FAQ](https://e2e.ti.com/f/1/t/1346998)) and stays an emergency fallback only | TI fixed charger-pairing problems in the TPS25751, so the TPS25750's supported-charger list must include the BQ25792 before it could be used |
| MAX-M10S-00B, GNSS (U24) | DigiKey: out of stock, backorder, 16-week lead time. Future Electronics lists 774 at USD 12.97 for 250+ | Add **MAX-M10M-00B** as the alternate. It is the same MAX-M10 family; u-blox describes both as pin-compatible with earlier MAX modules. It lacks the S version's LNA and SAW filter, which D54's active antenna already provides | Compare the two pin tables and the antenna-bias pin before adding it to the BOM. The firmware's UBX set-up should carry over (same M10 platform) |
| RV-3028-C7, clock (U23) | Out of stock only at Mouser. JLCPCB lists [C3019759](https://jlcpcb.com/partdetail/C3019759) (RV-3028-C7-32.768kHz-1ppm-TA-QC): 19,386 in stock, USD 1.55 at 100+. DigiKey: 1,265 of the same part, and 75,731 of the automotive QA grade | Buy from JLCPCB's own stock, so it is placed like any library part. QA grade as the alternate | None: same part number family and package |

Two more parts need volume checks before the 100-head board order. The TMC2209-LA (LCSC C465949) had only 21 in stock on 24 Nov, and a batch of 100 heads needs 300. The MT6835GT-STD-R (C2932578) had 850, and 100 heads need 300. Both get a stock check and a buffer buy with the board RFQ.

## Reducers and key bought parts

No reducer maker has quoted yet. Published volume tiers suggest the spec's 1,000-head reducer price is about 12 % too optimistic.

**Prices found this week** (list prices, read 24 Nov 2026; USD 1 = EUR 0.91):

| Source | Item | Price | Use here |
| --- | --- | --- | --- |
| [Laifual, Alibaba](https://www.alibaba.com/product-detail/High-precision-Laifual-Harmonic-reducer-for_62499927002.html) | LSS series unit | USD 220 (1–499), 198 (500–999), 176 (≥ 1,000); sample 242 | The only published volume tiers: −10 % at 500, −20 % at 1,000 |
| [Laifual store](https://zjlaifual.en.alibaba.com/) | LHT series, size not stated | FOB USD 490–530 per set | Upper bound for a housed hollow unit |
| [Laifual, Alibaba](https://www.alibaba.com/product-detail/Laifual-high-torque-LSG-series-harmonic_62022131184.html) | LSG series | USD 180, MOQ 2 | Lower bound for a Laifual set |
| [Goldgun, Alibaba](https://www.alibaba.com/product-detail/LFS-Harmonic-Motor-Drive-Gearbox-High_1600968013163.html?s=p) | Harmonic gearbox, sizes 11–32, ratio 50–160 | Sample USD 145.70 | Second maker for the RFQ |
| [eBay (surplus)](https://www.ebay.com/itm/204610445897) | Leaderdrive LHS-17-80 | USD 199.90 | Not a quote; shows the size-17 price level |
| [NKON](https://www.nkon.nl/novat/rechargeable/molicel-inr21700-p50b-5000mah-50a.html) | Molicel P50B cell | EUR 4.95; EUR 4.45 for 11+ | EUR 17.80 for a pack's 4 cells |
| [18650 Battery Store](https://www.18650batterystore.com/products/molicel-21700-p50b-5000mah-50a-battery?qv=B71cH3x1S) | Molicel P50B cell | USD 11.99; USD 7.50 for 1,000+ | US price, above NKON |

**What the tiers do to the reducer cost (estimate).** The spec puts an LHT-17 at EUR 273 for one, EUR 241 at 100 and EUR 196 at 1,000: that is 88 % and 72 % of the single price. Laifual's published LSS tiers fall only to 80 % at 1,000. Applied to the spec's single prices (2 × EUR 273 + EUR 237 = EUR 783), the three reducers cost 783 × 0.80 = **EUR 626** at 1,000 heads against the spec's EUR 560: EUR 66 more per head. That is why Q67 matters.

**RFQs to send** (folders in `hardware/production/rfq/`; reducers, equipment and battery pack written and ready):

| RFQ | Suppliers | Quantities | Acceptance |
| --- | --- | --- | --- |
| Hollow reducers, size 17 and 14, ratio 100: housed units and component sets | Laifual, Leaderdrive, [Honpine](https://www.directindustry.com/prod/suzhou-honpine-precision-industry-co-ltd/product-4614476-2802388.html), [KOFON](https://www.directindustry.com/prod/kofon-motion-group/product-181579-2483233.html), [Hansheng](https://www.directindustry.com/prod/hansheng-automation-dongguan-co-ltd/product-4605437-2740892.html), Goldgun | 100, 500, 1,000 sets | Periodic error ≤ ±20″ raw, repeatable within 3″; backlash ≤ 20″ (spec 4, T1, T2). Tightened to the P0 values when measured. One PE curve per unit |
| Battery pack ST-050, CAN-RFQ-003 (7 Dec, D109: cells, spot welding, ST-602 fitted, gauge image, pack test; options A their cells / B our cells) | [Jauch Quartz](https://www.jauch.com/en-INT/consulting/battery_development) (Germany), [AceOn](https://www.aceongroup.com/custom-battery-packs/battery-pack-manufacturing/battery-pack-assembly/) (UK); reserves EDM Tech (Aveiro), Cell Pack Solutions (UK) | 500, 1,000 a year | Capacity ≥ 4,850 mAh per cell pair, cell match, gauge learned, pack test log per serial |
| Line and test-station equipment, CAN-RFQ-002 (7 Dec, D108): 23 lines + 2 for 1,000 heads | Bechtle Portugal, Bürklin, RS Components, keenlab (welder) | one set | List prices with sources in `equipment-list.csv` |
| Motors, pulleys, belts, clamp | StepperOnline, a pulley maker, Sunwayfoto (OEM DDC-60i) | 100, 500, 1,000 | Motor winding data within 10 % of datasheet; pulley run-out ≤ 0.03 mm |

**How to send the reducer RFQ (point and click).** On Alibaba, open each supplier's store, click **Contact supplier**, and paste: *"Please quote hollow-shaft strain-wave gears, ratio 100, size 17 (2 per set) and size 14 (1 per set), both as housed units with crossed-roller bearing and as component sets (circular spline, flexspline, wave generator) for our own housing. Quantities 100, 500 and 1,000 sets. Please give unit price, MOQ, lead time, shipping to Portugal (DAP), the drawings and STEP models, and whether you can supply a measured transmission-error curve per unit."* Forward each reply to me here; do not pay anything.

## Production cost model (deliverable 11, 6 Dec 2026)

**Files.** Live model with formulas: `hardware/production/cost/canopus-cost-model.xlsx` (sheets Summary, Inputs, Parts, Tooling, Market, Notes; blue cells are inputs). Parts list: `hardware/bom/production-parts-list.csv` (122 lines, unit and line prices at 100 / 500 / 1,000 heads). Generator: `tools/production/cost_model.py`; totals also in `hardware/production/cost/cost_model.json`. The workbook recalculates with no errors (1,003 formulas) and agrees with the generator to the cent.

**What it is built from.**

1. The master parts list (Phase 2–4) is the starting point. Every line that has a fresh price is replaced: 15 chips from the LCSC price ladders, the two motors (StepperOnline), the cells, reducers, bearings, V-rings, clamp, belts, pulleys, OLED, fuse, GNSS and both PD controllers, all read on 6 Dec. Lines without a fresh price keep the master value, and their 500-head price is interpolated on a log-log line between 100 and 1,000.
2. The production design is applied: D87 component sets with crossed-roller bearings (case 1) or housed units (case 2); D88 CNC cartridge housings, MJF body and tower, covers MJF at 100 and moulded at 1,000; D89 sealed USB-C (priced as the Q82 recommendation); D98 O-ring cord gaskets; heat-set inserts kept, because the body and tower stay MJF.
3. Prices step with the quantity actually bought: quantity per head × heads (300 TMC2209 drivers at 100 heads, 3,000 at 1,000).
4. Exchange rates are the ECB's of 4 Dec 2026: EUR 1 = USD 1.0801 = GBP 0.83413, so USD 1 = EUR 0.926 (the spec used 0.91).
5. Landed cost = materials × (1 + 5 % scrap + 4 % freight + 2 % duty) + labour + tooling ÷ heads. Labour since 6 Dec (night) comes from the deliverable 8 line model: 3.27 h at EUR 25 (100), 2.52 h at EUR 24 (500) and 2.27 h at EUR 22 (1,000) (7 Dec: pack gauge programming and the board tests at S1 added) (it was the spec's 3 / 2 / 1.5 h). Each column is a separate run of that size, so its tooling is paid in full.

**Landed cost per head (EUR, before VAT; list prices and estimates, nothing quoted):**

| | 100 heads | 500 heads | 1,000 heads |
| --- | --- | --- | --- |
| Case 1 materials (component sets) | 1,199 | 998 | 923 |
| of which the three sets + three bearings | 486 | 449 | 411 |
| + scrap, freight, duty (11 %) and labour | 214 | 170 | 151 |
| + tooling per head | 59 | 60 | 31 |
| **Case 1 landed** | **1,471** | **1,229** | **1,105** |
| **Case 2 landed (housed units)** | **1,764** | **1,480** | **1,314** |

Tooling (7 Dec, ninth instalment): the line equipment at list prices (EUR 4,010, CAN-RFQ-002 with the E26 label tape), the fixtures ST-9xx (EUR 648, deliverable 7), the board jigs ST-930–934 (EUR 1,235, deliverable 4, ST-934 priced from its BOM; was a USD 3,000 estimate) and the box label printer (EUR 70) at every volume: **EUR 5,963**, where the spec guessed USD 7,000 (EUR 6,481). From 500 heads add six aluminium moulds (USD 24,000), six steel-rule foam dies (USD 1,800, est) and a flexo print plate (EUR 300, est); at 1,000 the electric torque driver (EUR 661).

Packaging (7 Dec, deliverable 10): box, foam insert and two labels are now EUR 58.53 / 36.30 / 35.32 per head (the master list had EUR 3.64 / 2.98 / 2.73). The foam is priced at the only EU instant rate (Scatole) and is an **upper estimate** until a foam RFQ; it is most of the EUR 37 rise in landed cost at 1,000.

Case 1 materials by group at 100 heads: axis cartridges EUR 705, structure and covers EUR 280, electronics EUR 80, battery pack EUR 45, fasteners and seals EUR 26, accessories and packaging EUR 62 (box and foam).

**Why case 1 was EUR 1,066 on 6 Dec and not the EUR 782 of the third instalment** (it is EUR 1,105 since 7 Dec: the box and foam add about EUR 33 and the board tests EUR 1 per head at 1,000).

1. The EUR 782 rested on the spec's assumption of USD 95 per component set (9.3), with no bearing. On 6 Dec no maker published a price for a hollow component set. The nearest listing is Homwing's non-hollow size-17 set at USD 111.11 (MOQ 1), so the model uses USD 140 for a hollow size 17 and USD 125 for a size 14, less 10 % at 500 and 20 % at 1,000 (Laifual's published LSS tiers). A Chinese P5 crossed-roller bearing of the right size lists at USD 38–43, without tiers. Three sets + three bearings: EUR 411 per head at 1,000.
2. Smaller bought parts came in above the old estimates at 1,000 heads: Gates belts +EUR 19, the clamp +EUR 17, body and tower +EUR 16 (MJF at JLC3DP's unchanged USD 0.275/g, at every volume), V-rings +EUR 8 (FKM prices: NBR is cheaper but could not be read live).
3. Freight and duty are now counted separately (6 %) on top of the 5 % scrap.
4. Labour is the timed figure from deliverable 8: 2.19 h at 1,000 instead of 1.5 h (+EUR 15).

**What it would take to reach the EUR 800 the working figure needs.** At 1,000 heads, landed must fall EUR 305 (from EUR 1,105), so materials must fall 305 ÷ 1.11 = EUR 275. From the reducer line alone that means three sets + three bearings for **EUR 136** per head or less (today EUR 411). If the body and tower are moulded as well (D88 re-quote: MJF EUR 94 → about EUR 10 moulded, plus two moulds of USD 40,000 = EUR 37 per head over 1,000), the saving is (94 − 10) × 1.11 − 37 = EUR 56, and the reducer line may be up to **EUR 186**. A foam insert from a converter instead of the Scatole upper estimate could give back up to about EUR 30 more (packaging README). CAN-RFQ-001 decides it.

**Retail before VAT, landed × markup (spec 9.3):**

| Case, 1,000 heads | Landed | 2.0× | 2.5× | 3.5× |
| --- | --- | --- | --- | --- |
| Case 1, component sets | 1,105 | 2,210 | 2,762 | 3,867 |
| Case 2, housed units | 1,314 | 2,629 | 3,286 | 4,601 |
| Working figure (needs landed ≤ 800) | 800 | 1,600 | 2,000 | 2,800 |

With Portugal's 23 % VAT, case 1 at 2.0× is EUR 2,718 and at 2.5× EUR 3,397. At 100 heads case 1 is EUR 2,943 at 2.0× (7 Dec, with packaging and board jigs).

**The market this week (read 6 Dec 2026; Market sheet):**

| Product | US price | EU price | What it is |
| --- | --- | --- | --- |
| [Benro Polaris Astro](https://benrousa.com/polaris-astro-edition-3-axis/) | USD 999 before tax (Benro USA, Adorama; unchanged). Out of stock at Benro USA until about 5 Feb 2027 | EUR 1,270 RRP incl. 19 % VAT = EUR 1,067 ex VAT; [Calumet DE](https://www.calumet.de/product/benro-polaris-astro-3-achsen-kopf) EUR 1,080 incl. VAT (EUR 908 ex VAT) | 3-axis head, 7 kg, IPX6 |
| [ZWO AM3N](https://www.zwoastro.com/product/am3n/) | USD 1,499 list; year-end sale USD 1,349 with a free TC40 tripod to about 3 Jan 2027 ([High Point Scientific](https://www.highpointscientific.com/zwo-am3-harmonic-drive-equatorial-mount-am3n-2025)) | [Teleskop-Express](https://www.teleskop-express.de/en/asi-zwo-129/mounts-equatorial-with-goto-20/zwo-am3-harmonic-equatorial-mount-travelmount-head-19005) EUR 1,790 incl. 19 % VAT (EUR 1,504 ex VAT); RRP EUR 1,990 | Harmonic EQ mount, about 4.1 kg |
| [Asterra Z+](https://www.theasterra.com/products/asterra-z-plus) | USD 699 (unchanged) | No EU seller found | Single-axis camera tracker, 850 g, 5 kg: a lighter class |

**Recommended retail price: still not set — wait for CAN-RFQ-001.** My recommendation, for you to decide:

1. Keep **EUR 1,700 before VAT** (EUR 2,091 with VAT) as the target. It sits just above an AM3N in the EU (EUR 1,504 ex VAT) and at 1.6× a Polaris in the EU, for a head that carries 7 kg on three harmonic axes with output encoders.
2. It is only sound at 2.0× or more, so it needs landed ≤ EUR 850, ideally ≤ EUR 800: reducer sets + bearings ≤ EUR 136–186 per head, as worked out above (7 Dec; was EUR 172–222 before packaging was priced).
3. If the reducer replies come back near today's estimate (EUR 411), the honest direct price is about EUR 2,210 before VAT (2.0×), EUR 2,718 with VAT: above the AM3N and twice the Polaris. In that case I would look again at the volume (moulded body and tower), generic belts and an own-design clamp before launch rather than sell below 2.0×.
4. Housed units (case 2) cannot reach the target at any volume: EUR 2,629 at 2.0×. They stay for P0 and P1, and as the fall-back for P2 (D87; P2 pilot plan).

**Findings from the price research (6 Dec).**

- **TPS25751DREFR (ST-501 U3): 0 in stock at TI, DigiKey and LCSC; DigiKey's next 3,000 arrive on 7 Oct 2027.** That is worse than on 24 Nov. D90 stands (buffer buy when a franchised distributor has stock; TPS25750 only after checking its charger list). I recommend starting that TPS25750 check now, and buying the P0/P1 pieces the day any stock appears.
- **TMC2209 (U14, U17, U19):** LCSC C465949 (the BOM's number) had 21 in stock; the same part in reel packaging, TMC2209-LA-T, LCSC **C2150710**, has 11,466 (Q83).
- **MAX-M10S-00B:** 0 at DigiKey (500 due 8 Dec), 213 at LCSC (C4153167). The D90 alternate MAX-M10M-00B is 0 at DigiKey too (500 due 8 Dec).
- **Sunwayfoto DDC-60i (ST-314, D35):** no longer in Sunwayfoto's own store; dealers still sell it. It goes into the clamp RFQ with the SSC-60 as a question, not a change.
- **Sites that block scripted reading:** NKON, Alibaba, Mouser, Farnell, RS, Newegg, B&H, Agena, Astroshop.eu. Their prices are from the last successful read where used.

**Questions (batched; recommended answer first).** All three approved on 6 Dec 2026 ("Approve"): Q82 → D105, Q83 → D106, Q84 → D107.

| # | Question | Recommendation | Why | Customer-handled parts (D13) |
| --- | --- | --- | --- | --- |
| Q82 | Which sealed USB-C socket for the production ST-501 (D89), and the bezel change that goes with it | GCT USB4725-03-C + gasket USBTJ-04 (IP67), with Amphenol LTW UC-00PFFT-QF7001, Stewart SS-52400-012 and Kycon KUSBV67X as same-footprint second sources. Board and bezel changes as in section "Sealed USB-C sockets" | Same shell holes and pegs as today's socket; fits the 6.0 mm board-to-bezel gap without moving the board; 5 A, 48 V, 20,000 cycles; 3,347 in stock at DigiKey; four makers for one footprint | Cables plug in the same way; the port sits 2.45 mm inside the bezel in a shallow recess |
| Q83 | Change the TMC2209 LCSC number in the BOMs from C465949 to C2150710 (same chip, TMC2209-LA-T on reel) for the P0 order and production | Yes, in both BOM copies and `catalog.py`; no layout change | 11,466 in stock against 21; USD 1.73 at 100 | None |
| Q84 | At 500 heads, mould the covers (aluminium tools) as at 1,000 (D88 only says 100 and 1,000) | Yes: the model's 500 column assumes it | Break-even with aluminium tools is 407 heads | None |

## Sealed USB-C sockets (D89, D105): done on the production board and bezel

D89 calls for sealed USB-C sockets on the production ST-501; P0 and P1 keep the open GT-USB-7051A (D49). You approved the proposal below on 6 Dec (D105); section "As built (6 Dec, night)" at the end of this section says what was done and where it differs from the proposal.

![ST-501 front face around J3/J4 with today's socket, the recommended GCT USB4725 and the SHOU HAN alternative, and a section through the bezel](img/08-usbc-fit.png)

*Figure: courtyards from `st-501.kicad_pcb` (blue: front face, grey dashed: inner face), sockets drawn from the makers' drawings, bezel opening dotted. Made by `tools/production/usbc_fit.py`.*

**Where the socket must fit.** Today's socket is vertical SMT, 10.5 mm tall (G-Switch drawing). The board's front face is 9.0 mm behind the bezel's outer face: 5 mm to the gasket, 1 mm gasket, 3 mm bezel. So the inner face of the bezel is 6.0 mm above the board. The two sockets are 13 mm apart, 14.65 mm above the board's lower edge; around them are D3, D4, D6, U5, R21, C20 and C47 on the front face.

**Candidates in stock (read 6 Dec 2026):**

| Part | Stock and price | Rating and seal | Height, footprint | Rating |
| --- | --- | --- | --- | --- |
| **GCT USB4725-03-C + gasket USBTJ-04** (recommended) | [DigiKey](https://www.digikey.ie/en/products/detail/gct/USB4725-03-C/25576397) 3,347; EUR 2.05 / 1.4834 (100) / 1.3072 (600) / 1.2448 (1,200). Gasket [6,888, EUR 0.0856](https://www.digikey.ie/en/products/detail/gct/USBTJ-04/16669071) | IP67, 100 % tested; sealed inside; 1.50 mm silicone gasket on a shoulder 5.05 mm up, pressed by the panel (≥ 0.45 mm, 30–40 % suggested) | 6.55 ± 0.15 mm. 24 pads 0.30 × 0.90 at 0.50 pitch, rows 1.70 apart centre to centre (2.60 over the pad ends); 4 plated shell slots at ±2.40 × ±2.15 and 2 NPTH pegs Ø0.55 at ±3.75 — **the same slot and peg positions as the GT-USB-7051A** | 5 A, 48 V, 20,000 cycles ([GCT drawing](https://www1.futureelectronics.com/doc/GCT/USB4725-03-C.pdf), sheets 1–2, checked) |
| Amphenol LTW UC-00PFFT-QF7001 | [DigiKey](https://www.digikey.ie/en/products/detail/amphenol-ltw/UC-00PFFT-QF7001/24391277) 5,633; EUR 1.7178 (100) | IP67, ring included | 6.50 mm, same footprint | 5 A, 20 V, only 1,000 cycles |
| Stewart SS-52400-012 | [DigiKey](https://www.digikey.ie/en/products/detail/stewart-connector/SS-52400-012/27511516) 379; EUR 1.46 (100) | IP67 | 6.55 mm, same footprint | 5 A, 20 V, 10,000 cycles |
| Kycon KUSBV67X-SMT-CS-24-BTR | DigiKey 1,200, reel of 600, EUR 2.56 | IP67, gasket included | 6.55 mm, same footprint | Drawing "preliminary" |
| SHOU HAN TYPE-C 16PFS LTH7.45 IPX8 | [LCSC C3020055](https://www.lcsc.com/product-detail/C3020055.html) 1,546; USD 0.5917 (100) | IPX8; radial silicone ring 10.04 × 4.26 in a bezel bore (bore size not given) | 7.45 mm; 16 pads at 0.80 pitch, 2 slots | **3.0 A**: no margin for port A's 3 A |
| Same Sky UJ20-C-V-G-SMT-18B-P16-TR-X7 | DigiKey 1,500; EUR 1.95 (100) | IPX7, O-ring on a housing step | 7.85 mm; single row of 12 pads | 5 A, 20 V; new part (rev 1.0, Aug 2026) |

Mouser could not be read from here (it blocks scripts); its stock is not confirmed.

**Why the GCT part.** It keeps today's shell slots and pegs, so the board's inner face and the holes do not change; only the pad rows change. Its gasket shoulder lands right under the bezel: shoulder 5.05 + gasket 1.50 = 6.55, against the inner face at 6.0, so the gasket is pressed 0.55 mm (37 %) with no change to the board's standoffs. It has the highest rating (5 A, 48 V, 20,000 cycles) and three makers build the same footprint. Against it: it is not stocked by LCSC, so JLCPCB places it from global sourcing or consigned parts; and its shell tails (0.85 mm) are drawn for a 1.0 mm board, so on our 1.6 mm board they end inside the plated slots — JLCPCB confirms the paste-in-slot joint at the order.

**Changes proposed with Q82 (production revision only; as built below):**

1. **ST-501 (board):** J3 and J4 get the GCT footprint (24 pads; the eight SuperSpeed pins A2, A3, A10, A11, B2, B3, B10, B11 are left open). Two front-face parts move out of the 11.4 × 5.6 body: D4 (PESD24VS1UB on A_CC1) about 0.6 mm east, R21 (3k3 on PDA_SCLC) about 0.2 mm north. The VBUS, D+/D−, CC and SBU hand-laid tracks at both sockets (`HAND_TRACKS` in `mainboard/design.py`) are redrawn for the 0.50 mm pitch and the 2.60 mm row spacing, then the board is re-routed and checked to the Phase 4 standard (ERC, DRC, power-path widths). KiCad is not installed in this container: I will install it here or use the "Phase 4 electronics build" workflow.
2. **ST-315 (bezel):** the two 10.0 × 4.6 openings become 9.14 × 3.36, R1.43 (GCT's panel spec). The gasket seals on the flat inner face; a 0.1–0.3 mm raised seal land around each opening sets the squeeze, its height fixed from the first P2 parts. Reason: on today's tolerances (socket ± 0.15, gasket ± 0.10, MJF boss ± 0.20, solder ± 0.05) the squeeze is 0.55 ± 0.27 mm (RSS), and GCT asks for at least 0.45. A 1.0 mm deep recess, about 27 × 7.5 mm, around both ports in the outer face, so plug overmoulds reach full insertion: the socket face sits 2.45 mm below the outer face, about 0.8 mm deeper than GCT's own panel (my figure from their mating view).
3. **Parts list:** ST-517 becomes the GCT pair, EUR 1.57 / 1.39 / 1.33 per socket at 100 / 500 / 1,000 heads (in the cost model, D105).

Nothing changes for the customer (D13): the same cables, the same two ports, no new tool. IPX6 is still tested on the first production sample (D89).

### As built (6 Dec 2026, night)

**ST-501 rev B, production** (`hardware/electronics/mainboard-prod/`). The P0/P1 board (rev A, `hardware/electronics/mainboard/`) is unchanged and still the one ordered for P0 and P1.

- Built from the rev A design with three text changes (board name, revision, the socket's catalogue entry `USBC_SEALED`), so the schematic cannot drift from P0's. New footprint `USB_C_Receptacle_GCT_USB4725-03-C` from GCT's drawing (`tools/stfp.py`): 24 pads 0.30 × 0.90 at 0.50 pitch, rows at ±0.85 mm, the shell slots and pegs where the GT-USB-7051A had them.
- **385 of 391 parts keep their rev A position exactly** (read from the rev A board). Six small parts beside the wider socket body moved — the proposal named only D4 and R21; four test points had to move as well: D4 1.3 mm north-east (onto the CC1 via it already used), R21 0.2 mm north, TP12 to the inner face over its VBUS_A via, TP15, TP20 and TP21 to the nearest free spot beside copper of their own net.
- At both sockets every data pin now runs out of the pin field to a via just beyond it (the 0.50 mm pitch leaves no room for vias in the pads): D+ is joined under the socket on the inner face, D− on inner layer 2, VBUS straight up into the copper pads as before. The rest of rev A's routing is kept, with the corrections listed in `route_fixes.py`.
- Checks to the Phase 4 standard: **ERC clean; DRC 0 errors, 0 unconnected items**, 14 warnings of the same kinds as rev A (silkscreen overlaps and two library-mismatch notes); **all 17 power nets pass the path-width check** (VBUS_A and VBUS_B neck at about 1.5 mm at the socket, as on rev A). One fix outside the sockets: the 3.3 V converter's switch-node copper and the system-rail copper overlapped at equal priority, so the fill depended on file order and left a 0.09 mm² island; the switch node is now one priority lower, as rev A's fill happened to give.
- **Fab files: not made yet.** You asked to see the routed board first: `docs/img/08-st501-prod-board.png` (whole board, both faces) and `docs/img/08-st501-prod-usbc.png` (both sockets, rev A against rev B, moved parts in purple). They are made once you approve. The GCT socket is not stocked by LCSC: JLCPCB places it from global sourcing or consigned parts; the gaskets are fitted at assembly (station S4), not by JLCPCB.

![ST-501 rev A and rev B around the two USB-C sockets](img/08-st501-prod-usbc.png)

**ST-315 rev D, production bezel** (`build_bezel(prod=True)` in `hardware/cad/stcad/parts_misc.py`; drawn on 6 Dec as rev D by `tools/production/bezel_prod.py`; superseded on 8 Dec by **rev E** (foam seal D126, D99 chamfer, 6.0 bosses), `hardware/production/drawings/ST-315-rev-E.pdf`). P1's ST-315 stays at rev C in the P1 drawing set.

- Openings 9.14 × 3.36 R1.43, +0 / −0.04 (GCT's panel spec).
- A seal land round each opening on the inner face, out to GCT's gasket-pocket size 11.00 × 5.50 R1.60, **0.15 mm high** (a parameter). The tool is cut steel-safe at 0.10 and raised to 0.10–0.30 from the first P2 squeeze test.
- Gasket squeeze = 0.55 + land height: 0.70 mm nominal (47 % of the 1.50 gasket). On moulded tolerances (boss ±0.10 instead of MJF's ±0.20) the RSS band is 0.49–0.91, all above GCT's 0.45 minimum.
- Plug recess 27 × 7.5 R2.5, 1.0 deep, round both ports on the outer face; the socket face sits 2.45 mm below the outer face (1.45 below the recess floor).
- Material at the moulding RFQ: PC/ABS or ASA (UV), D107. Mass 26 g in PC/ABS.

![Section through port A: bezel rev D, socket and gasket](img/08-st315-prod.png)


## Assembly line and end-of-line test (deliverable 8, part 1, 6 Dec 2026)

Full plan: `hardware/production/assembly/assembly-line-plan.md` (stations, equipment, in-process checks, test steps and limits, rework). Model: `tools/production/assembly_line.py` (self-tested; screw counts from the CAD joint table, test time from the simulator). **Nothing here has been timed on a real head**: the standard times are estimates until the P1 build ("Numbers pending P1", row 16).

**The line.** Six stations on one U-shaped bench, two people (D92):

| Station | Who | Minutes per head (with 15 % allowance) |
| --- | --- | --- |
| S1 Kit check, 34 heat-set inserts, battery pack | helper | 23.2 (+ 90 min on the charger rack) |
| S2 Three cartridges: component sets, belts, encoders | Bruno | 57.6 |
| S3 Head mechanics: body, tower, arm, roll, wedge, harnesses | helper | 42.8 |
| S4 Electronics, covers, firmware and serial | Bruno | 10.5 |
| S5 End-of-line test | Bruno | 6.3 (+ 42.5 min the head runs alone, PEC run-in included) |
| S6 Box and ship | helper | 8.0 |
| **Total** | | **149 person-minutes: Bruno 74, helper 74** |

![Line balance](img/08-line-balance.png)

**Labour per head, now in the cost model:** 3.22 h at 100 heads (learning), 2.48 h at 500, 2.23 h at 1,000 (fixtures, electric torque driver). The spec guessed 3 / 2 / 1.5 h. The two people make 4.3, 5.6 and 6.3 heads a day at those paces: 23, 89 and 159 working days a year for 100, 500 and 1,000 heads. At 1,000 they are busy three days in four. 42 % of the operator time is driving the 201 screws, 127 of them in the cartridges and on the reducer outputs.

**End-of-line test.** The head tests itself. A factory-test mode is now part of the firmware (WebSocket API 1.2: `factory.start`, `factory.status`, `factory.confirm`, `factory.abort`, `factory.limits`; `docs/05-firmware.md` 6.3), driven by a station app on a laptop that shows the prompts and keeps one report per serial. Fourteen steps: power and rails, charger, six operator prompts (buttons, display, LED, port B, shutter, radio), encoder noise, the encoder map on all three axes, full travel at 8°/s, raw lost motion, 60 s of tracking, park. **12.8 min of head time, 6 min of operator time.** 24 limits, 11 of them pending P1 (encoder noise, map residual, non-linearity, following error, StallGuard, lost motion, tracking, cell balance); the table is in the plan and in `hardware/production/assembly/eol-limits.csv`, read from the firmware.

Tested in the simulator (33 of 33 firmware tests; app 40/40, API check 47/47, protocol 18/18, source checks 40/40): a new head passes every item; an altitude reducer with 60″ wind-up fails at `lost_motion.alt`; a roll encoder with 30″ noise and an operator's "no" both fail; the test refuses to start while tracking and aborts cleanly. The simulator also found a real point: a roll encoder map made over one payload's roll travel left the axis slipping beyond it, so the test now runs with a factory envelope (no payload: the widest roll travel any payload allows) and puts the customer settings back afterwards.

**Questions (batched; recommended answer first, carried on as "pending approval").**

| # | Question | Recommendation | Why | Customer-handled parts (D13) |
| --- | --- | --- | --- | --- |
| Q85 | Station equipment: the list in the plan, section 2 (insert press, spot welder and cell tester, pack charger rack, two preset torque screwdrivers, arbor press, two test stands, laptop and label printer) | **Approved 7 Dec (D108):** approve the list; price it at an equipment RFQ next session; buy at the P2 gate, not now | The line times assume it; the cost model's EUR 6,481 fixtures-and-test-station line gets checked against real prices | None |
| Q86 | Battery packs: build them ourselves (spot welding at S1) or buy finished packs from a pack assembler | **Approved 7 Dec (D109):** build them ourselves for P2 and the first 100; send an RFQ to two EU pack assemblers for 500 and up | The pack is 7 min of operator time per head (6 % of the line) plus a spot welder, a cell tester and the rack; a bought pack saves that at 1,000 heads if its price is right. Cells, board and shell stay our design either way | None: the pack stays tool-free and sealed (D13) |
| Q87 | PEC: trained at the factory or by the customer with the app | **Approved 7 Dec (D110):** at the factory: an unattended 30 min run-in after the test, recording PEC on all three axes at once at a constant rate, saved on the head | The spec's tracking figures assume PEC trained on each head; the run-in also catches early failures. Needs a firmware change (PEC while jogging, three axes at once): next session if approved | None; the customer can still retrain it with the app |

## Station app, equipment, packs and fixtures (deliverables 7, 8 part 2 and 9; 7 Dec 2026)

Everything here ran in the simulator or exists on paper. Nothing has been ordered, built or run on a real head.

**PEC run-in (D110).** A new last step, `pec`, in the firmware's factory test:

1. The head leaves park, moves roll to the middle of its travel and altitude to 30°.
2. All three axes run at the sidereal rate with PEC and the encoder correction off.
3. It records two wave-generator turns (2 × 862 s), fits harmonics 1–12 per axis, then saves and plays the three tables.
4. The head parks again.

Limits per axis: `pec.pp` ≤ 60″ and `pec.noise_rms` ≤ 8″ (both pending P1, row 19); no new fault during the run-in; tables saved.

In the simulator a 40″ reducer reads 39.9–41.4″ p-p, and the fit leaves about 1.3″. A roll reducer at 90″ fails. With the correction off, PEC takes azimuth tracking from 14.3″ to 1.7″ RMS. With the correction on, the simulator shows no gain, because the 5 Hz loop already holds about 2″. The real gain is measured on P1.

Fixing this test found a motion-core bug: the encoder correction was undoing PEC. It is fixed (`docs/05-firmware.md` 6.3). The firmware tests now pass 35 of 35. The end-of-line test takes 42.5 min of head time, but only 6 min of the operator's time.

**Station app (deliverable 8 part 2).** A Factory test page in the Windows app (`app/ui/screens/factory.js`; shared code `app/shared/factory.js`). It shows on Windows, or with `?station=1`, and has the Day/Night/Red switch. On the page:

- Serial number, operator and run preset: full test, re-test after a mechanical fix, or without the PEC run-in.
- Live progress with time left, and the operator prompts with Pass/Fail buttons (keys P and F).
- The results table and the step list.

When the test ends, the page saves the report as JSON and PDF in Documents\Canopus factory, adds a line to `factory-log.csv`, and prints the serial label: 62 × 36 mm on 36 mm laminated tape, with a QR code. The PDF and QR writers are our own, with no libraries.

Tests: node 47/47 (7 new) and Windows backend 39 passed with 3 skipped (6 new). In Chromium against the simulator the full test passed, the report printed on 2 pages and the label's QR code decoded. Samples: `hardware/production/assembly/station/`.

**Equipment RFQ CAN-RFQ-002 (D108).** 23 lines for one pilot-line set, plus 2 for the 1,000-head pace. List prices were read on 7 Dec 2026, each with its shop link: **EUR 3,986 excl. VAT** (EUR 4,903 with VAT; EUR 4,010 since line E26 was added, D119), plus EUR 661 for the electric torque driver later. EUR 1,478 of it rests on search results or estimates, mostly the torque checker (EUR 1,058). Send it to Bechtle Portugal, Bürklin, RS and keenlab; the steps are in the folder's README. It is now a tooling line of its own in the cost model.

**Battery packs (D109).** `hardware/production/packs/pack-build-plan.md` has 10 steps:

1. Cell check per lot.
2. Match the four cells: 10 mV and 10 % apart at most.
3. Load the welding nest ST-921.
4. Weld 16 strips.
5. Peel test once per session.
6. Solder the board.
7. Gauge golden image, calibration and seal (TI SLUA743 or BQ-PRODUCTION-SW).
8. Close the pack.
9. Charge to 7.70 V and read the gauge.
10. Label and record.

It takes 9.1 operator minutes per pack. The gauge step is new and adds 2.3 min per head to the line. The plan also has a record sheet per pack.

Own pack cost: EUR 50.18 / 35.68 / 32.12 at 100 / 500 / 1,000 heads (8 Dec, rev D pack parts: EUR 53.48 / 36.37 / 32.62). A bought pack has to come in under EUR 22.48 / 20.44 delivered with the assembler's cells, or EUR 5.18 / 4.37 with ours, because our board and shell are supplied to the assembler either way. Our labour is only EUR 3–4 a pack, so our own line will probably stay cheaper.

RFQ CAN-RFQ-003 goes to Jauch Quartz (Germany: small series built in Germany, UN 38.3 in its own lab) and AceOn (UK: no strict minimum order). Reserves are EDM Tech (Aveiro) and Cell Pack Solutions. CM Batteries was dropped: it lists no factory.

**Fixtures ST-9xx (deliverable 7).** Made in build123d (`tools/production/fixtures.py`, `hardware/production/fixtures/`):

| Fixture | What it is | Made in |
|---|---|---|
| ST-901, ST-902 | Cartridge assembly nests | 6061 |
| ST-903 (×2) | Test-stand plates: two wedge dowels and a 3/8″-16 stud | 6061 |
| ST-904 + ST-905 | Payload dummy: an Arca-type rail with a sliding 3.8 kg mass, giving up to 1.2 N·m of unbalance | 6061 rail, 304 mass |
| ST-911–913 | Three insert-press nests, for the body (two positions) and the tower | MJF PA12 |
| ST-921 | Pack welding nest | MJF PA12 |
| ST-922 | Pack blade adapter (specification only) | — |

The nests are cut from the product CAD: the part is swept upward, with 0.4 mm side clearance. A fit check confirms that each part sits in its nest with no overlap and rests on it.

Price: EUR 648. The MJF parts are priced by weight; the CNC parts are estimates until the JLCCNC quote. The cartridge-nest pockets come from the P1 housing: re-cut them from the CNC housing drawing (deliverable 2) before ordering.

**Effect on cost.** Labour is 3.22 / 2.48 / 2.23 h per head. One-off line cost at 100 heads is EUR 7,411: equipment EUR 3,986, fixtures EUR 648, board jigs EUR 2,777 (estimate). Landed cost per head with component sets is **EUR 1,424 / 1,191 / 1,068** at 100 / 500 / 1,000 heads, against 1,414 / 1,189 / 1,066 before.

**Questions (batched; recommended answer first, carried on as "pending approval").**

| # | Question | Recommendation | Why | Customer-handled parts (D13) |
| --- | --- | --- | --- | --- |
| Q88 | The end-of-line test runs with no payload. Add a loaded sample check with the payload dummy ST-904/905? | **Approved 7 Dec (D111):** 1 head in 25 at P2 and the first 100 (1 in 50 after that if all pass): the dummy at +30 mm, `cal.balance` must read the offset, and 10 min of tracking stays under the tracking limit. The dummy is also used in the P2 type tests | Clamp, torque margin and balance reading are only tested loaded. It costs 1 min of operator time and about 15 min on the stand for each head checked | None |
| Q89 | Serial numbers and labels | **Approved 7 Dec (D112):** heads `CAN-<batch>-<nnnn>` (batch `P2` for the pilot, then year and month, e.g. `CAN-2701-0042`); packs `CANPK-<batch>-<nnnn>`, packed in the box of the head with the same number; labels 62 × 36 mm, black on white laminated 36 mm tape (Brother TZe-261), serial and QR code. As built in the station app | The station app, the reports, the pack record and the label printer all need one format before P2 | None: the labels are under the head and on the pack |

## Loaded sample check, board jigs, packaging and the P2 pilot (deliverables 4, 10 and 12; 7 Dec 2026)

**Seventh instalment.** You approved Q88 and Q89 (D111, D112). Still nothing ordered, measured or quoted.

**Loaded sample check (D111).** Built into the factory-test firmware as `factory.start {"loaded":true}` (six steps: dummy centred, `cal.balance`, mass to +30 mm, `cal.balance` again, 10 min sidereal tracking, park) and the "Loaded sample check" preset of the station app. It runs on heads 0001, 0026, 0051 and 0076 of each batch. Limits `balance.shift` ≥ 0.030 and the loaded tracking limits are pending P1 (row 20). Line plan section 3; firmware unit tests 37/37, station-app tests 9/9.

**Board test and programming jigs (deliverable 4, the rest).** `hardware/production/board-jigs/`, generated by `tools/production/board_jigs.py` straight from the KiCad files, so a board change moves the probes with it. One press frame ST-930 takes three sets of POM-C plates: ST-931 for the mainboard (33 INGUN probes, 17 of them from above), ST-932 for the encoder board (9 probes and a magnet spindle at the 1.5 mm gap of D96), ST-933 for the battery board (11 probes, a two-channel supply as the cell simulator). ST-934 is a small interface board (Pico 2, two 16-way muxes, BOOTSEL and load relays). The script checks probe pitch, that every probe lands on bare copper, that a finger or island supports the board within 9 mm of every probe, plate clearances and the 4.3 mm working stroke: all pass. The station script specification and its limits per board are in the README (two limits pending P1). **EUR 1,169 for all of it**, against the USD 3,000 estimate; drawings, STEP and probe maps are in the folder. Each board is tested at S1 (+130 s per head; Q90).

**Packaging (deliverable 10).** `hardware/production/packaging/`, generated by `tools/production/box_and_foam.py` and `box_print.py` from the head CAD. A RAJA double-wall box 450 × 350 × 350 mm with an eight-layer PE foam insert (bottom tray and lid tray, through-cuts only, DXF per layer and a STEP of the insert). The head stands in the park pose with the pack inside it (Q91); the wedge and an accessory bag have pockets of their own. Cushion check by the energy method for a 1 m drop on every face: 38–50 g against a 50 g limit (assumed; P2 drop test checks it). Gross 9.2 kg. Print files: box artwork (one colour, Canopus wordmark, handling symbols), front-panel label, the **quick-start card** (A6, two sides, PDF), and a 100 × 150 mm box label with serial, pack serial and QR code. Box, foam and labels: **EUR 58.53 / 36.30 / 35.32 per head**, the foam priced at the only EU instant rate (upper estimate). A foam RFQ to converters is the next step.

**P2 pilot plan (deliverable 12, draft).** `hardware/production/pilot/README.md`, with the order quantities, the test matrix and the budget written by `tools/production/p2_pilot.py`. Six heads CAN-P2-0001 to -0006 built on the production line from the 100-head processes: 0001 the reference (T1–T5, T7, T8, T11), 0002 water and transit (IPX4, drop, transit), 0003 climate and 500 h endurance, 0004–0006 lent for field use. Three gates: G0 start (needs the P1 report), G1 first article after head 0001, G2 sign-off about 42 working days after the parts arrive. Parts about EUR 10,700 (EUR 7,875 at 100-head prices), plus EUR 5,873 of line equipment, jigs, fixtures and label printer that stay for production: about **EUR 16,600 before VAT**. Every item that waits on the P1 report is marked ◆ P1 there.

**Effect on cost.** Labour 3.27 / 2.52 / 2.27 h per head (board tests at S1). Tooling at every volume EUR 5,873. Landed cost per head with component sets **EUR 1,471 / 1,229 / 1,105** at 100 / 500 / 1,000 heads (was 1,424 / 1,191 / 1,068); housed units EUR 1,764 / 1,480 / 1,314.

**Questions (batched; recommended answer first, carried on as "pending approval").**

| # | Question | Recommendation | Why | Customer-handled parts (D13) |
| --- | --- | --- | --- | --- |
| Q90 | Where the boards are tested | **At S1, in-house, on our own pogo-pin jigs**, for P2 and the first 500 heads; ask JLCPCB for a function-test quote with the 1,000-head order | A board fault found inside a closed head costs a strip-down; the jigs cost EUR 1,169 and 130 s per head | None |
| Q91 | Pack in the box | **Shipped inside the head**, at storage charge | One pocket less, nothing loose, the head switches on out of the box; the alternative needs a 400 mm deep box | The customer finds the pack already fitted; the quick-start card says so |
| Q92 | P2 batch size | **6 heads**: reference, water and transit, climate and endurance, three in the field; 7 packs, 8 boxes | One head for each destructive or long test; five would drop the endurance run or a field head | None |
| Q93 | Loaded check in P2 | **On all six P2 heads**, then D111's 1 in 25 from the first production head | D111 as written covers only head 0001 in P2; six readings show the spread before the limit is used | None |
| Q94 | Field use | **Lend 0004–0006 for 6 weeks to three outside users**, each with a different payload class, with an issue form and the end-of-line test on return | The head is for many kinds of gear (D40); users find what the bench does not | Three users see the head before launch |

## Board test page, box label, foam RFQ and the P2 test kit (deliverables 4, 10 and 12; 7 Dec 2026)

**Eighth instalment.** You approved Q90–Q94 on 7 Dec ("Approve all"): **D113** board tests at S1 on our own jigs, **D114** pack fitted in the head, **D115** six P2 heads, **D116** loaded check on all six, **D117** three heads lent for field use. They were approved as recommended, so the line model, packaging and pilot plan keep their numbers; the "pending" marks are gone from them. Still nothing ordered, measured or quoted.

**Board test page (D113).** The station app has a **Board test** page for S1 (`app/ui/screens/boards.js`; logic `app/shared/boardtest.js`). It runs the station script of `hardware/production/board-jigs/README.md` step by step for each board: ST-501 on ST-931 (short check, six rails, outputs off, ESP32 bring-up image, bring-up menu with the motor rail at 10 V and 16 V, the RP2354A image by the menu, else by SWD, else by BOOTSEL and USB, production images and versions, idle current), ST-520 on ST-932 (supply current, PWM, 20 SPI reads at rest with the frame CRC, one full turn of the magnet spindle by the operator with a jump check, NTC pad) and ST-602 on ST-933 (cell simulator, wake, SMBus voltages, fuse gate, pack-present, load through both FETs). Each board gets a JSON and A4 PDF report by its serial and a line in `board-log.csv`; a board without a JLCPCB code gets a 24 × 12 mm station label. ST-934 is not designed yet, so the page runs on a **simulated station** (`app/shared/jigsim.js`) that answers the same command lines; faults can be put on the simulated board to see every failure path. 14 new node tests, all passing. Writing it found one gap in the jig spec: the gauge's VCC on ST-602 is fed through the charge FET's body diode, so it reads about 6.8 V even with the gauge asleep; the wake step now also needs the gauge to answer on SMBus. ST-934 gains a separate load relay K3, a `vload` input and a plate-ID resistor (README section 3).

**Box label page (S6, D112, D114).** The 100 × 150 mm label of deliverable 10 is now printed from the station app (`app/ui/screens/boxlabel.js`): scan the head's serial, the pack serial follows (CANPK-…), packing date, contents, gross weight and box size, QR code; print on the S6 thermal printer (the Munbyn label printer already in the pilot budget) or save the PDF.

**Foam RFQ CAN-RFQ-004** (`hardware/production/rfq/foam/`, generated by `tools/production/foam_rfq.py`). The eight-layer insert: lines A (CNC-cut, 100 a year), B (die-cut, 500 and 1,000), D (dies), S (8 sample sets for P2) and G (their own grade); questions ask for the foam's cushion curve, so the drop calculation can be rechecked. To **Epoli** (Trofa; Portuguese message: it makes PE foam and laminates and cuts it, but its pages do not say it die-cuts for customers), **Polyformes** (UK; CNC ±0.8 mm, die-cut, minimum order GBP 250) and **GWP Protective** (UK), with **ZFoam** (Zaragoza) as the EU reserve. What a quote must beat: EUR 53.87 / 32.15 / 31.70 per set.

**P2 test kit.** Neither the P0/P1 order plan nor the line equipment had a spray nozzle, a scale, a fan, an anemometer or a heated box. Priced on shop pages on 7 Dec (`hardware/production/pilot/p2-test-kit.csv`): an IEC 60529 IPX3/IPX4 hand-held nozzle with gauge and shield (Shenzhen Chuangxin, USD 500–700, ex China, plus freight; import duty not priced), a light stand and Manfrotto 035 clamp to hold it, hose and bucket (flow set by weighing: 10.0 kg of water in 60 s), a 40 kg / 1 g scale, a feeler-gauge set (EUR 813 at G0); and for T10/T11 a Trotec TTV 4500 S axial fan (a floor fan does not give 5 m/s at 1 m), a BA16 anemometer, a heated box from an ITC-308 thermostat, a 150 W ceramic emitter and XPS board, and a UNI-T UT325 thermocouple logger (EUR 483). P1 runs T10 and T11 first, so those go into the P1 order plan, wave 3 (Q96). Field shipping for the three lent heads, EUR 164, is added. **P2 total about EUR 17,600 before VAT** (was 16,600); only the parts (about EUR 10,700) and the shipping are the pilot's own cost.

**Not done this session:** ST-934 in KiCad (schematic, layout, ERC/DRC, fab files) and its Pico firmware and Windows driver. The Board test page will use them unchanged: the station sends the same command lines to the real jig.

**Questions (batched; recommended answer first). Approved 7 Dec 2026 as recommended: Q95 → D119, Q96 → D120.**

| # | Question | Recommendation | Why | Customer-handled parts (D13) |
| --- | --- | --- | --- | --- |
| Q95 | Board serial numbers | **Use the JLCPCB 2D code on the board where the order has one; otherwise the station prints a 24 × 12 mm label `ST501-<batch>-<nnnn>` (ST520-, ST602-), batch as the head's (D112)**, on TZe-231 tape in the S5 label printer; the board serial goes into the head's report when the board is fitted | Every board report needs a key that the head record can point to; the station label covers boards ordered without a code | None |
| Q96 | T10/T11 test gear | **Buy the fan, anemometer, heated-box parts and thermocouple logger with the P1 order (wave 3, EUR 483), and reuse them in P2** | P1 runs T10 and T11 first and the P1 plan had nothing for them | None |

## ST-934 jig interface board, firmware and station driver (deliverable 4; 7 Dec 2026)

![ST-934 rev A, routed: front and back](img/08-st934-board.png)

**Board** (`hardware/electronics/jig-interface/`, fab files in `hardware/electronics/fab/st-934/`). It is the board-test station's link to the test plates ST-931–933 (D113). A Raspberry Pi Pico 2 H plugs into two sockets, and its USB port goes to the station PC. The board carries:

- two 16-way analogue multiplexers into one buffered ADC input: the plate's 16 lines A0–A15 and the board's own supply nodes, all through 100 k / 10 k dividers (1:11, 33 V full scale), ground channels for the offset check, and a plate-ID resistor that tells ST-931, ST-932 and ST-933 apart;
- a 3.0 V reference;
- a 0.1 Ω shunt with an INA181A1 (1.5 A full scale);
- three relays: BOOTSEL to ground, a wake pulse on the pack terminals, and a 10 Ω load;
- SPI, SMBus and PWM-in lines to the plate;
- a 2 × 20 IDC header to the plate and a terminal block for the Korad supply.

The figures:

- 100 × 90 mm, four layers: inner ground and 3.3 V planes. Two layers left ground islands that could not be joined.
- 126 parts, 114 of them placed by JLCPCB; BOM 22 lines, all with LCSC numbers.
- ERC clean; DRC 0 errors and 0 unconnected. The ten warnings of 7 Dec are gone: the silkscreen overlaps on 8 Dec (eleventh instalment), the ground-pour sliver on 8 Dec (seventeenth instalment).
- The supply and load paths are at least 0.8 mm wide (1.0 mm on VIN and VDUT). By IPC-2221 an outer 35 µm track 0.8 mm wide carries 2.0 A at 10 °C rise, against 1.5 A full scale.

**Firmware** (`firmware/jig/`, version 1.0.0, Pico SDK). One text line in, one JSON line out: `id`, `mux`, `adc`, `ishunt`, `relay`, `vload`, `spi`, `smb`, `pwm`, `pin`, `status`, `help`.

- The wake and load relays drop by themselves after 5 s.
- Everything switches off when the USB host goes away.
- Host test: 90 checks of the command layer, plus 44 checks that every pin and scale matches the board generator.
- The "Firmware and apps" workflow builds the UF2 file.

**Station driver** (`app/windows/backend/startracker_desktop/jig_station.py`, behind `jigCommand`). It finds the ST-934, the Korad KA3305P and the USB-serial adapter by their USB IDs. It drives the KA3305P over its serial commands: the two channels in series for up to 10 V, read back with `VOUT`, `IOUT` and `STATUS?`. It flashes the ESP32-S3 with esptool and the RP2354A with OpenOCD (SWD) or picotool (USB), and reads versions from the boot log. Settings are in `station.json` and the ADC calibration in `station-cal.json` in the factory folder. 14 tests run against fake serial ports.

**Cost.** `tools/production/st934_cost.py` prices the BOM at LCSC prices read on 7 Dec with JLCPCB's assembly fees: **EUR 110.26 for two boards** (one a spare). The four-layer bare board is an estimate until the JLCPCB quote. The Pico 2 H is bought separately (EUR 5.36). The station line of the jigs is EUR 358; all jigs come to EUR 1,235.

**Open points for P1:**

- The LM4040B30 reference had only 10 in stock at LCSC on 7 Dec (still 10 on 8 Dec). Two boards need two. If it runs short, LM4040C30IDCKR (C701882, 10 in stock) fits the same SC-70 pads; its 0.5 % is taken out by the station's calibration. LM4040QEEM3-3.0 (C2870540) would need a new footprint.
- ~~The bring-up firmware's menu item 9 cannot hold the 10 V and 16 V motor rails~~: closed in the tenth instalment (menu item H).
- ~~The release image prints no RP2354A version line~~: closed in the tenth instalment (`RP2354A firmware x.y.z …`; console on J5 as well).
- The KA3305P reads current in 1 mA steps, so the cell-simulator current is recorded only, not judged.

## Board-test station firmware hooks and the P2 order plan (7 Dec 2026, tenth instalment)

**Station hooks in the firmware.** Two gaps left by the ST-934 work are closed, and a third found on the way:

- **Rail hold.** Bring-up menu item **H** asks for 0, 10 or 16 V and the RP2354A holds the motor rail there (test 16, `RT_RAIL_HOLD`, logic in `firmware/rp2354a/motion/rail_hold.c`). The station sends `uart H 10`, reads VMOT at TP30 through ST-934, then `uart H 16`, then `uart H 0`. The hold drops by itself after 120 s, on 0, on abort, or when another RP2354A test starts, so a forgotten hold never leaves the rail up. Item 9 (the C1 bench test) is unchanged.
- **RP2354A version line.** After its start-up check of the RP2354A, the release image prints one line, `RP2354A firmware 0.1.0 (MOTR), link protocol 1`, or `RP2354A firmware check failed: no answer on the link`. The station reads the version from that line only; the old pattern could have taken a number from any line naming the RP2354A.
- **Console on J5.** The ESP32-S3 console was on the USB-serial/JTAG of port A only, but the station talks to the board through its USB-serial adapter on the J5 pads (UART0). So neither the bring-up menu nor the start-up log would have reached the station. The console is now UART0, with the USB-serial/JTAG as a second output, and the menu reads keys from both. The USB pins stay with the USB-serial/JTAG (D69), so the web flasher still works.

Tests: firmware unit 43/43 (+6: hold levels, limits and timer; menu and RP2354A agree on test 16; the version line matched with the station's own pattern read from `jig_station.py`; console settings), station script node 15/15 (+1), Windows backend 64 passed + 3 skipped (+1). The "Firmware and apps" workflow built the RP2354A and ESP32-S3 images with the changes (run 47931520392). None of it has run on a board.

**P2 order plan and order guides (deliverable 12, next part).** `hardware/production/pilot/p2-order-plan.csv` / `.xlsx` and `p2-order-guides.pdf`, written by `tools/production/p2_order_plan.py`. 198 lines in 22 supplier orders A–V in four waves, EUR 17,745 before VAT (checked against the pilot budget). EUR 8,597 (48 %) rests on a P1 result and is marked ◆ P1 with the reason: reducer sets and bearings, the 60T pulley, the machined and MJF product parts (deliverable 2 drawings, real prices from the P1 invoices), the three production boards, and fixtures ST-901/902. The guides give, for each order, why and when, the repo files to download, the point-and-click steps (JLCPCB parts and boards with every option, JLCCNC, JLC3DP, the set maker's confirmation text, the nozzle inquiry, the shops), the lines, and what to check before paying. Writing it found that the spare mainboard and cartridge board had no chips in the quantities (+EUR 49, fixed and self-tested).

## ST-930 press frame and deliverable 2, first part (8 Dec 2026, eleventh instalment)

**ST-930 press frame (deliverable 4).** Drawn in build123d beside the jig plates (`tools/production/board_jigs_frame.py`, run by `board_jigs.py`; files in `hardware/production/board-jigs/`, section 3 of its README). Base, platen, bridge and clamp upright in 6061 plate, four locating pillars, two stop sleeves and a plunger coupling turned; two 12 h6 × 165 posts with LMF12UU bushings. All three pressure plates now have their top face at one height (ST-932-3 and ST-933-3 thicker), so the frame closes to one fixed stop for every jig. Checks, run with every jig: closed height, probe stroke (all 53 probes at 4.3 mm), probe reach read from the plate solids, loading gap when open (ST-931 16.6 mm, the least), receptacle tails, clamp force and stroke, bushings on the posts: all pass. Frame EUR 336 (clamp and bushings page prices; the JLCCNC parts estimated, as JLCCNC gives a price only after upload and sign-in); jigs EUR 1,334; P2 EUR 17,843 (+EUR 98).

**Q100 (approved 8 Dec 2026: D123).** Rev A of the jig README named a Destaco **DE201** vertical hold-down clamp for the press. That clamp (Destaco 201-U) holds 440 N and reaches only 15.9 mm under its bar (Destaco catalogue MC-VHD 11–12), so it cannot drive the platen through the 30 mm the operator needs to lay a board on its pins. Recommended: a **Destaco 603-M** straight-line (push-pull) clamp: 31.8 mm travel, 2,670 N, M8 plunger (catalogue MC-SLA 5–6), EUR 74.37 excl. VAT at Partao, in stock (read 7 Dec 2026). Its plunger is screwed to the platen, so it also lifts it: no return springs. Other options: Destaco 608-M (41.3 mm, no EU price found), Bessey STC-IHH25 (35 mm, about EUR 23, self-adjusting, a different action). +EUR 44 against the DE201.

**Deliverable 2, first part (D122).** The drawing generator now draws GD&T: datum symbols (ISO 5459) on the views, and a second sheet with the tolerance frames (ISO 1101), how the part is made and what changed for manufacture. First part end to end: **ST-331 wedge top plate, production rev D** (`tools/production/dfm_parts.py` → `hardware/production/drawings/ST-331-rev-D.pdf/.step`). CNC 6061 at every volume (D88). Changes: pocket corners R3.2 for a 6 mm cutter (the rib junctions were sharp), dowel holes 4 H7 through instead of blind, M5 taps called out 8 full thread on an 11 mm drill, four set-ups stated. Datums: A top face, B and C the dowel holes, D the hinge bore; eight frames (flatness 0.03 of A, dowel holes Ø0.05 to A, hinge bore parallel 0.05 to A and Ø0.1 to A|B|C, and so on). Mass 126.7 g (rev C 125.6 g). Nothing another part sees moves, so no stack-up row changes. P1 keeps rev C. The rest of the non-reducer parts follow in this form once you have looked at it.

## Deliverable 2: wedge, covers, bezel, tray and door (8 Dec 2026, twelfth instalment)

Every part that does not touch the reducers now has a production revision, drawn in the ST-331 form. Each one has:

- the DFM for its process;
- a STEP file;
- an A4 drawing on two sheets: views and datums on sheet 1; on sheet 2 the ISO 1101 frames, how it is made, the tool for moulded parts, and what changed from rev C;
- a collision check against the P1 assembly.

Index, seal specs and the body changes: `hardware/production/drawings/README.md`. Generator: `tools/production/dfm_parts.py`, with the moulded parts in `hardware/cad/stcad/parts_mould.py`. The P1 files are unchanged (the P1 part volumes were checked before and after).

| Part | Rev | Process | Mass g (rev C) | What changed |
| --- | --- | --- | --- | --- |
| ST-302 wedge lower plate | D | CNC 6061 | 248.1 (245.1) | True milled arc slots (rev C: nine drilled holes each). A fine-adjust slot one cutter can make. Pockets R3.2. Push-screw thread 10 instead of 19. Rest pads face-milled together. Scale laser-marked |
| ST-305 latitude arc × 2 | D | CNC 6061, 2D profile from 6 mm plate | 10.0 (9.9) | Inside corners R2. One solid with true arcs (rev C's file was three solids and polygons). Note corrected to ST-331 |
| ST-319 top cover | D | Moulded (MJF at 100) | 28.8 (27.9) | O-ring 3.0 × ID 117–119 in a 4.2 × 2.27 groove on a 1.0 mm hard-stop rim; 12 screws ≤ 34 mm apart, all outside the cord (D125). Drafts 1°/2°, ribs 1.5 on a 3.0 wall, one gate, no side action |
| ST-315 front bezel | **E** | Moulded (MJF at 100) | 26.1 (26.3) | Rev D (sealed USB-C) plus: foam gasket 1.6 → 1.0 on a hard-stop rim (D126), D99 chamfer modelled, bosses 6.0 OD (no sink on the textured face), 2° edge draft. Replaces rev D |
| ST-317 battery tray | D | Moulded, family tool with ST-318 | 20.2 (22.0) | Screw holes become slots open to the edge, so no side action is needed. Rails drafted 1°. Screws M3 × 6 |
| ST-318 battery door | D | Moulded, four lifters | 20.4 (18.7) | Foam seal on a hard-stop rim (D128, was Q105). Top hooks inside the opening, bottom tongues under the body. Door 66 wide |

**What the moulded parts follow:**

- **Draft:** 1° minimum, 2° on textured faces.
- **Walls:** 3.0, ribs at most 60 % of that.
- **Radii:** R0.5 or more inside.
- **Gates and ejector pins:** marked on the drawing, never on a seal face.
- **Parting line:** drawn.
- **Undercuts:** each is either a shut-off or a named lifter.

**Cord seal on the top cover:**

- The groove bends round each screw pad (7.5 mm about the screw) and is R6 or more elsewhere.
- The groove's centre path is 387.4 mm. A standard 3.0 mm O-ring with ID 117–119 fits it with 1–3 % stretch.
- For P2, cord from the D98 reel, cut to length and spliced, does the same job.

**Groove depth (D98 corrected).** D98's text says 2.15 mm deep. With the stack-up's tolerances that gives 32.8 % squeeze at worst case. Row S12b-FIX uses 2.27 ± 0.08: 16.1–28.9 %, inside the 15–30 % window. The drawings, cost model and this doc use 2.27. The stack-up itself does not change, so it was not rerun beyond its self-test.

**D127 cannot be built, so the door is drawn for Q105.** Two reasons:

- Under the door opening the body has 3.5 mm, its 2 mm floor included. A sealing collar and groove cannot go round the opening.
- The tray is screwed to the door and is wider than any plug ring's bore could be.

So the door is drawn with the bezel's seal, waiting for your answer:

- a 1.6 mm foam gasket inside a 1.0 mm hard-stop rim;
- about 0.1 kN of closing force, which the hooks can hold.

The P1 door's two hooks go through slots in the body wall *outside* the gasket. That is a leak path, and P1 keeps it. In production, two top hooks go through the opening itself and catch behind its top edge. Two tongues hook into a groove under the body. The door is still tool-free: tongues in first, swing it up, press.

**What the body ST-310 must change in its production revision.** It is drawn with the CNC cartridge housings; the README lists each change:

- a flat ledge under the cover rim (top opening about 48 × 125, was 56 × 140);
- 12 insert bosses at the new screw positions;
- flat faces under the bezel and door foam;
- two tongue grooves;
- no hook slots.

**Not drawn yet:**

- **ST-217 roll enclosure.** It sits on the roll cartridge sleeve and seals on the arm pad, so it waits for the reducer drawings (D85, D87). It is also a closed shell, which cannot be moulded in one piece: it needs a split.
- **The handle.** There is none (D124).

**Cost.** The cost model now has:

- 12 cover screws and inserts (+4 each);
- tray screws M3 × 6;
- the cover O-ring at 390 mm;
- the bezel and door seals as die-cut foam: estimate EUR 1.20 / 0.70 / 0.55 each, from the area times the retail sheet price ([Zoro G2595568](https://www.zoro.com/zoro-select-foam-rubber-silicone-116thick-24x24-zusassr-f-226/i/G2595568/), USD 110.99 for 610 × 610 × 1.6 mm, read 8 Dec);
- the drawn masses for the MJF price at 100 heads.

Landed cost per head, component sets: **EUR 1,479 / 1,230 / 1,106** at 100 / 500 / 1,000 heads.

**Weight.** Against rev C: the wedge parts +4.3 g (ST-331 +1.1, ST-302 +3.0, two ST-305 +0.2), the covers +0.6 g (cover +0.9, bezel −0.2, tray −1.8, door +1.7). The head's weight estimate (5.14 kg) does not move.

### Questions and decisions, 8 Dec 2026

| # | Question | Answer |
| --- | --- | --- |
| Q100 | Destaco 603-M straight-line clamp for the ST-930 press | Approved: D123 |
| Q101 | The CAD has no handle: add one or not? | No handle: D124 |
| Q102 | Top cover seal: 12 screws, cord inside them, 1.0 mm rim as the hard stop | Approved: D125 |
| Q103 | Bezel: foam gasket (the cord needs 13 mm of ledge; there is 4 mm) | Foam gasket: D126 |
| Q104 | Door: radial cord seal | Approved: D127. It turned out not to fit: see Q105 |
| Q105 | Door: seal it like the bezel instead? A 1.6 mm foam gasket on a 1.0 mm hard-stop rim; top hooks inside the opening, tongues under the body; tool-free as before | Approved 8 Dec (twelfth session): D128 |

## Deliverable 2: battery pack, base plate, hinge pin and the gaskets (8 Dec 2026, thirteenth instalment)

Q105 was approved (D128): the door is sealed like the bezel. This instalment draws the rest of the parts that do not touch the reducers, in the same form as before (DFM, STEP, two-sheet A4 drawing with ISO 1101 frames, fit check), and puts the three foam gaskets out to quote. Index: `hardware/production/drawings/README.md`. The pack geometry is in `hardware/cad/stcad/parts_pack.py`; the base plate and pin in `parts_struct.py` (`build_base(prod=True)`, `build_hinge_pin_prod()`). P1 is unchanged.

| Part | Rev | Process | Mass g (rev C) | What changed |
| --- | --- | --- | --- | --- |
| ST-605 pack shell, lower | D | Moulded PC/ABS FR V-0, one slide; MJF at 100 | 35.5 (33.3) | Foam seal ST-610 on its wall top (Q106). Split raised 2.5 mm, so the blade connector sits in a closed window, sealed with RTV; two posts behind it take the mating force. Walls drafted 0.5° inward, so it is never wider than rev C. Label recess for the pack serial (D112) |
| ST-612 pack shell, upper | D | Moulded PC/ABS FR V-0, one slide; MJF at 100 | 32.6 (34.9) | Hard-stop rim 0.8 × 1.0 round the split face. Flat seat for the light pipe flange; recess for the window overlay (Q107). M3 insert bosses |
| ST-610 pack seal | D | Die-cut HT-800 foam 1.6 | 0.29 (0.3) | Replaces the printed TPU gasket, which had nothing to stop the squeeze |
| ST-606 cell holder × 2 | D | Moulded PA66-GF30 FR V-0; MJF at 100 | 2.6 (3.1) | 44.6 square with C1.5 corners, to clear the shell drafts; pockets open to the edge (rev C left 0.45 mm walls that cannot be filled) |
| ST-611 pack light pipe | D | Moulded clear PC, polished light faces | 1.9 (2.1) | No TPU lip (that needs a two-shot tool). Gate and ejectors off the light faces |
| ST-613 pack window overlay | A, new | Printed polyester 0.15 + 3M 467MP adhesive, die-cut | 0.17 | Seals the light window; the finger presses the pipe through it (Q107) |
| ST-325 door seal, ST-327 bezel seal | D | Die-cut HT-800 foam 1.6 | 0.43, 0.72 | Drawn as parts, with a DXF for the cutter (D126, D128) |
| ST-301 base plate | D | CNC 6061-T6, two set-ups, hard anodised | 105.6 (96.3) | Six radial ribs under the tripod ring (rev C: a 2 mm skin that a tripod plate pressed on and that chatters when cut). Spigot and bore in one set-up. Lead-in under the bushing bore |
| ST-304 wedge hinge pin | D | Turned 303 stainless, ground 8 h6 | 31.3 (32.2) | Made, not bought, from 500 heads (the Misumi shaft is f8, not h6). End chamfers; M3 threads stated |

The pack parts are checked against each other (the pack is closed, D13): 78 pairs, no overlap, outline 50.00 × 103.00 × 50.00 mm as rev C. The blade connector position, the outline and the ST-602 board ribs (D58) are kept, so the tray, the head and the battery board do not change.

**Not drawn, because they are bought:** ST-306 and ST-309 (thumb screws), ST-308 (clamp knob), ST-330 and ST-332 (coin-slot camera screws). They stay catalogue parts at every volume.

**Why the pack is not sealed with D98's cord.** The cord needs a 7.2 mm land. The pack walls are 2.4 mm, with the cells 0.65 mm inside them, so any wider land overhangs the cells: an undercut for both shells, about 100 mm long, that four lifters would have to form. The same foam as the bezel and door, on a hard-stop rim, fits on the 2.4 mm wall and seals round the four screws itself. This is **Q106**.

**Why the light pipe gets an overlay.** The rev C pipe was printed PETG with a TPU lip printed on it. A moulded clear PC pipe cannot carry a soft lip without a two-shot tool, and a pipe that slides to press the gauge button cannot be sealed by the compressed foam either. A thin printed polyester overlay over the window, on a pressure-sensitive adhesive, seals it and is what the finger presses. This is **Q107**.

**Gasket RFQ CAN-RFQ-005** (`hardware/production/rfq/gaskets/`, `tools/production/gasket_rfq.py`): ST-327, ST-325 and ST-610 together, sent to Rogers BISCO converters (Stokvis Celix Portugal, Marian Europe, Dr. Dietrich Müller; Silex as reserve). The packaging foam RFQ CAN-RFQ-004 stays with the PE foam converters, who do not die-cut silicone. The main question is thickness: Rogers lists 1.6 mm at ± 0.51 mm, and the hard-stop rims need 1.6 ± 0.25.

**Cost.** The gasket estimates now come from a sheet price ([Silex HT800 1.6 mm](https://www.silex.co.uk/shop/sheeting/ht800-flame-retardant-silicone-sponge-sheet/), GBP 71.36 for 915 mm × 1 m, about EUR 90 per m², read 8 Dec) instead of a retail price about three times higher:

| Line | 100 heads | 500 heads | 1,000 heads |
| --- | --- | --- | --- |
| ST-327 bezel seal | EUR 0.95 | 0.60 | 0.45 |
| ST-325 door seal | EUR 0.60 | 0.40 | 0.30 |
| ST-610 pack seal (was cord) | EUR 0.75 | 0.45 | 0.35 |
| ST-613 window overlay (new, estimate) | EUR 0.60 | 0.30 | 0.20 |
| ST-614 RTV round the connector (new; [Bürklin](https://buerklin.com/en/p/momentive/sealants-potting-compounds/rtv-162-weiss-83ml/12L698), EUR 22 per 83 ml tube) | EUR 0.10 | 0.08 | 0.06 |

Pack part masses for the MJF price at 100 heads are taken from the STEPs. ST-301 keeps its price (same set-ups); ST-304 is priced as before. Landed cost per head, component sets: **EUR 1,482 / 1,231 / 1,106** at 100 / 500 / 1,000 heads (was 1,479 / 1,230 / 1,106). Workbook recalculated, 0 errors. The pack family tool keeps its USD 4,000 estimate until the moulding quote, although each shell now needs one slide.

**Weight.** The pack is 1 g lighter than rev C. The base plate gains 9.3 g for its ribs, so the wedge set is about 0.63 kg and head plus wedge about 5.77 kg against D91's 5.75 kg. The head alone was already 5.14 kg (D91: 5.1) since ST-313 rev D. The CNC reducer housings are where the weight has to come back.

**P1 battery door: no tape fix needed.** The P1 door (rev C) hooks into two slots in the body wall outside its gasket, so it would leak under a spray. But the spray test T12 is a P2 test only (spec table T1–T12, and the P2 plan runs it on head 0002), and the P2 heads get the rev D door with no slots. So P1 is never sprayed, and a tape step in the P1 build guide would not be used. The slots are in a vertical wall, so dew or a light shower does little; keep P1 out of rain, as any prototype.

**Stack-ups.** No input changed (the pack, base and pin are in no stack-up row); the self-test passes.

### Questions, 8 Dec 2026 (thirteenth instalment)

| # | Question | Answer |
| --- | --- | --- |
| **Q106** | **Pack shells: seal them with the bezel's die-cut foam (ST-610 rev D, 1.6 → 1.0 inside a 0.8 × 1.0 hard-stop rim) instead of D98's O-ring cord, with the blade connector in a closed window sealed with RTV?** **Recommended: yes.** The other way: a cord groove on a land 7.2 mm wide, which overhangs the cells and needs four 100 mm lifters in each shell tool, or a pack 10 mm wider in both directions, which changes the tray, the body and the door | **Approved 8 Dec 2026 (D129).** |
| **Q107** | **Pack light pipe: seal its window with a printed polyester overlay ST-613 (0.21 mm, adhesive-backed, in a recess) instead of a TPU lip on the pipe?** **Recommended: yes.** The other way: a two-shot PC + TPE pipe (a second tool and higher piece price), or a fixed pipe with a separate sealed button | **Approved 8 Dec 2026 (D130).** |
| **Q108** | **Every part that does not touch the reducers is now drawn. While nothing arrives, write the next two RFQs from those drawings: CAN-RFQ-006 moulded parts (aluminium tools from 500 heads, piece prices at 500 and 1,000 a year) and CAN-RFQ-007 motors, pulleys, belts and the Arca clamp?** **Recommended: yes.** The moulding quote replaces the USD 24,000 tooling estimate and the moulded piece prices, the largest estimates left outside the reducers | **Approved 8 Dec 2026 (D131).** |

## The moulding RFQ and the drive-parts RFQ (8 Dec 2026, fourteenth instalment)

Q106–Q108 were approved (D129–D131): the pack seals with die-cut foam and an RTV-sealed connector window, the light-pipe window with a printed overlay, and the next two RFQs are written from the drawings. The ten drawings of the thirteenth instalment and the working book Edition 6 read right. The pack drawings were rebuilt so their notes carry D129/D130 (no size or mass changed; pack fit 78 pairs, 0 overlaps).

**CAN-RFQ-006, moulded parts** (`hardware/production/rfq/moulded-parts/`, made by `tools/production/moulding_rfq.py`). One line per tool, from each drawing's mould record; the self-test checks that every moulded drawing is in exactly one tool and that slides, lifters, material and quantity match the drawing.

| Line | Tool | Parts | Material | Tool asked | Side actions | Estimate |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | Top cover | ST-319 | PC/ABS or ASA | aluminium | none | USD 4,000 |
| M2 | Front bezel | ST-315 rev E | PC/ABS or ASA | aluminium | none | USD 4,000 |
| M3 | Tray + door (family) | ST-317, ST-318 | PA66-GF30 | steel or steel inserts | 4 lifters | USD 6,000 |
| M4 | Pack shells (family) | ST-605, ST-612 | PC/ABS FR V-0 | aluminium | 2 slides | USD 6,000 |
| M5 | Cell holder, 2 cavities | ST-606 | PA66-GF30 FR V-0 | steel inserts | none | USD 3,000 |
| M6 | Light pipe | ST-611 | clear PC | polished steel inserts | none | USD 3,000 |
| (M7) | Roll enclosure, later | ST-217 | – | – | – | USD 4,000 |

Two findings: the **light pipe needs its own tool** (clear PC cannot share the PA66 holder tool, as section 3 had it), and **glass-filled PA66 wears aluminium** ([Fictiv](https://www.fictiv.com/articles/steel-vs-aluminum-for-injection-molds)), so M3 and M5 ask for steel. The cost model now carries the seven tools at **USD 30,000** from 500 heads (was 6 × USD 4,000). Published ranges behind the estimates: a machined aluminium mould EUR 500–5,000 ([Imprimakers](https://imprimakers.com/en/3d-printing-molds-casting/)), Protolabs aluminium from EUR 1,100 with 2,000 shots guaranteed ([Protolabs](https://www.protolabs.com/es-es/servicios/moldeo-por-inyeccion/)), small-part tooling up to USD 10,000 ([Xometry](https://www.xometry.com/resources/injection-molding/injection-molding-cost/)). Suppliers: **Socem** (Martingança, its prototype-mould page offers aluminium or steel moulds for small series), **MBB Mold** (Barcelona, aluminium moulds and its own moulding plant) and **Ineo** (Terrassa, bridge tooling); DRT, Erofio and Vangest in reserve; Protolabs as an online benchmark. The large Marinha Grande toolmakers (TJ Moldes, Iberomoldes, Simoldes, Planimolde) offer no small-series work on their sites.

**CAN-RFQ-007, motors, pulleys, belts and clamp** (`hardware/production/rfq/motors-pulleys-belts-clamp/`, made by `tools/production/drive_rfq.py`). Seven lines, each supplier quotes its own: R1/R2 the 38 and 48 mm steppers with an OEM option for leads cut to 80 mm with the JST PHR-4 crimped on, R3 the NTC bead glued on (D46), P1 the 20T pulley (bore 5 H7, two M4 set screws, TIR ≤ 0.03), P2 the 60T pulley as "drawing to follow" (D85), B1 the belt, C1 the Arca clamp (≤ 13 mm high, ≤ 75 g). Suppliers: StepperOnline and JKONGMOTOR (motors); JLCMC, RobotDigg and MISUMI Europe (pulleys); KeilriemenExpress and Rodavigo (belts); Sunwayfoto, Leofoto and Fotopro (clamp). What the research found:

- **The 200 mm belt is a North American length.** Gates' European 2MGT list goes from 194 to 202 mm ([Gates list, Rodavigo](https://rodavigo.net/datos/articulos/077/correa-sincrona-powergrip-gt3-5mgt-gates.pdf); [KeilriemenExpress](https://www.keilriemenexpress.de/zahnflachriemen-zahnriemen-shop/gates-zahnriemen-powergrip-gt3/zahnflachriemen-2m-gt3/zahnflachriemen-2m-gt3-9-mm.html), EUR 15.94 incl. VAT for 202 mm); 200-2MGT-09 is USD 9.39 at [Royal Supply](https://www.royalsupply.com/store/pc/Gates-200-2MGT-09-PowerGrip-GT3-Synchronous-Belt-9400-2100-4609p17211.htm). A 202 mm belt moves the motor 1.0 mm (centre distance 58.6 → 59.6 mm); the ST-207 slots allow ±3.0 mm. So it fits as drawn; the tuner target drops from about 290 to about 285 Hz. **Q109** below.
- **The DDC-60i is gone from Sunwayfoto's own store** ([screw-knob clamps](https://www.sunwayfoto.com/collections/screw-knob-clamp-type-1)); its DDC-60X is 75 g. Leofoto's LHC-60 (108.5 g) and Benro's QRC60 (15 mm high) do not fit. The RFQ asks for the DDC-60i as OEM, or an equal.
- **StepperOnline quotes above 100 pieces through a sales representative** against a blanket order with a 6-month forecast, shipped from Germany ([help centre](https://help.omc-stepperonline.com/hc/s/articles/can-stepperonline-provide-more-discounts)). The model's 100+ list prices are a ceiling.

### Questions, 8 Dec 2026 (fourteenth instalment)

| # | Question | Answer |
| --- | --- | --- |
| **Q109** → **D132** | **Belt length: allow a 202 mm Gates 2MGT belt (202-2MGT3-9, European stock) as well as D23's 200 mm (North American list only)?** **Recommended: yes.** The motor plate's slots take the 1.0 mm longer centre distance; nothing is redrawn; the tension check becomes about 285 Hz for 202 mm. P0/P1 can use either. The other way: keep 200 mm and import it from the US (customs, about USD 9.39 each), or redesign to 194 mm (would need the slots moved). | Pending; carried on as recommended (the RFQ asks for either) |
| **Q110** → **D133** | **Next while nothing arrives: write CAN-RFQ-008 CNC parts for the five drawn metal parts (ST-331, ST-302, ST-305 ×2, ST-301, ST-304 rev D) to JLCCNC, Xometry Europe and two Portuguese CNC shops, and CAN-RFQ-009 boards for ST-501 rev B (fab files done) with ST-520 and ST-602 at their P1 revisions, to JLCPCB and one EU assembler?** **Recommended: yes.** The metal parts are drawn to rev D with GD&T and STEP, so a CNC quote replaces the JLCCNC-class estimates now; the board quote fixes the boards' share of the landed cost. The cartridge housings join the CNC RFQ when the reducer drawings arrive. | Pending |

**Assembly line.** The pack's RTV bead (30 s) and window overlay (15 s), and the battery-door gasket ST-325 (30 s, missing since D128), are now in the line model (`tools/production/assembly_line.py`). Labour per head **3.31 / 2.54 / 2.29 h** at 100 / 500 / 1,000 (was 3.27 / 2.52 / 2.27); own pack EUR 53.94 / 36.72 / 32.91.

**Cost.** Landed per head with component sets **EUR 1,483 / 1,242 / 1,112** at 100 / 500 / 1,000 heads (was 1,482 / 1,231 / 1,106); housed units 1,776 / 1,493 / 1,322. The rise at 500 and 1,000 is the moulds (USD +6,000). Workbook recalculated, 0 errors. P2 pilot unchanged at EUR 17,900 (P2 heads use printed parts).

## The CNC-parts RFQ and the boards RFQ (8 Dec 2026, fifteenth instalment)

Still nothing ordered, measured or quoted, and no supplier reply. You approved Q109 and Q110 (D132, D133).

**D132, belt length.** Either Gates 2MGT 9 mm belt may be fitted: 200 mm (D23) or 202 mm (the European list). The 202 mm belt moves the motor 1.0 mm inside the ±3.0 mm slots of ST-207. The same 14 N then reads about 285 Hz on the tuner instead of about 290 Hz (span 58.3 mm instead of 57.2 mm; 286 and 291 Hz calculated). This is written into:
- the mechanical design (section "Belt tension") and the spec;
- the joints table, the P0 build guide, the line model and the line plan;
- the parts-list name and the P2 order plan.

P0/P1 keep the 200 mm belts of their order.

**CAN-RFQ-008, CNC parts** (`hardware/production/rfq/cnc-parts/`, made by `tools/production/cnc_rfq.py`). Five lines, six pieces per head, each with its rev D drawing (two sheets) and STEP in the zip:

| Line | Part | Per head | Material, process | Finish | Price to beat, EUR per piece at 100 / 500 / 1,000 |
| --- | --- | --- | --- | --- | --- |
| C1 | ST-331 wedge top plate | 1 | 6061-T6, 3-axis mill, four set-ups | bead-blast, clear anodise 10 µm | 16.38 / 11.61 / 10.01 |
| C2 | ST-302 wedge lower plate | 1 | 6061-T6, four set-ups | clear anodise; azimuth scale laser-marked | 16.38 / 11.61 / 10.01 |
| C3 | ST-305 latitude arc | 2 | 6061-T6, 2D profile from 6 mm plate | clear anodise; latitude scale laser-marked | 9.10 / 6.37 / 5.46 |
| C4 | ST-301 base plate | 1 | 6061-T6, two set-ups | hard anodise 25 µm | 13.65 / 9.55 / 8.19 |
| C5 | ST-304 hinge pin | 1 | 303, turned, centreless ground 8 h6 | passivated | 1.82 / 1.27 / 1.09 |

The request carries the set-ups and every tolerance frame of each drawing, and asks for a material certificate (EN 10204 3.1). It also asks for:
- **FA** first article: 5 parts per line, with a measured report;
- option **P**: pressing the dowels and the bushing;
- option **M**: a logo mark.

The cartridge housings ST-210/211 are listed as C6/C7 for later. Together the five lines are **EUR 66.43 / 46.78 / 40.22 per head** in the cost model now: that is what a quote has to beat. Suppliers:
- **JLCCNC** for C1–C4. It has no 303, no stainless passivation and no centreless grinding, and above 20 pieces it quotes by hand.
- **Xometry Europe** for all five lines, with CMM and first-article reports as options.
- **Techmatic** (Águeda): milling, Swiss turning, cylindrical grinding, hard anodise through partners.
- **Tecnisata** (Sintra).
- In reserve: Rodrimaq, SISMA and Micronorma; anodiser Caetano Coatings (Carregado).

No Portuguese firm found says on its site that it does type III hard anodising in-house.

**CAN-RFQ-009, boards** (`hardware/production/rfq/boards/`, made by `tools/production/boards_rfq.py`). Turnkey: bare board, parts, assembly, AOI and X-ray. The zip holds, per board, the Gerbers, BOM, placement file, schematic and STEP.

| Line | Board | Per head | Bare board | Parts | Price to beat, EUR per board |
| --- | --- | --- | --- | --- | --- |
| A1 | ST-501 rev B mainboard | 1 | 100 × 60 mm, 6 layers, via-in-pad, ENIG | 321, both sides | 53.41 / 46.35 / 43.97 |
| A2 | ST-520 rev A encoder board | 3 | Ø 30 mm, 2 layers | 9, both sides | 4.39 / 4.09 / 3.99 |
| A3 | ST-602 rev A battery board | 1 | 32 × 40 mm, 2 layers | 48, top | 5.50 / 4.50 / 4.29 |

Price to beat: **EUR 72.08 / 63.12 / 60.23 per head**, the board lines plus the chips the parts list prices apart. The request also:
- lists the 22 lines without an LCSC number (generic parts for the assembler to propose; named parts to buy or for us to consign);
- keeps the test points free for our jigs;
- leaves out programming and coating (we do both at S1, D113).

It asks for a buffer stock **X** of the four D90 chips (first 100 heads + 10 %, franchised channels only), and two options: **F** functional test on our jigs at 1,000 heads (D113) and **D** a serial 2D code (D119). Suppliers:
- **JLCPCB**: the P0/P1 house. Standard PCBA does six layers and both sides; consigned parts accepted since August 2026; function test and coating offered.
- **Exatronic** (Aveiro): a Portuguese EMS with 3D AOI, X-ray, ICT and functional test; it buys the components.
- In reserve: **HFA** (Águeda) and **AISLER** (Aachen).

**Finding: three scarce chips are out of stock.** On 8 Dec, TPS25751DREFR, MT6835GT-STD-R and RV-3028-C7 show **0 at LCSC and at DigiKey**:
- TPS25751DREFR: DigiKey expects 3,000 on 7 Oct 2027; TI.com is out of stock.
- MT6835GT-STD-R: 850 at LCSC on 24 Nov, now 0; DigiKey refuses backorders.
- RV-3028-C7: DigiKey expects 1,000 on 7 May 2027.

This touches P1 first (2, 5 and 2 pieces). The P0/P1 order plan now says so. **Q111** asks whether a broker may supply P1's few pieces if no franchised source has them.

**Cost.** No price changed. The cost model now notes which RFQ will replace each CNC and board estimate. Landed per head with component sets **EUR 1,483 / 1,242 / 1,112** at 100 / 500 / 1,000 heads; housed 1,776 / 1,493 / 1,322. Workbook recalculated, 0 errors. P2 pilot EUR 17,900.

### Questions, 8 Dec 2026 (fifteenth instalment)

| # | Question | Answer |
| --- | --- | --- |
| **Q111** | **P1 needs 2 TPS25751DREFR, 5 MT6835GT-STD-R and 2 RV-3028-C7, all at 0 stock at LCSC and DigiKey on 8 Dec. If no franchised source has them when you order P1, may these small quantities come from a broker, as an exception to D90 for P1 only, tested on arrival?** **Recommended:** first search every franchised source and the makers' own stores (next session); a broker only for P1 and only if that search finds nothing. | Approved 8 Dec 2026: **D134** |

## Scarce chips for the prototypes, and the clamp checked (8 Dec 2026, sixteenth instalment)

**D134** (Q111) lets a broker supply the prototypes' few scarce chips, but only if a search of every franchised source and the makers' stores finds none. Broker parts are checked on arrival and proven at bring-up. P2 and production keep D90.

**The search** (8 Dec 2026; full tables with sources in `hardware/bom/p1-scarce-chips.md`) found **no franchised stock of any of the three**:
- **TPS25751DREFR:** 0 at TI.com, DigiKey (3,000 due 7 Oct 2027), LCSC, JLCPCB and Arrow; not listed at TME or Farnell. Mouser's page could not be read: it had 78 on 1 Nov, and its 12,000 due 15 Jan 2027 is the earliest restock. Route: Bruno checks mouser.pt, buys or backorders 2. The newer TPS25751ADREFR fits the pads but moves liquid detection to GPIO0/2 and needs its own configuration image; it has no stock either. The S and AS variants are a different package.
- **MT6835GT-STD-R:** 0 at LCSC (it restocks now and then), DigiKey (no backorders), and not listed elsewhere. Every variant (STD, STD-R, M5F, A10K) is the same TSSOP-16 die with EEPROM presets that SPI can rewrite, but A10K is sold out too. Route: samples from MagnTek and Ineltek, an LCSC stock alert, then the broker Win Source (28,430 shown, USD 1.40–1.80, a low price to treat with care). **This one blocks P0**, because the cartridge board needs it; ST-520 can be ordered with U1 unfitted and the chip soldered by hand.
- **RV-3028-C7:** 0 at DigiKey (QA 30 Apr 2027, QC 7 May 2027), Mouser, LCSC and Dove. Route: Micro Crystal's free-sample form (5 pieces, from the maker). Not needed for P0 (D83).

Changed: the order plan lines ST-506, ST-513, ST-521 (`tools/order_plan.py`; prices unchanged), Phase 4 doc section 8.3, Phase 7 doc rows S1, S3 and the new S5 with order guide B2, and the bring-up companion, which gains "Chips bought from a broker": packing, marking photos, size, and the bring-up steps that prove each chip. P2 sources do not change: it buys through JLCPCB Global sourcing, D90.

**Destaco 603-M checked against its data sheet** (MC-SLA-7/8 and destaco.com, 8 Dec 2026). The plunger is **tapped M8 inside**, 25.4 mm deep, and the spindle is not supplied. The handle swings 190° and drops past the flange plane to lock open. **ST-930 rev C** follows:
- an M8 × 65 stud joins the plunger to the coupling ST-930-7: 18 mm in the plunger, nut in a hex pocket underneath, top nut over the PU washer;
- the upright is 92 mm high (was 100), with ±5 mm slots, so its top stays 9.2 mm below the clamp body's rear;
- a new frame check, *clamp reach*, passes: tip 32.5 mm above the coupling when closed, 17 mm needed.

The jig cost is unchanged (EUR 1,334). Destaco's STEP is behind a CAD tab that could not be read automatically, so check the handle's path in it before ordering.

**MISUMI pulley code:** MISUMI's code list, read from search-engine text, shows only **GPA20GT2090-A-H4/H5/H6** for 20 teeth: plain bore, no set-screw tap. GPA20GT2090-A-P5 is not listed. The CAN-RFQ-007 README now asks MISUMI for H5 with an M3 set-screw tap added.

Landed cost and P2 budget unchanged (EUR 1,483 / 1,242 / 1,112; P2 EUR 17,900). Nothing has run on hardware. Firmware and apps were not touched.

## Re-check, and four carried-over gaps closed (8 Dec 2026, seventeenth instalment)

Bruno, 8 Dec: nothing sent, ordered, arrived, measured or quoted yet; no supplier reply; 0.6.0 not installed. So this instalment re-checked the scarce chips and worked through the carried-over gaps.

**Scarce chips, same-day re-check** (LCSC's own product data, read directly): TPS25751DREFR C30169739, MT6835GT-STD-R C2932578, MT6835GT-A10K C2984637, RV-3028-C7 QC C3019759 and QA C3304278 all show **0**. C3304278 could be read for the first time. Mouser's TPS25751 page still cannot be read here. Search-engine copies of Mouser's own pages disagree (8,627 on mouser.com, 2,012 on mouser.ca with a date already past), so only Bruno's look at mouser.pt counts. Nothing changes in the routes. The broker step for the MT6835 now has a date: **22 Dec 2026**, two weeks after the search. Record: `hardware/bom/p1-scarce-chips.md`, section "Re-check"; order plan notes updated (prices and totals unchanged).

**ST-934 ground-pour sliver: fixed.** KiCad reported it at the zone's corner, but a width test of the front ground fill found the real place. The lower thermal spoke of R16's ground pad ended on a 0.09 mm strip of pour. That pad already reaches ground through its own track and via, so the spoke carried nothing. Now every SMD ground pad that has its own ground track joins the pour solidly (58 pads); the other pads keep their spokes. DRC: **0 errors, 0 warnings, 0 unconnected**, schematic parity 0; power paths still ≥ 0.8 mm. Gerbers, drill files, STEP and the KiCad renders regenerated. Placement and routes are unchanged.

**LM4040B30 stock** (ST-934 U6): 10 at LCSC on 8 Dec; two boards need two. Same-pad alternative: **LM4040C30IDCKR** (C701882, ±0.5 %, 10 in stock). The station's per-channel calibration (`station-cal.json`) takes out the extra 0.3 %. The P2 order guide (order F, step 8) now names it. LM4040QEEM3-3.0 is SOT-23 and would need a new footprint.

**ST-613 overlay price:** none found. No overlay maker publishes a price list; Maverick Label, Express Corp and MPC offer quote forms only. Labelprint24's public calculator offers PP, PE and PVC film but no polyester. The estimate stays (EUR 0.60 / 0.30 / 0.20 at 100 / 500 / 1,000), under 0.1 % of landed cost. The label printer quotes it with the box label (D112).

**P1 assembly model:** the +Y cell holder now faces the cells (turned 180° about Z), as in the production fit check. No overlaps with the cells, board or shells; the Phase 3 checks are unchanged.

**P2 order plan** rerun: it also takes in last instalment's ST-930 rev C stud and nuts (text only, EUR 15 as before). Landed cost and P2 budget unchanged (EUR 1,483 / 1,242 / 1,112; P2 EUR 17,900). Nothing has run on hardware; firmware and apps not touched.

## Weight study for the wedge set, and a second re-check (8 Dec 2026, eighteenth instalment)

Bruno, 8 Dec: nothing yet on any front (no look at mouser.pt, no sample requests, no RFQ sent, nothing ordered, no reply, 0.6.0 not installed). LCSC's product data read again the same day: all five scarce-chip codes still **0**, prices unchanged; ST-934's LM4040B30 and its alternative LM4040C30 still 10 each. The Win Source step for the MT6835 stays dated 22 Dec 2026.

**Weight study** (Q112, pending approval; full record `hardware/production/weight/README.md`, script `tools/production/weight_study.py`). The wedge set is built up part by part from the rev D drawings and the joint table:

![Head plus wedge for each option](img/08-weight-study.png)

1. **As booked:** 0.633 kg, so head + wedge 5.773 kg (D91: 5.75).
2. **Three bookkeeping errors, no part changes:** the wedge's coin screw ST-332 was counted twice (−14.0 g); the hinge pin was booked at 41 g, its drawing gives 31.3 g (−9.7 g); the stainless DIN 464 thumb screws were booked from a formula at 8–9 g, but Accu's catalogue gives 18.7 g (M5 × 25) and 16.7 g (M5 × 16) (+38.4 g with the M3). Corrected: **0.647 kg, head + wedge 5.787 kg**, 37 g over.
3. **Option A (recommended):** the two push screws ST-306 and two clamp knobs ST-308 become Ganter GN 421 knurled screws: black polyamide knob 19 mm across (DIN 464 M5: 20), stainless stud: GN 421-M5-25-NI and GN 421-M5-15-NI. ST-309 stays stainless. −48.8 g: wedge set **0.599 kg**, head + wedge **5.739 kg**, 11 g under. Same knob diameter, so the same hand torque and clamp force; the knob is 2.5 mm taller. At most +EUR 3.9 per head at JW Winco's list price (USD 1.96 / 1.47 at 500+). No drawing changes.
4. **Option B:** thinner ribs on ST-302, ST-331 and ST-301 (CAD: −2.4, −1.8, −2.1 g) and a titanium hinge pin (−14.0 g) leave it 17 g over, with less stiff plates. Not recommended.
5. **Option C:** restate D91 at 5.79 kg.

**Found on the way:** Accu, the P1 source of ST-306/308/309, marks its stainless DIN 464 range discontinued and out of stock. The P1 shopping list now names the GN 421 screws (marked pending Q112). The head alone (5.14 kg against 5.1) is untouched by this study: it waits for the CNC cartridge housings.

## Wedge knobs applied (D135) and a third re-check (8 Dec 2026, nineteenth instalment)

Bruno, 8 Dec: Q112 answered **A**; nothing sent, ordered, arrived, measured or quoted; the 0.6.0 Android and Windows builds are installed and "working perfectly, at least without a tracker" (not yet tried with a head, since none exists).

**D135 applied.** ST-306 ×2 are Ganter GN 421-M5-25-NI, ST-308 ×2 GN 421-M5-15-NI, in the parts list, cost model, P2 order plan and P1 shopping list. The joint table (`stcad/joints.py`) books catalogue masses for the knurled screws, the coin-screw joint no longer adds 14 g on top of the modelled ST-332, and `stcad/assembly.py` books the hinge pin at 31.3 g. The P1 mass check (rev C wedge parts) moved from 0.619 to **0.585 kg** for the wedge and from 6.846 to **6.812 kg** for head + wedge; the head alone (6.227 kg, P1 housed reducers) did not move, and every fit, motion and payload check still passes. With the rev D drawings and component-set reducers: wedge set **0.599 kg**, head + wedge **5.739 kg** (D91: 5.75). Phase 7 has a new P1 check, **P1-W1**: latitude clamped with payload P5 for an hour, no creep.

**Cost.** GN 421-NI at JW Winco's list price (USD 1.96, 1.47 from 500) instead of unquoted stainless estimates: landed **EUR 1,488 / 1,246 / 1,117** per head at 100 / 500 / 1,000 with component sets (was 1,483 / 1,242 / 1,112); housed 1,781 / 1,498 / 1,326. A volume quote for "GN 421-NI or equal" should bring it back down. P2 order plan **EUR 17,934** (was 17,900). Assembly time unchanged (a knob is a knob). The retail recommendation does not change: landed stays above EUR 800, so the recommendation stays "not set — wait for CAN-RFQ-001" (section "Recommended retail price").

**ST-309, P1 source (Q113 → D136, approved 8 Dec: M3 × 20 stainless).** No maker or shop stocks a **stainless** DIN 464 M3 × 25: Elesa+Ganter's stainless M3 stops at 20 mm (TME table), as do JW Winco's; Kipp K0140 and Blohm start at M4 in stainless; Halder stops at 16; McMaster at 16. M3 × 25 exists only in steel or as a special order. The tower's M3 tap is 12 mm deep and blind, so the thread travel is the same with a 20 mm screw. **Recommended:** DIN 464 M3 × 20 stainless A1, SAM Screws and more art. 4641320 (EUR 4.69 incl. VAT, in stock, ships to Portugal; [page](https://www.screwsandmore.de/1-stueck-raendelschraube-din-464-a1-m3x20/4641320)); production: Elesa+Ganter DIN464-M3-20-NI. Applied in the joint table, parts list and P1 shopping list.

**Scarce chips, third re-check.** LCSC product data read 11:25 UTC: TPS25751DREFR, MT6835GT-STD-R (and A10K), RV-3028-C7 QC and QA all **0**, prices unchanged; LM4040B30 and LM4040C30 10 each. The MT6835 broker step stays dated **22 Dec 2026**.

## P1 print plate and a fourth re-check (8 Dec 2026, twentieth instalment)

Bruno, 8 Dec: still nothing sent, ordered, arrived, measured or quoted; no look at mouser.pt, no sample requests, no LCSC stock alert, no Destaco STEP; working book Edition 13 approved as read.

**P1 print plate.** `hardware/fab/print-plates.csv` said the light pipe ST-611 stands 11.0 mm on the plate. That was the long pipe from before D59. The P1 part is the rev C printed PETG pipe (`build_light_pipe`): a 7.0 mm pipe, 0.8 mm finger nub and 0.2 mm boss, printed on its side, so **8.0 mm** tall. The rev D clear PC pipe (`build_light_pipe_prod`) is for moulding only (CAN-RFQ-006, M6) and does not go on the P1 plate. The file is regenerated; plate count, mass and print time do not change (6 plates, 727 g, 44.4 h).

**CNC order files.** Rebuilding `hardware/fab/` also showed that the ten CNC PDFs in `hardware/fab/cnc/` still had the title block from before D118. They now match the drawing set in `hardware/drawings/` page for page (same text, Turned style). No dimension, tolerance or revision changed.

**Scarce chips, fourth re-check.** LCSC product data read 12:36 UTC: TPS25751DREFR, MT6835GT-STD-R (and A10K), RV-3028-C7 QC and QA all **0**, prices unchanged; LM4040B30 and LM4040C30 10 each. The MT6835 broker step stays dated **22 Dec 2026**. The three "today" steps in `hardware/bom/p1-scarce-chips.md` (mouser.pt, Micro Crystal samples, MagnTek/Ineltek samples and the LCSC alert) are still open.

## Fifth re-check (8 Dec 2026, twenty-first instalment)

Bruno, 8 Dec: nothing yet on any front (no look at mouser.pt, no sample requests, no LCSC alert, no Destaco STEP, no RFQ sent, nothing ordered or measured, no reply); working book Edition 14 approved as read. LCSC product data read 12:46 UTC: all five scarce-chip codes still **0**, prices unchanged; LM4040B30 and LM4040C30 10 each. The MT6835 broker step stays dated **22 Dec 2026**. No design, cost or plan changed.
## Sixth re-check (8 Dec 2026, twenty-second instalment)

Bruno, 8 Dec: nothing yet on any front (no look at mouser.pt, no sample requests, no LCSC alert, no Destaco STEP, no RFQ sent, nothing ordered or measured, no reply); working book Edition 15 approved as read. LCSC product data read 14:11 UTC: all five scarce-chip codes still **0**, prices unchanged; LM4040B30 and LM4040C30 10 each. The MT6835 broker step stays dated **22 Dec 2026**. No design, cost or plan changed.

## Seventh re-check (8 Dec 2026, twenty-third instalment)

Bruno, 8 Dec: nothing yet on any front (no look at mouser.pt, no sample requests, no LCSC alert, no Destaco STEP, no RFQ sent, nothing ordered or measured, no reply); working book Edition 16 approved as read. LCSC product data read 14:31 UTC: all five scarce-chip codes still **0**, prices unchanged; LM4040B30 and LM4040C30 10 each. The MT6835 broker step stays dated **22 Dec 2026**. No design, cost or plan changed.

## Weight and spec budgets (estimate, pending CAD)

With component-set reducers the head alone comes to about 5.11 kg (5.14 kg after ST-313 rev D, see the stack-ups). That is within 10 g of 5.1 kg for the head, but 0.63 kg over D28's 5.1 kg with the wedge: hence Q71.

1. P1 (Phase 3 rev C): head alone 6.21 kg, wedge 0.62 kg, together 6.83 kg.
2. Q67, reducers 2.70 kg → 1.60 kg (spec 3.10): 6.21 − 1.10 = **5.11 kg** head alone; 5.11 + 0.62 = **5.73 kg** with the wedge.
3. Q68, cartridge housings in aluminium instead of printed (101 + 2 × 115 = 331 g today): plus or minus about 0.15 kg until the CAD is redrawn, because the component-set housing also replaces the reducer's own case.
4. Gap to D28 as written (5.1 kg with the wedge): 5.73 − 5.10 = 0.63 kg, which would need another redesign (thinner arm and shelf pockets, a lighter wedge).

**Budget checks for each proposed change.**

- Q67 keeps the same gear sizes and ratio, so torque margins (spec 3.3) and torsional stiffness do not change. The bought crossed-roller bearing must match the housed units' moment stiffness (spec 3.4: 6.4 × 10⁴ N·m/rad for size 17, 3.6 × 10⁴ for size 14). Otherwise the flexure term in the accuracy budget (0.59″ of the 2.19″ EQ total, spec 4.1) grows. This goes into the RFQ as a requirement.
- Q68 aluminium cartridge housings are stiffer than printed ones, so the stiffness and accuracy budgets can only improve. Moulded covers carry no load.
- Q69 sealed sockets and new gaskets change no power or accuracy figure.
- Q70 MAX-M10M-00B draws less power than the S version (u-blox: up to 9 mW less), so the power budget improves slightly.

## Tolerance stack-ups (deliverable 3)

The full report, with every contributor and its source, is `hardware/production/tolerances/stackups.md`; the script `tools/production/tolerance_stackups.py` reruns it from `params.py` (self-test 12/12). Three cases: **P1** as ordered (printed and MJF parts, CNC to ISO 2768-m), **PROD** with the D87/D88 processes but the Phase 3 geometry, and **FIX** with the changes approved on 24 Nov (D94–D99). Worst case (WC) adds every tolerance. RSS treats each tolerance as ±3σ of a normal spread. Lines marked *estimate* in the report have no published figure yet and wait for a supplier drawing or a P1 measurement.

**Method.** For a chain of contributors with nominal values nᵢ, signs sᵢ and tolerances ±tᵢ: nominal = Σ sᵢnᵢ; WC = nominal ± Σ tᵢ; RSS = nominal ± √(Σ tᵢ²). For radial offsets and angles the magnitudes add (WC = Σ tᵢ).

| Stack | Limit | P1 | Production, Phase 3 geometry | Production with D94–D99 |
| --- | --- | --- | --- | --- |
| Encoder gap, size 17 | ≥ 0.2 mm, no contact (datasheet 1.0–3.0) | 1.03 nominal; WC -0.49…2.55; RSS 0.45…1.61 | WC -0.19…2.25 | 1.50; WC 1.08…1.92: inside 1.0–3.0 |
| Encoder off-axis offset (DISP) | ≤ 0.3 mm | WC 1.61, RSS 0.59: **fail** | WC 1.18: **fail** | WC 0.32, RSS 0.11: pass (RSS) |
| Belt centre-distance range | covers belt tolerance and fitting | margin +2.15 / +0.34 mm | same | +2.55 / +0.74 mm |
| Pulley axial offset | ±0.5 mm | WC ±0.80: **fail**; RSS pass | WC ±0.65 | WC ±0.45: pass |
| Pulley angle | ≤ 0.25° | WC 0.86°: **fail** | WC 0.40°, RSS pass | WC 0.26° (just over), RSS 0.15°: pass on RSS |
| 60T pulley run-out | ≤ 0.03 mm TIR | 0.071: **fail** (EQ budget 2.19 → 2.22″, still < 3″) | same | 0.030: pass |
| Component-set concentricity (D87) | ≤ 0.015 mm (estimate) | – | two set-ups: **fail** | one set-up: WC 0.020, RSS 0.012 |
| V-ring azimuth VA-75 | fitted width 9.0 ± 1.2 | 6.7: **fail** | same | rev D: 9.0 (WC 8.3–9.7) |
| V-ring altitude VA-80 → VA-65 (D95) | 9.0 ± 1.2 → 7.0 ± 1.0 | rev C 2.5: **fail**; ST-312 rev D 7.0 (WC 6.85–7.15) | same | rev D: V-65A on a Ø65 seat ring of the arm, lip on the reducer face, 1 mm pocket (D104) |
| V-ring roll VA-65 | 7.0 ± 1.0 | 6.0 (WC 5.85–6.15) | same | kept; back support added |
| Wedge dowels | head drops on by hand | H7/m6 −0.012…+0.008 mm: **fail** | same | 4 E7 hole + slot: 0.008–0.028 mm |
| Clamp seat (D20) | 45 ± 0.5 mm | pass | pass | pass |
| OLED in the bezel window | margin ≥ 0 | pass; edge rows hide past 18° (WC 4.6°) | pass | chamfer (D99): 39° (WC 18°) |
| USB-C in the bezel opening | margin ≥ 0 | WC -0.22 mm: may touch; RSS pass | same | sealed socket (D89) replaces it |
| Housing seals | squeeze 15–30 % | 1 mm flat gasket on MJF: cannot take the 0.9 mm face error | 2.5 mm cord on MJF: 8.1–37.0 % | 3.0 mm cord, 2.27 ± 0.08 groove: 16.1–28.9 % (D98's text said 2.15: corrected 8 Dec) |

**What the stack-ups found, in order of importance.**

1. **V-ring fitted widths (Phase 3 error, affects P1).** A V-ring only seals at its catalogue fitted width B1 (VA-75 and VA-80: 9.0 ± 1.2 mm; VA-65: 7.0 ± 1.0 mm). The Phase 3 geometry gives 6.7 mm on azimuth, 2.5 mm on altitude and 6.0 mm on roll. ST-303 rev D moves the azimuth shoulder down 2.3 mm (D94). On roll a 1 mm recess would put the seal into the clamp's overhang (the clamp end sits on the shelf face), so 6.0 stays: inside the window at nominal, 0.15 mm under at worst case. Rev D adds the back support the seal was missing (support diameter ≥ d1 + 0.5c = 67.5 mm). The altitude joint needs a smaller seal on a smaller arm seat, with its lip on the reducer's fixed face inside the tower's Ø84 opening, 6.0 mm away (D95). **Chosen 6 Dec, approved as D104:** a V-ring type A **V-65A** (shaft 63–68, d 58, c 5.0, A 5.5, B 9.0, fitted width B1 7.0 ± 1.0, counterface needed to d1 + 15 = Ø80; Trelleborg/Forsheda table XL, the same values on the Simply Bearings VA65 listing), the same seal as roll ST-219. It sits on a Ø65 h11 seat ring machined on the arm hub (bore Ø62.4, 0.2 mm air over the Ø62 output flange, which turns with the arm), its back face in a 1.0 mm pocket (R32.5–R38.5) in the arm face, so the fitted width to the reducer's front face is 6.0 + 1.0 = **7.0 mm (worst case 6.85–7.15)**. The lip runs at about Ø65–Ø80 on the fixed Ø62–Ø84 face, 2 mm inside the tower opening. The tower is not changed: its pad stays as a 2.5 mm labyrinth in front of the seal. The reducer face's flatness and finish are asked in the reducer RFQ (CAN-RFQ-001). ST-312 becomes rev D; about 8 g lighter.
2. **Wedge dowels (affects P1).** H7 holes on m6 dowels give −0.012…+0.008 mm, and two round holes must also take the ±0.3 mm pin-spacing tolerance of ISO 2768-m. Rev D has one 4 E7 round hole and one 4 E7 × 6 radial slot: 0.008–0.028 mm clearance, ≤ 175″ yaw play. Yaw on the wedge is harmless: the encoder and the pointing model take it.
3. **Encoder gap.** With the typical package height (A = A1 + A2 = 1.00 mm) the P1 gap is 1.03 mm nominal, not the 0.81 mm of D48, which used the 1.20 mm maximum. The worst case still reaches contact (−0.49 mm). The main terms are the board thickness (±0.16, because the board is located by its top face), the 80 mm tube length at ISO 2768-m (±0.3) and the printed carrier. RSS gives 0.45–1.61 mm, about 10 ppm below 0.2 mm, so P1 is fine on a bench check, as D48 planned. In production the board sits chip-side down on three pads in the CNC housing, located by two pins (D96): 1.50 mm, worst case 1.08–1.92.
4. **Encoder off-axis offset.** The datasheet allows 0.3 mm, for a 10 mm magnet; ours is 6 mm. P1 reaches 1.61 mm worst case: the carrier floats on its screws and the tube flange has up to 0.3 mm of play. Most of the resulting error is first-harmonic and the per-unit `cal.encoder` map removes it, but the production fix (pins, 28 h7/H7 flange) brings it to 0.32 mm worst case and 0.11 mm RSS.
5. **Belt and pulleys.** The adjustment range is enough in every case. P1's printed housing can misalign the pulleys (0.86° worst case against 0.25°); the CNC housings pass on RSS. The 60T pulley on an H7/g6 bore runs out up to 0.071 mm against the spec's 0.03; that only moves the EQ budget from 2.19″ to 2.22″, but a light press (D97) meets the spec.
6. **Seals.** A 1 mm flat gasket has about 0.15 mm of useful compression; MJF faces can differ by 0.9 mm over 150 mm, so low spots leak. A 3.0 mm cord in a 2.27 ± 0.08 mm groove with hard stops stays at 15–30 % squeeze in moulded parts (D98; its text said 2.15, which reaches 32.8 % at worst case: corrected 8 Dec). It needs a local flange about 6 mm wide around each joint; that goes into the moulding revisions.

**Budget checks.** No change touches the torque, power or stiffness budgets. Accuracy: D97 brings the belt term back to 0.20″ (EQ total 2.18″). Weight: ST-313 rev D is 28 g heavier (149 → 177 g), so the D87 estimate goes from 5.11 to about **5.14 kg** for the head alone, 0.04 kg over D91. The CNC-housing redesign (deliverable 2) must find that back. **Customer-handled parts (D13):** none of D94–D99 changes how the customer swaps the pack, a cartridge or the covers; with D98 the cord stays in its groove when a cover comes off.

## Numbers pending P1

Twenty numbers in this phase wait on Phase 7. Each row says which measurement or order fills it and what it changes here.

| # | Number waiting | Filled by | What it sets in Phase 8 |
| --- | --- | --- | --- |
| 1 | Reducer periodic error and repeatability | P0 M3 (T2) | Reducer RFQ acceptance limit; Q67 decision at the P2 gate |
| 2 | Backlash and lost motion | P0 M4 (T1) | Reducer acceptance limit; end-of-line lost-motion check |
| 3 | Encoder noise at the 0.8 mm gap | P0 M1 (D48) | Whether the production carriers move the encoder board |
| 4 | Encoder linearity | P0 M2 | Magnet and tube tolerances in the stack-up (S1/S2 estimates) |
| 5 | Encoder map residual | P0 M5 | End-of-line calibration pass limit |
| 6 | PEC residual | P0 M6 (T3) | End-of-line PEC baseline limit |
| 7 | Slew current and StallGuard, warm and at −20 °C | P0 M7 (T6) | End-of-line current and StallGuard thresholds; motor on altitude and roll |
| 8 | Motor and driver temperatures | P0 M8 | Cover material near the motors |
| 9 | Power per mode | P0 M9 (T9) | End-of-line current limits; pack test limits |
| 10 | Runtime on the pack | P1 (T9) | Pack spec for the assembler |
| 11 | Stiffness and settling | P1 (T7) | Housing material and wall thickness (Q68) |
| 12 | Tracking RMS, EQ and alt-az | P1 (T4) | Short tracking test limit at end of line |
| 13 | Go-to accuracy | P1 (T5) | Pointing check, if one is added to the end-of-line test |
| 14 | Power-off holding | P1 (T8) | Bumper and park settings |
| 15 | Internal temperature at 40 °C | P1 (T10) | Moulded cover material |
| 16 | Assembly time per step | P1 build | Labour cost per head and the station plan |
| 17 | Real CNC, MJF and board prices | P0 and P1 orders | Calibrates every estimate in the cost model |
| 18 | Laifual input-side drawing | Laifual reply (D85) | ST-205 and the cartridge housings in the CAD revision |
| 19 | Raw periodic error per axis and what PEC gains with the encoder loop on | P0 M6 (T3), P1 (T4) | PEC run-in limits `pec.pp` ≤ 60″ and `pec.noise_rms` ≤ 8″; whether the run-in stays 30 min |
| 20 | Balance reading per N·m of altitude unbalance (StallGuard and current through 300:1) | P1, payload dummy ST-904/905 at −30, 0 and +30 mm | Loaded sample check limit `balance.shift` ≥ 0.030 (D111); whether the customer's 8 % "balanced" threshold sits near 1.4 N·m as estimated |

IPX4 (T12) is a P2 test by plan, so it is not on this list.

## State of the deliverables, and next steps

The repo is attached and the CAD generator runs here (build123d 0.13, Phase 3 checks reproduced), so nothing is blocked on access any more. Phase 7's orders still come first: Phase 8 must not hold them up.

| Deliverable (brief) | State | Waiting on |
| --- | --- | --- |
| 1 Process per part | Done (section 3, D88) | — |
| 2 DFM revisions, STEP, A4 drawings with GD&T | Every part that does not touch the reducers done (8 Dec, D122–D130): ST-331, ST-302, ST-305, ST-301 (CNC); ST-304 (turned); ST-319, ST-315 rev E, ST-317, ST-318, pack ST-605, ST-612, ST-606, ST-611 (moulded); ST-325, ST-327, ST-610, ST-613 (die-cut); index in `hardware/production/drawings/README.md`. No handle (D124) | The cartridge parts, ST-217, and the body and tower revisions wait on the reducer drawings (D87) and Laifual (D85) |
| 3 Tolerance stack-ups | Done (section "Tolerance stack-ups", D93–D99); altitude seal row added 6 Dec (D95, V-65A, 7.0 mm, pass); rerun when the reducer drawings arrive | Reducer drawings |
| 4 Production board revisions | Sourcing plan done (D90). Sealed USB-C done (D105): ST-501 rev B routed and checked (ERC, DRC 0/0, power paths), approved 7 Dec, fab files made; ST-315 rev D drawn. Board test and programming jigs ST-930–934 done (7 Dec, EUR 1,235; D113); station app Board test page; ST-934 rev A routed and checked with fab files, its Pico firmware and the Windows station driver (7 Dec, ninth instalment); ST-934 silkscreen cleared and the ST-930 press frame drawn (8 Dec, EUR 1,334 for all jigs); ST-934 DRC without warnings (8 Dec, seventeenth instalment) | JLCCNC/JLCPCB quotes for the jigs; run ST-934 and the station on real boards (P1) |
| 5 Reducer and bought-part quotes | Prices found; reducer RFQ CAN-RFQ-001 ready to send (PDF + Excel form, 6 Dec) | Bruno sends it; suppliers' replies |
| 6 RFQ folders and quote guides | Reducers CAN-RFQ-001, equipment CAN-RFQ-002, packs CAN-RFQ-003, foam inserts CAN-RFQ-004, die-cut gaskets CAN-RFQ-005, moulded parts CAN-RFQ-006, drive parts CAN-RFQ-007, CNC parts CAN-RFQ-008 and boards CAN-RFQ-009 written and ready to send; MJF parts and the cartridge housings wait for their revisions | CAD revisions for the made parts |
| 7 Tooling and fixtures (ST-9xx) | Assembly and test fixtures done (7 Dec): ST-901–905, 911–913, 921 in build123d, cut from the product CAD and fit-checked; drawings, STEP, STL; ST-922 specified. Moulds are priced in the cost model, drawn with deliverable 2 | CNC housing drawing (ST-901/902 pockets); JLCCNC quote |
| 8 Assembly line, end-of-line test, factory-test firmware | Done on paper and in the simulator (7 Dec): line plan rev B, factory-test mode with the PEC run-in and the loaded check (D111), station app, equipment RFQ, board tests at S1 | P1 build times; 18 limits pending P1 |
| 9 Pack production | Build plan for our own line (D109) and RFQ CAN-RFQ-003 written (7 Dec) | Quotes at the 500-head order |
| 10 Packaging | Done (7 Dec): box, eight-layer foam insert (DXF, STEP), cushion check, box artwork, quick-start card (PDF), box label, printed from the station app at S6; pack in the head (D114); foam RFQ CAN-RFQ-004 ready | Foam quotes and cushion curve; corrugator quote for a printed box (500 heads) |
| 11 Production parts list and retail price | Done on list prices (6 Dec): Excel model + CSV, two reducer cases, retail at 2.0/2.5/3.5×, market rechecked; recommended price waits for CAN-RFQ-001 | Quotes (Q84 approved: D107) |
| 12 P2 pilot plan | Draft rev C (7 Dec): batch (D115), line order, gates G0–G2, test matrix, what P2 measures, order quantities, test kit priced, budget EUR 17,900 (rev E, gaskets as die-cut parts); **order plan** (203 lines, 23 orders A–W) and **order guides** per supplier (PDF) | P1 report (everything marked ◆ P1) and the quotes: quoted prices into the plan at G0 |
| 13 Phase 8 report | This doc, seventeenth instalment | All of the above |

**For you, in this order:**

- [x] Fix GitHub access (done 24 Nov).
- [x] Answer Q67–Q72 (approved 24 Nov: D87–D92).
- [x] Answer Q73–Q76 (approved 24 Nov: D93–D99).
- [ ] Carry on with the Phase 7 wave-1 orders: TPS25751DREFR first (0 in stock everywhere on 6 Dec: buy the day any franchised stock appears), then the Laifual quote. ST-303 for P0 goes in as drawn (D93); for P1 order `hardware/fab/cnc/ST-303.step` + `.pdf` rev D and ST-313 rev D.
- [x] Answer Q82–Q84 (approved 6 Dec: D105–D107).
- [x] Approve the routed production board (approved 7 Dec; fab files in `hardware/electronics/fab/st-501-prod/`).
- [x] Answer Q85–Q87 (approved 7 Dec, D108–D110).
- [x] Answer Q88–Q89 (approved 7 Dec, D111–D112).
- [x] Answer Q90–Q94 (approved 7 Dec, D113–D117).
- [x] Answer Q95–Q96 (board serials; T10/T11 test gear with the P1 order): approved 7 Dec 2026, D119–D120.
- [x] Answer Q98 (working book as built): approved 7 Dec 2026, D121.
- [x] Answer Q99 (deliverable 2 before the reducer reply): approved 8 Dec 2026, D122.
- [x] Look at the ST-331 rev D drawing: the form reads right (8 Dec); the other parts follow it.
- [x] Answer Q100 (Destaco 603-M straight-line clamp for the ST-930 frame): approved 8 Dec 2026, D123.
- [x] Look at the ST-934 board picture: approved as drawn (7 Dec).
- [x] Answer Q101–Q104 (handle, top cover seal, bezel seal, door seal): approved 8 Dec 2026, D124–D127.
- [x] Answer Q105 (door sealed like the bezel): approved 8 Dec 2026, D128.
- [x] Look at the six production drawings of the twelfth instalment: fine as read (8 Dec).
- [x] Answer Q106–Q108 (pack foam seal, light-pipe overlay, the next two RFQs): approved 8 Dec 2026, D129–D131.
- [x] Look at the ten production drawings of the thirteenth instalment: fine as read (8 Dec).
- [x] Answer Q109–Q110 (202 mm belt; CNC-parts and boards RFQs): approved 8 Dec 2026, D132–D133.
- [x] Answer Q111 (a broker for the prototypes' few scarce chips, only if no franchised source has them): approved 8 Dec 2026, D134.
- [ ] Scarce chips (steps in `hardware/bom/p1-scarce-chips.md`, last section): check mouser.pt for TPS25751DREFR and buy or backorder 2; ask Micro Crystal for 5 RV-3028-C7 samples; ask MagnTek and Ineltek for 5 MT6835GT-STD-R samples and set an LCSC stock alert. The MT6835 blocks P0.
- [ ] Open Destaco's 603-M product page, **CAD** tab, download the STEP and send it to me (the handle's path past the ST-930 upright).
- [ ] Send the CNC-parts RFQ CAN-RFQ-008 (`hardware/production/rfq/cnc-parts/`, steps in its README) and the boards RFQ CAN-RFQ-009 (`hardware/production/rfq/boards/`, steps in its README).
- [ ] Send the moulding RFQ CAN-RFQ-006 (`hardware/production/rfq/moulded-parts/`, steps in its README) to Socem, MBB Mold and Ineo.
- [ ] Send the drive-parts RFQ CAN-RFQ-007 (`hardware/production/rfq/motors-pulleys-belts-clamp/`, steps in its README): motors to StepperOnline and JKONGMOTOR, pulleys to JLCMC, RobotDigg and MISUMI, belts to KeilriemenExpress and Rodavigo, clamp to Sunwayfoto, Leofoto and Fotopro.
- [ ] Send the gasket RFQ CAN-RFQ-005 (`hardware/production/rfq/gaskets/`, steps in its README) to Stokvis Celix, Marian Europe and Dr. Dietrich Müller.
- [ ] Send the foam RFQ CAN-RFQ-004 (`hardware/production/rfq/foam/`, steps in its README) to Epoli, Polyformes and GWP Protective.
- [ ] Send the equipment RFQ CAN-RFQ-002 (`hardware/production/rfq/equipment/`, steps in its README) to Bechtle Portugal, Bürklin, RS and keenlab. The pack RFQ CAN-RFQ-003 can wait for the 500-head order.
- [ ] Send the reducer RFQ CAN-RFQ-001 (`hardware/production/rfq/reducers/`: PDF + Excel form + message; steps in its README) to Laifual and the other five makers.

**For me (repo attached 24 Nov):** work on branches from `main`; brief already in `docs/prompts/phase-8-prompt.md`; progress in `hardware/production/PROGRESS.md`; RFQ folders made; tolerance stack-ups done (D93–D99); altitude seal done (D104, 6 Dec); sealed USB-C proposal and production cost model done (6 Dec); D105–D107 applied and deliverable 8 part 1 done (6 Dec, night); ST-501 rev B fab files made and Q85–Q87 approved (7 Dec, D108–D110); next deliverable 8 part 2 and the CAD revisions as the reducer drawings arrive. Sixth instalment (7 Dec): station app, PEC run-in, equipment RFQ CAN-RFQ-002, pack build plan and CAN-RFQ-003, fixtures ST-9xx (deliverable 7); next: `docs/prompts/phase-8-continue-6-prompt.md`. Seventh instalment (7 Dec): loaded sample check (D111), board jigs ST-930–934 (deliverable 4), packaging (deliverable 10), P2 pilot plan draft (deliverable 12); next: `docs/prompts/phase-8-continue-7-prompt.md`. Eighth instalment (7 Dec): D113–D117, Board test and Box label pages, foam RFQ CAN-RFQ-004, P2 test kit, pilot plan rev B; next: `docs/prompts/phase-8-continue-8-prompt.md`. Ninth instalment (7 Dec): D119–D121, ST-934 board, firmware and station driver; next: `docs/prompts/phase-8-continue-10-prompt.md`.

## Sources

Pages read on 6 Dec 2026 (fourth instalment). USD 1 = EUR 0.926, GBP 1 = EUR 1.199 ([ECB, 4 Dec](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml)).

- Sealed USB-C: [GCT USB4725-03-C drawing](https://www1.futureelectronics.com/doc/GCT/USB4725-03-C.pdf); [GCT USB4725 spec](https://farnell.com/datasheets/4420893.pdf); [DigiKey USB4725-03-C](https://www.digikey.ie/en/products/detail/gct/USB4725-03-C/25576397); [DigiKey USBTJ-04](https://www.digikey.ie/en/products/detail/gct/USBTJ-04/16669071); [Amphenol LTW UC-00PFFT-QF7001](https://www.amphenolltw.com/upload/prod_files/USB/2D/UC-00PFFT-QF7001.pdf); [Kycon KUSBV67X](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8932/KUSBV67X-SMT-CS-24-BTR.pdf); [Stewart IP-rated USB-C](https://www.cinch.com/media/datasheets/products/ethernet-usb/ds-STW-ip-rated-usb-type-c-connector-series.pdf); [Same Sky UJ20-C-V-G-SMT-18B-P16-TR-X7](https://www.sameskydevices.com/product/resource/uj20-c-v-g-smt-18b-p16-tr-x7.pdf); [SHOU HAN LCSC C3020055](https://www.lcsc.com/product-detail/C3020055.html); [G-Switch GT-USB-7051A](https://www.lcsc.com/datasheet/C2843970.pdf)
- Chips (LCSC product API, 6 Dec): C2913202, C41378174, C2150710, C465949, C2862876, C30169739, C2864583, C5219223, C3032935, C3019759, C5267399, C404329, C318884, C2932578, C2845123, C414622, C2843970 (`https://www.lcsc.com/product-detail/<number>.html`); [TI TPS25752ASRSMR](https://www.ti.com/product/TPS25752A/part-details/TPS25752ASRSMR); [DigiKey TPS25751DREFR](https://www.digikey.pt/en/products/detail/texas-instruments/TPS25751DREFR/23028775); [DigiKey MAX-M10S-00B](https://www.digikey.pt/en/products/detail/u-blox/MAX-M10S-00B/15712906); [DigiKey ITV4030L0815NR](https://www.digikey.pt/en/products/detail/littelfuse-inc/ITV4030L0815NR/11618306)
- Mechanics: [StepperOnline 17HE15-1504S](https://www.omc-stepperonline.com/e-series-nema-17-bipolar-42ncm-59-49oz-in-1-5a-42x42x38mm-4-wires-w-1m-cable-connector-17he15-1504s); [17HS19-2004S1](https://www.omc-stepperonline.com/nema-17-bipolar-59ncm-84oz-in-2a-42x48mm-4-wires-w-1m-cable-connector-17hs19-2004s1); [AIFit Lab Laifual LHT-III](https://aifitlab.com/products/laifual-lht-%E2%85%B2-series-reducer); [Homwing component set](https://homwing.en.made-in-china.com/product/OwotUKFbfEGu/China-Harmonic-Drive-Reducer-Component.html); [Fenghua CSD-17-100](https://3fgearbox.en.made-in-china.com/product/SaJRiqKdLjWo/China-CSD-17-100-2UH-High-Precision-Harmonic-Gear-Reducer-Drive-Servo-Motor.html); [Yogie RB4010](https://yogieindustry.en.made-in-china.com/product/AtkpcGiHvQhO/China-P5-P4-P2-Rb4010-Crossed-Roller-Bearing-Factory-Price-Bearing.html); [JLC3DP MJF price](https://jlc3dp.com/blog/drastic-material-price-cuts-and-adjusted-post-processing-service-fees); [thebatteryshop.eu P50B](https://thebatteryshop.eu/Molicel-INR21700-P50B-Li-Ion-battery-cell); [Sunwayfoto clamps](https://sunwayfoto.com/collections/qr-clamps); [Gates 200-2MGT-09](https://www.zoro.com/gates-timing-belt-200-2mgt-09-200-2mgt-09/i/G916211795/); [YC Gear GT2 20T](https://ycgear.en.made-in-china.com/product/LslEtmQjOgkv/China-20-Teeth-5mm-Bore-Gt2-Timing-Belt-Pulley-Aluminum-Synchronous-Pulley.html); [Simply Bearings VA65 FKM](https://simplybearings.co.uk/shop/p515245/VA65-FKM-Rubber-V-Ring-For-Shafts-63-68mm/product_info.html); [VA75 FKM](https://simplybearings.co.uk/shop/p515247/VA75-FKM-Rubber-V-Ring-For-Shafts-73-78mm/product_info.html); [TCC OLED 1.3"](https://tcclcd.en.made-in-china.com/product/RSjxoIAhXsrD/China-4-Pin-128X64-White-OLED-Module-Sh1106-Driver-1-3-Inch-Graphic-LCD-Display.html)
- Market: as linked in the market table above.

Earlier instalments:

Pages read on 24 Nov 2026. USD converted at the spec's USD 1 = EUR 0.91. Project inputs: spec rev C (sections 3, 4, 8, 9), Phase 3 rev C (parts and masses), Phase 4 (cost model), Phase 7 (order state and findings), decisions log D1–D92.

- Market: [Benro Polaris Astro, Newegg/Adorama](https://www.newegg.com/p/0FY-002Z-003T1); [Park Cameras](https://www.parkcameras.com/shop/benro-polaris-astro-3-axis-head_6375994k); [ZWO AM3N, ZWO US store](https://us.zwoastro.com/products/am3n-harmonic-equatorial-mount); [ZWO AM3N, astroshop.eu](https://www.astroshop.eu/p,87038); [Asterra Z+](https://www.theasterra.com/products/asterra-z-plus)
- Reducers: [Laifual LSS tiers](https://www.alibaba.com/product-detail/High-precision-Laifual-Harmonic-reducer-for_62499927002.html); [Laifual store](https://zjlaifual.en.alibaba.com/); [Laifual LSG](https://www.alibaba.com/product-detail/Laifual-high-torque-LSG-series-harmonic_62022131184.html); [Goldgun](https://www.alibaba.com/product-detail/LFS-Harmonic-Motor-Drive-Gearbox-High_1600968013163.html?s=p); [Leaderdrive LHS-17 surplus](https://www.ebay.com/itm/204610445897); [Honpine LHSG-RDP](https://www.directindustry.com/prod/suzhou-honpine-precision-industry-co-ltd/product-4614476-2802388.html); [KOFON KC-MC](https://www.directindustry.com/prod/kofon-motion-group/product-181579-2483233.html); [Hansheng CSF-17-I](https://www.directindustry.com/prod/hansheng-automation-dongguan-co-ltd/product-4605437-2740892.html)
- Chips: [LCSC TPS25751DREFR C30169739](https://www.lcsc.com/product-detail/C30169739.html); [TI TPS25751DREFR](https://www.ti.com/product/TPS25751/part-details/TPS25751DREFR); [DigiKey TPS25751DREFR](https://www.digikey.co.uk/en/products/detail/texas-instruments/TPS25751DREFR/23028775); [SnapMagic stock table](https://www.snapeda.com/parts/TPS25751DREFR/Texas%20Instruments/view-part/); [TI FAQ, TPS25750 to TPS25751](https://e2e.ti.com/f/1/t/1346998); [DigiKey MAX-M10S-00B](https://www.digikey.ca/en/products/detail/u-blox/MAX-M10S-00B/15712909); [DigiKey MAX-M10 series](https://www.digikey.com/en/product-highlight/u/u-blox/max-m10-series); [Future Electronics MAX-M10S-00B](https://www.futureelectronics.com/p/semiconductors--wireless-rf--rf-modules-solutions--gps/max-m10s-00b-u-blox-8161892); [JLCPCB RV-3028-C7 C3019759](https://jlcpcb.com/partdetail/C3019759); [DigiKey RV-3028-C7 QC](https://www.digikey.com/en/products/detail/micro-crystal-ag/RV-3028-C7-32-768KHZ-1PPM-TA-QC/10431070); [DigiKey RV-3028-C7 QA](https://www.digikey.ca/en/products/detail/micro-crystal-ag/RV-3028-C7-32-768KHZ-1PPM-TA-QA/10499248)
- Cells and packs: [NKON P50B](https://www.nkon.nl/novat/rechargeable/molicel-inr21700-p50b-5000mah-50a.html); [18650 Battery Store P50B](https://www.18650batterystore.com/products/molicel-21700-p50b-5000mah-50a-battery?qv=B71cH3x1S); [CM Batteries 2S2P pack](https://cmbatteries.com/?p=21097); [Shenzhen First Power](https://ejfirstpower.en.alibaba.com/videoshow.html?d_type=cv); [Aceon pack assembly](https://www.aceongroup.com/custom-battery-packs/battery-pack-manufacturing/battery-pack-assembly/)
- Moulding cost bands: [LANPDT, low-volume moulding](https://lanpdt.com/low-volume-injection-molding-cost/); [enclosure tooling range](https://dev.to/china-sourcing-agents/injection-mold-tooling-costs-for-electronics-enclosures-16dl)
- Tolerance stack-ups: [MT6835 datasheet rev 1.3](https://cdn.promelec.ru/upload/items/2026/01/26/magntek~mt6835gt-std.pdf) (air gap, DISP, TSSOP-16 heights); [Protolabs Network standards, ISO 2768](https://hubs.com/manufacturing-standards); [Protolabs precision machining](https://www.protolabs.com/en-gb/resources/design-tips/fine-tuning-tolerances-for-cnc-machined-parts/); [JLC3DP capabilities (MJF)](https://jlc3dp.com/capabilities/3d-printing-service); [JLC3DP FDM/MJF accuracy](https://jlc3dp.com/blog/mjf-vs-fdm); [Protolabs moulding tolerances](https://www.protolabs.com/resources/blog/understanding-injection-molding-tolerances/); [JLCPCB thickness tolerance](https://jlcpcb.com/capabilities/Capabilities); [Hennlich V-ring tables](https://shop.hennlich.at/media/0a/3e/fc/1730191856/V-Ringe_2017.pdf_6720a1f084df1.pdf); [NAK VA80](https://simplybearings.co.uk/shop/p20725228/NAK-VA80-FKM-Rubber-V-Ring-Seal-For-Shafts-78-83mm/product_info.html); [V-ring installation guide (support diameter)](https://www.seals-shop.com/content/medias/installation_guides/en/IG_V%20Rings_EN.pdf); [Marco O-ring gland guide](https://www.marcorubber.com/assets/site/userAssets/file/O-Ring_Gland_General_Design_Considerations02.pdf); [Global O-Ring on Parker ORD 5700](https://www.globaloring.com/blog/o-ring-groove-design-calculator-engineering-the-right-gland-geometry-the-first-time/); [Fenner belt alignment](https://issuu.com/eriksuk/docs/fenner_ddmm_synchronous_belts/s/14967538); [Pfeifer belt misalignment](https://www.pfeiferindustries.com/information.php?info_id=51); [DisplayModule DM-OLED13-637](https://cdn.shopify.com/s/files/1/0264/7629/files/DM-OLED13-637_Datasheet.pdf); [Tailor Pixels TOJMD013C](https://pdf.directindustry.com/pdf/tailor-pixels-technology-co-ltd/product-specification-model-tojmd013c-13-oled-arduino-display-module-128-64/245050-1023033.html). Read 24 Nov 2026.
