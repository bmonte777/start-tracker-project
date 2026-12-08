# Canopus — P2 pilot build plan (draft, rev C)

Deliverable 12 of Phase 8, draft rev C, 7 Dec 2026 (rev A the same day; rev B: Q90–Q94 approved as D113–D117, the P2 test kit priced, field shipping added; rev C, ninth Claude Code session: the order plan and the order guides per supplier, and the chips for the spare boards added). **Nothing in this plan can be ordered before the P1 report.** Every item that waits on it is marked **◆ P1**. The plan sets the batch, the build and test order on the line, the gates, and what P2 must measure. The order plan (`p2-order-plan.csv` / `.xlsx`) and the order guides per supplier (`p2-order-guides.pdf`) are written; the quoted prices go into them once the P1 report and the quotes are in.

Files in this folder:

| File | What it is |
| --- | --- |
| `README.md` | This plan |
| `p2-order-quantities.csv` | Every production part (component-set case, D87) with its quantity for the pilot, the 100-head price as a floor and a small-lot estimate |
| `p2-test-kit.csv` | The test equipment P2 needs beyond the P0/P1 kit and the line equipment, with prices and sources |
| `p2-tests.csv` | Every test of the pilot: on which heads, how, the pass mark, and whether it waits on P1 |
| `p2-pilot.json` | Batch, budget and schedule (written by `tools/production/p2_pilot.py`, self-tested) |
| `p2-order-plan.csv`, `.xlsx`, `.json` | **Order plan:** every thing to buy for P2 (203 lines) in 23 supplier orders A–W, with quantity, price, price basis, lead time and the **◆ P1** reason where the price rests on a P1 result (written by `tools/production/p2_order_plan.py`, self-tested against this budget) |
| `p2-order-guides.pdf` (+ `.md`, `.html`) | **Order guides:** point-and-click steps for each supplier order, the files to download, what to check before paying |

## 1. Summary

| | Value |
| --- | --- |
| Batch | **6 heads, CAN-P2-0001 to CAN-P2-0006** (D112), 7 packs, 8 boxes (D115) |
| Built with | The 100-head process of every part (D88): strain-wave component sets in CNC housings (D87), MJF body, tower and covers, production boards (ST-501 rev B with sealed USB-C, D105), packs built in-house (D109), production box and foam |
| Built on | The production line itself: stations S1–S6, board jigs ST-930–934, fixtures ST-901–922, the equipment of D108, the station app |
| Gates | G0 start (needs the P1 report) → G1 first article (after head 0001) → G2 pilot sign-off (after the type tests and field use) |
| Time | L + about 42 working days, where L is the longest lead time in the quotes ◆ P1 |
| Cost | Parts EUR 7,967 (floor, 100-head prices) to **EUR 10,807 (estimate)**, EUR 1,328–1,801 per head; one-off line equipment, jigs, fixtures and label printer EUR 6,062; P2 test kit EUR 813 (plus EUR 483 of T10/T11 gear bought with P1, D120); transit and field shipping EUR 219; **about EUR 17,900 before VAT in all** (EUR 17,900; rev C added EUR 49 for the spare boards' chips, rev D EUR 98 for the ST-930 frame as drawn, rev E EUR 57 for the production drawings of 8 Dec) |
| What it decides | Production end-of-line limits; D87 confirmed (component sets or housed units); the line times and the labour cost; the order of the first 100 heads |

## 2. Batch size and what each head is for (D115)

The Phase 8 brief asks for "about 5 heads". Six give one head to each kind of test that damages or ties up a head, and three for field use:

| Head | Use | Afterwards |
| --- | --- | --- |
| CAN-P2-0001 | **Reference.** Built slowly, photographed and timed at each station; full type tests T1–T5, T7, T8, T11 on production parts | Kept as the golden sample; never sold |
| CAN-P2-0002 | **Water and transit.** IPX4 (T12), boxed drop test, Portugal–Germany–Portugal transit, IPX4 again | Opened and inspected; parts kept as references |
| CAN-P2-0003 | **Climate and endurance.** T6 at 20 °C and −20 °C, T9 runtime, T10 at 40 °C, then 500 h of slews and tracking, then T1 and T2 again | Opened; reducer and belt wear inspected |
| CAN-P2-0004 to -0006 | **Field use.** Lent for 6 weeks to three outside users, each with a different payload class (P1/P2, P3, P4/P5) (D117) | Returned, end-of-line test again; can be sold as ex-demo after a full test |

Pack 7 runs 100 charge–discharge cycles on the rack. Boxes 7 and 8 re-pack head 0002 after the drop and the transit tests.

Why not fewer: with five, either the endurance run or one field head goes. Why not more: the batch exists to prove the parts and the line, not to measure spread with statistics; the first 100 production heads do that with the full end-of-line test on every head.

## 3. What P2 builds with, and what signs each change off

P2 is the first head built from production parts. Each change from the P1 head has a test in this pilot that signs it off:

| Change from P1 | Decision | Signed off by |
| --- | --- | --- |
| Strain-wave component sets + crossed-roller bearings in CNC 6061 housings ST-210/211, instead of the housed LHT units | D87, D88 | FAI of the housings (S7 concentricity); `lost_motion`, `pec.pp` and `calibration.raw_pp` on all 18 cartridges; T1–T3 on 0001; T1/T2 after 500 h on 0003 |
| Encoder board on three machined pads with two pins, 1.5 mm gap | D96 | FAI (S1 gap stack-up); `encoders.*` on every head |
| 60T pulley pressed on the wave-generator stub | D97 | FAI (S6 run-out ≤ 0.03 mm); `pec.pp` |
| MJF PA12 body, tower and covers (dyed black), instead of printed PAHT-CF and ASA | D88 | T7 stiffness on 0001 against P1; T10 at 40 °C on 0003 |
| Top cover: 3.0 mm O-ring cord in a groove on a hard-stop rim; bezel, door and pack: die-cut silicone foam 1.6 → 1.0 on hard-stop rims, instead of 1 mm flat gaskets | D98, D125, D126, D128, D129 | Groove FAI; foam thickness on receipt (1.6 ± 0.25); T12 IPX4 on 0002 before and after transit |
| Altitude seal VA-65 on the arm hub (ST-312 rev D), ST-303 rev D, ST-313 rev D | D94, D95, D104 | Fit at S3; T12 on 0002 |
| Sealed USB-C sockets (ST-501 rev B) and bezel ST-315 rev E | D105, D126 | Squeeze on all 8 bezels (sets the seal-land height); T12 on 0002 |
| Bezel window with the 45° chamfer | D99 | `display` operator step: whole screen readable from 39° off-axis |
| Board test on pogo-pin jigs at S1 | D113 | First-pass yield of every board on ST-931/932/933 |
| Packs built in-house on the line | D109 | Pack rack test on 7 packs; 100 cycles on pack 7; T9 on 0003 |
| PEC run-in at the end of the line | D110 | `pec.*` on every head; T3 on 0001 |
| Production box and foam, pack inside the head | D114 | Drop test and transit test on 0002 |

**Reducers (D87).** P2 uses component sets on all three axes, the production design. The housed LHT units of P0/P1 stay the fall-back: if the CAN-RFQ-001 sample sets fail their incoming check before G0, P2 is built with housed units in the P1 cartridge design and the D87 choice moves to the first 100. ◆ P1 (P0 M3 and the reducer quotes decide which sets come in).

## 4. Gates

### G0 — P2 start ◆ P1

All of these must be true before anything for P2 is ordered:

1. **P1 report signed:** T1–T11 measured on P1 and either inside the spec limits or with a deviation Bruno has accepted. ◆ P1
2. **The 20 "Numbers pending P1" are filled** (section 7), at least rows 1–9, 12, 16, 18–20. ◆ P1
3. **End-of-line limits set from P1:** the 18 limits marked pending in `eol-limits.csv` have values. ◆ P1
4. **Drawings released for P2:** the DFM revisions of deliverable 2 (cartridge housings for the chosen sets, body and tower with cord grooves), with the Laifual or set maker's input drawing (row 18). ◆ P1
5. **Quotes back:** reducer sets and bearings (CAN-RFQ-001, sample price and lead time), equipment (CAN-RFQ-002), foam inserts (CAN-RFQ-004), JLCCNC and JLC3DP on the released drawings, JLCPCB on ST-501 rev B, ST-520 and ST-602.
6. **TPS25751DREFR in hand** for 7 mainboards (D90; scarce).
7. ~~Q92–Q94 answered~~ (done 7 Dec 2026: D115–D117).

At G0: order the P2 kit (`p2-order-quantities.csv`), the line equipment (D108: bought at this gate), the board jigs, the fixtures and the label printers.

### G1 — First article (day 6)

1. Every made part's first piece inside its drawing, and the stack-ups re-run with the measured values still pass.
2. Every board passed its jig test; first-pass yield written down.
3. CAN-P2-0001 passed the full end-of-line test and the loaded check; every operation timed.
4. No step in the build needed a part changed by hand (filing, drilling, shimming). If one did: the drawing changes before 0002 is built, or that step is written down as a deviation for the pilot only.

At G1: build 0002–0006.

### G2 — Pilot sign-off (about day 42)

1. All six heads passed the end-of-line test and the loaded check; first-pass yield per test item written down.
2. Type tests passed: T1–T5, T7, T8, T11 on 0001; T12 before and after transit, drop and transit on 0002; T6, T9, T10 and 500 h on 0003; 100 cycles on pack 7.
3. Field use: no hardware fault on 0004–0006; every issue in the log with a fix or a decision.
4. **Production limits set** (section 6.2).
5. **D87 confirmed:** periodic error and lost motion of the 18 component-set cartridges inside the limits set from P0/P1, and no change after 500 h. If not: housed units for the first 100.
6. Line times measured and put into `assembly_line.py`; labour cost re-run.
7. P2 costs (every invoice) put into the cost model.
8. Mass: head ≤ 5.1 kg (D91), or the gap written down with the parts that will close it.

At G2: order the first 100 heads (batch `CAN-YYMM`, D112), with the 100-head processes. **Moulds are not ordered at G2.**

### Before the moulds are ordered (not a P2 gate)

The six aluminium moulds (USD 24,000 in the cost model) pay from about 500 heads a year (D88). They are ordered only when all of these hold:

1. G2 passed, and the first 100 production heads built and tested with no change to the moulded parts (bezel, top cover, tray and door, pack shells, roll enclosure, carriers and cell holders, light pipe).
2. IPX4 passed on P2 and IPX6 passed on the first production sample (D89).
3. Field returns from the first 100 show no fault in those parts.
4. The 500-head order is decided, and the moulder's DFM review of each part is back.

## 5. Build and test order on the line

The pilot is built on the production line (assembly line plan, `hardware/production/assembly/assembly-line-plan.md`), with three differences: head 0001 is built alone and slowly; every operation is timed; and the 18 end-of-line limits marked pending P1 run with the P1 values but a failure on one of them holds the head for review instead of failing it.

| Step | What | When (working days) |
| --- | --- | --- |
| **G0** | P2 start: P1 report signed, quotes back, drawings released; order kits, equipment, jigs, fixtures ◆ P1 | day −L |
| **A** | Goods in: count every kit line; first-article inspection; all boards on the jigs (S1); 7 packs built and on the rack (S1) | days 1–3 |
| **B** | CAN-P2-0001: S1 → S6, Bruno alone, each station's steps photographed and timed; end-of-line test (S5), loaded check | days 4–5 |
| **G1** | First-article review; release 0002–0006 | day 6 |
| **C** | CAN-P2-0002 to -0006 as a flow, two people, each operation timed; end-of-line test and loaded check on each; boxed at S6 | days 7–9 |
| **D** | Type tests on 0001, 0002, 0003; pack 7 cycles | days 10–40 |
| **E** | Field use of 0004–0006, in parallel with D | days 10–40 |
| **G2** | Pilot sign-off | about day 42 |

The days are working days for two people; B and C are slower than the line pace (4.2 heads a day while learning) on purpose. D is set by the 500 h endurance run (21 days around the clock) and by clear nights for T4 and T5 on 0001.

Per station, what is new in the pilot:

| Station | Pilot work on top of the line plan |
| --- | --- |
| S1 | First-article inspection at goods-in; board tests on ST-931/932/933 (D113; the station app's Board test page); 7 packs; every pack's cell data kept |
| S2 | Cartridges with component sets for the first time: press force and run-out written down for each; belt frequency kept per axis |
| S3 | Cord seals and VA-65 fitted for the first time: a photo of each joint before closing |
| S4 | ST-501 rev B: squeeze check of both USB-C gaskets; serial written at S4 (D112) |
| S5 | End-of-line test and the loaded check on every head (D116); report JSON and PDF kept per serial |
| S6 | Head 0001 is not boxed; 0002 boxed for the drop and transit tests; 0004–0006 boxed for field use |

## 6. Tests and measurements

### 6.1 Tests on each head

The full list is `p2-tests.csv`. In short:

| Test | Heads | Pass mark | ◆ P1 |
| --- | --- | --- | --- |
| First-article inspection | first piece of every made part | Drawing tolerance; stack-ups pass with the measured values | partly (drawings) |
| Board jig test | every board | Board-test limits | 2 limits |
| Pack rack test | 7 packs | Cells within 30 mV, gauge answers, SoH 100 % | 30 mV |
| End-of-line test with PEC run-in | every head | All limits; all values kept | 18 of 34 limits |
| Loaded check | every head (D116) | `balance.shift` ≥ 0.030; tracking under the limit | yes (row 20) |
| Stopwatch per operation | every head | — | no |
| Mass | every head | Head ≤ 5.1 kg (D91) | no |
| USB-C seal-land squeeze | 8 bezels | ≥ 0.45 mm (GCT) | no |
| T1–T5, T7, T8, T11 | 0001 | Spec section 11 limits | yes (P1 is the baseline) |
| T12 IPX4, drop, transit, T12 again | 0002 | No water inside; no damage; end-of-line test passes after | no |
| T6, T9, T10, 500 h, T1/T2 again | 0003 | Spec limits; lost motion and periodic error within 20 % of the start after 500 h | yes |
| 100 cycles | pack 7 | Capacity ≥ 90 % of new | no |
| Field use, 6 weeks | 0004–0006 | No hardware fault | no |

**IPX4 (T12).** A hand-held IPX3/IPX4 spray nozzle (102 mm head, 121 holes of 0.5 mm, shield removed), 10 L/min at 50–150 kPa, from every direction, for 10 minutes (spec T12; the vendors' summary of the test asks 1 min per m² and at least 5 min, so 10 min is on the safe side). Then the covers come off and every seal line is looked at. Sources: [DLSEMC, IPX3 and IPX4](https://www.dlsemc.com/ipx3-and-ipx4-spraying-water-and-splashing-water/), [iTS spray nozzle description](https://its-gmbh.de/wp-content/uploads/2023/09/iTS_technical-description_spray-nozzle_IPX3_X4_2025.pdf) (read 7 Dec 2026). The nozzle, its stand and the flow check are in the P2 test kit (section 8): the flow is set by weighing the water, 10.0 kg in 60 s on the kit's scale, so no flow meter is bought. The sellers' kits differ: ask the seller to confirm in writing what comes with the nozzle (pressure gauge, shield).

**Drop test.** Head 0002 packed as shipped (box, foam, wedge, pack inside, lead and card): ten drops from 1.0 m, the height the foam was designed for (`hardware/production/packaging/`): bottom, top, the four sides, three edges and one corner. Then the full end-of-line test. The foam must show no crushed-through layer.

### 6.2 How P2 sets the production limits

Each end-of-line limit keeps its spec or P1 value. P2 checks that the six heads (18 cartridges for the per-axis items: 12 size 17, 6 size 14) all sit inside it with room: the worst head at no more than 75 % of the way to the limit. Where one does not, that is a G2 finding: the part, the process or the limit changes, and Bruno decides which. Six heads are too few for a statistical limit; the first 100 production heads, all tested, give that spread, and the limits are looked at again after them.

## 7. What P2 measures from the "Numbers pending P1"

P1 gives one value for each of these rows (`docs/08-production.md`, "Numbers pending P1"). P2 checks each on production parts and, where the end-of-line test reads it, on six heads:

| Row | Number | P1 gives | P2 adds |
| --- | --- | --- | --- |
| 1 | Reducer periodic error and repeatability | P0 M3 on a housed unit ◆ P1 | `pec.pp` raw on all 18 component-set cartridges; T2 on 0001; drift after 500 h on 0003. **Confirms D87** |
| 2 | Backlash and lost motion | P0 M4 ◆ P1 | `lost_motion.*` on 18 cartridges; T1 on 0001 and on 0003 after 500 h |
| 3 | Encoder noise at the gap | P0 M1 at 0.8 mm ◆ P1 | `encoders.*` at the production 1.5 mm gap (D96), 18 encoders |
| 4 | Encoder linearity | P0 M2 ◆ P1 | `calibration.raw_pp` on 18 axes; S1/S2 stack-ups checked by FAI |
| 5 | Encoder map residual | P0 M5 ◆ P1 | `calibration.after_rms` on 18 axes |
| 6 | PEC residual | P0 M6 ◆ P1 | `pec.noise_rms` on 18 axes; T3 on 0001 |
| 7 | Slew current and StallGuard, warm and cold | P0 M7 ◆ P1 | Warm on every head; −20 °C on 0003 (T6) |
| 8 | Motor and driver temperatures | P0 M8 ◆ P1 | T10 on 0003 inside the MJF body |
| 9 | Power per mode | P0 M9 ◆ P1 | End-of-line power items on 6 heads; pack spread on 7 packs |
| 10 | Runtime on the pack | P1 T9 ◆ P1 | T9 on 0003 with a production pack; capacity after 100 cycles (pack 7) |
| 11 | Stiffness and settling | P1 T7 ◆ P1 | T7 on 0001 with the MJF body and CNC housings |
| 12 | Tracking RMS | P1 T4 ◆ P1 | Short tracking test on 6 heads; T4 on 0001 |
| 13 | Go-to accuracy | P1 T5 ◆ P1 | T5 on 0001; field reports |
| 14 | Power-off holding | P1 T8 ◆ P1 | T8 on 0001 with component sets |
| 15 | Internal temperature at 40 °C | P1 T10 ◆ P1 | T10 on 0003 with the MJF covers |
| 16 | Assembly time per step | P1 build ◆ P1 | **Every operation on 6 heads**, on the production line: replaces the P1 times in the line model |
| 17 | Real prices | P0 and P1 orders ◆ P1 | First prices for the 100-head processes: CNC housings, MJF parts, the three boards, component sets, box and foam |
| 18 | Laifual input-side drawing | Laifual (D85) ◆ P1 | Not P2: needed before G0 |
| 19 | Raw periodic error and what PEC gains | P0 M6, P1 T4 ◆ P1 | `pec.pp` and `pec.noise_rms` on 18 axes with the 30 min run-in (D110) |
| 20 | Balance reading per N·m | P1 with the dummy ◆ P1 | Loaded check on all 6 heads (D116): the spread of `balance.shift` |

**New in P2 (not on the P1 list):** IPX4 (T12), drop and transit, 500 h endurance, 100 pack cycles, USB-C seal-land height (D105), cord-seal squeeze in MJF parts (D98), first-pass yield of boards and heads, head mass on production parts (D91), and field use.

## 8. Budget

From `p2-order-quantities.csv` (parts list prices of 6–7 Dec 2026). The floor is the 100-head price; the estimate applies a small-lot factor per process (all estimates: CNC 1.5× from the spec's one-off against 100 price, MJF 1.0× because JLC3DP prices by the gram, boards 1.8×, sample reducer sets 1.5×, small packs of fasteners 1.5×, other bought parts 1.2×). The P2 quotes replace them at G0.

| Group | Floor EUR | Estimate EUR |
| --- | ---: | ---: |
| Axis cartridges (18 + 3 spare of each line) | 4,687 | 6,803 |
| Structure, wedge, clamp, covers | 1,719 | 2,136 |
| Electronics (7 mainboards, 19 cartridge boards, with their chips) | 536 | 717 |
| Battery packs (7) | 340 | 387 |
| Fasteners, seals (+20 %) | 193 | 272 |
| Accessories and packaging (8 boxes) | 492 | 492 |
| **Parts** | **7,967** | **10,807** |
| Per head | 1,328 | 1,801 |
| Line equipment, one set (D108, CAN-RFQ-002; E26 tape D119) | 4,010 | 4,010 |
| Board jigs ST-930–934 (ST-934 from its BOM; ST-930 frame drawn, rev B) | 1,334 | 1,334 |
| Fixtures ST-901–922 | 648 | 648 |
| Box label printer | 70 | 70 |
| P2 test kit (below; T10/T11 gear bought with P1) | 813 | 813 |
| Transit test and field shipping (Eurosender) | 219 | 219 |
| **Total before VAT** | **15,061** | **17,900** |

**P2 test kit** (`p2-test-kit.csv`, written by `p2_pilot.py`): what the test matrix needs that neither the P0/P1 order plan nor the line equipment (D108) has. Prices read 7 Dec 2026, EUR excl. VAT; "page" = shop page read, "snippet" = search result only, "est" = estimate.

| Item | Qty | EUR | Tests | Bought | Basis |
| --- | ---: | ---: | --- | --- | --- |
| IPX3/IPX4 hand-held spray nozzle with pressure gauge and removable shield, Shenzhen Chuangxin CX-IPX3/4 (USD 500-700, upper end taken; ex China) | 1 | 648.20 | T12 | at G0 | [page](https://szcx2016.en.made-in-china.com/product/WjeEhLHcnakN/China-China-Hand-Hold-IEC-60529type-Ipx3-Water-Spraying-Test-Device.html) |
| Freight China to Lisbon for the nozzle (courier, about 3 kg) | 1 | 60.00 | T12 | at G0 | est |
| Light stand Millenium LST-250 (1.25-2.60 m) to hold the nozzle 300-500 mm from the head | 1 | 23.58 | T12 | at G0 | [page](https://thomann.pt/millenium_lichtstativ_lst250.htm) |
| Manfrotto 035 Super Clamp (13-55 mm jaw; the nozzle handle is a 28 mm tube) | 1 | 15.77 | T12 | at G0 | [page](https://thomann.pt/manfrotto_035.htm) |
| Garden hose 15 m, quick couplings, 20 L bucket, inline mesh filter | 1 | 30.00 | T12 | at G0 | est |
| Parcel scale Steinberg SBS-PT-40/1, 40 kg / 1 g (head, wedge, pack, boxed unit; nozzle flow check) | 1 | 33.33 | MASS, T12 | at G0 | [page](https://www.expondo.pt/steinberg-systems-balanca-de-pacotes-digital-40-kg-1g-basic-lcd-externo-10030135) |
| Axial fan Trotec TTV 4500 S (11 m/s at the outlet, two speeds), set to 3 and 5 m/s at the rig with the anemometer | 1 | 294.11 | T11 | with P1 (D120) | [page](https://de.trotec.com/shop/axialventilator-ttv-4500-s.html) |
| Vane anemometer Trotec BA16 (1-30 m/s, 3 %) | 1 | 37.81 | T11 | with P1 (D120) | [page](https://de.trotec.com/shop/fluegelrad-anemometer-ba16.html) |
| Heated box: thermostat Inkbird ITC-308 (EU store; VAT basis not stated, taken as incl.) | 1 | 32.51 | T10 | with P1 (D120) | [page](https://eu.inkbird.com/products/temperature-controller-itc-308) |
| Heated box: ceramic heat emitter 150 W (Exo Terra) | 1 | 29.26 | T10 | with P1 (D120) | [page](https://homeland.ie/products/pet-equine-reptiles-housing-89010-exo-terra-ceramic-heat-emitter) |
| Heated box: E27 ceramic lamp holder with cable and guard | 1 | 8.00 | T10 | with P1 (D120) | est |
| Heated box: XPS board 40 mm, per m2 (box about 500 x 500 x 600 mm outside: 1.7 m2), aluminium tape | 2 | 8.60 | T10 | with P1 (D120) | [snippet](https://www.leroymerlin.pt/produtos/placa-de-isolamento-em-poliestireno-extrudado-xps-40-mm-pack-7-5m2-danosa-82601251.html) |
| Thermocouple logger UNI-T UT325 (two type K inputs, USB) for the box air and the pack surface | 1 | 72.37 | T10, T6 | with P1 (D120) | [page](https://tipa.eu/en/digital-thermometer-uni-t-ut325/d-115212) |
| Feeler gauge set, 20 blades 0.05-1.00 mm (USB-C seal-land squeeze, D105) | 1 | 2.44 | SEAL | at G0 | [page](https://www.paulimot.de/en-gb/set-of-20-feeler-gauges-measuring-range-0.05-1.00-mm) |
| **Bought at G0 for P2** | | **813.32** | | | |
| Bought with P1 (D120), reused | | 482.66 | | | |

The P0/P1 order plan never priced a heated box, a fan or an anemometer, although P1's T10 and T11 need them first. So they are now in the P1 order plan, wave 3 (`hardware/bom/order-plan-p0-p1.csv`; D120), and P2 reuses them. A 40–50 cm floor fan does not reach 5 m/s at 1 m (Trotec gives 3.3–4.3 m/s at the outlet), hence the axial fan. Reused without new cost: dial indicator and magnetic base (T1), laser module (T5), IR thermometer, bench supply, oscilloscope and multimeter from the P0/P1 order plan; a household freezer at -20 C (T6, as P0 M7); the charger rack of D108 (pack cycles).

Not priced yet: freight and import duty on the reducer sets and bearings, and import duty on the nozzle. Field shipping assumes three EU addresses at the Eurosender 10 kg rate. The equipment, jigs, fixtures and test kit stay for production and later pilots, so only the parts (about EUR 10,700) and the shipping are the pilot's own cost.

## 9. Decisions

Approved 7 Dec 2026 ("Approve all"): **D113** board tests at S1 in-house on our own jigs for P2 and the first 500 heads (Q90); **D114** the pack ships fitted in the head (Q91); **D115** six P2 heads with 7 packs and 8 boxes (Q92); **D116** the loaded check on all six P2 heads, then D111 (Q93); **D117** heads 0004–0006 lent for 6 weeks to three outside users (Q94). See `docs/02-decisions-log.md`.

## 10. What Bruno does

Nothing now: P2 waits for the P1 report. At G0, order from `p2-order-guides.pdf` in wave order (section 12), after I have put the quoted prices into the plan.

## 11. Waiting on P1 (◆), in one list

- Every G0 item (section 4).
- The 18 end-of-line limits marked pending in `eol-limits.csv`, and the board-test limits marked pending P1 in `hardware/production/board-jigs/README.md`.
- The reducer choice for P2 (component sets or the housed fall-back) and the released cartridge drawings (rows 1, 18).
- The baseline for every type test on 0001 and 0003 (rows 1–15, 19).
- The time plan: L, and the line times for head 0001 (row 16).
- The `balance.shift` limit for the loaded check (row 20).

## 12. Order plan and order guides (rev C)

`tools/production/p2_order_plan.py` turns the quantities above, the line equipment (CAN-RFQ-002), the board jigs, the fixtures, the test kit and the shipping into one order plan: **201 lines in 22 supplier orders, EUR 17,843 before VAT**, the same total as section 8 (the script checks it). Each line has its supplier part number or repo file, the price and where the price comes from, the lead time, and, where the price rests on a P1 result, **◆ P1** and the reason.

| Wave | Orders | When |
| --- | --- | --- |
| 1 | A reducer sets and bearings, B chips into the JLCPCB parts account, C line equipment, D foam and boxes, E IPX4 nozzle | G0, day 0 (long lead, scarce or quoted) |
| 2 | F JLCPCB boards (after B's parts arrive), G JLCCNC, H JLC3DP | G0, once the deliverable 2 drawings are released |
| 3 | I–U: motors, drive parts, seals, cord, fasteners, inserts, camera hardware, loose electronics, cells, accessories, jig parts, test kit, label printer | G0, to arrive by pilot day 1 |
| 4 | V Eurosender | during the pilot |

**◆ P1 lines: EUR 8,649 (48 %).** The reducer sets and bearings (rows 1 and 18: sets or the housed fall-back, and the sample price), the 60T pulley (row 18), every machined product part (drawings from deliverable 2, price from the P1 invoice: row 17), every MJF and TPU product part (row 17 and the D98 grooves), the three production boards (row 17), and fixtures ST-901/902 (pockets from the deliverable 2 housing).

**Found while writing it:** the quantities gave the spare mainboard and the spare cartridge board no chips (7 boards with 6 sets, 19 with 18). `p2_pilot.py` now orders them (+EUR 49) and its self-test checks it. The D98 cord gaskets are one 3.0 mm NBR 70 cord: two 8.5 m reels of RS PRO 159-1490 cover all of them. The ST-930 press-frame plates were priced but not drawn; they were drawn on 8 Dec 2026 (rev D of this plan, below).

**Rev E (8 Dec 2026, twelfth Claude Code session):** the plan follows the production drawings of deliverable 2. The bezel, door and pack gaskets ST-327, ST-325 and ST-610 are die-cut foam from the CAN-RFQ-005 converter, a new **order W** (wave 1), together with the pack window overlay ST-613; the RTV silicone for the pack connector (ST-614) joins the RS order L, which now buys cord only for the top cover and the cartridge seals. The parts also take the cost model's drawn masses for the covers and the pack. The pilot comes to **EUR 17,900** (+EUR 57); 203 lines in 23 orders.

**Rev D (8 Dec 2026):** the ST-930 press frame is drawn (`hardware/production/board-jigs/`, section 3 of its README): eight 6061 parts for JLCCNC, a Destaco 603-M straight-line clamp instead of the DE201 (D123), two LMF12UU bushings, two 12 h6 × 165 posts. The frame now costs EUR 336 (was EUR 237 estimated), the jigs EUR 1,334, the pilot EUR 17,843 (+EUR 98). The order plan has 201 lines (the frame's parts are separate lines now); the JLCCNC frame plates are estimates until the instant quote.
