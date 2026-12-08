# Weight study: the wedge set against D91 (Q112 → D135, option A approved)

2026-12-08 · Canopus Phase 8 · built by `tools/production/weight_study.py` (rerun it after any wedge part changes).

D91 allows the head 5.1 kg, the removable wedge 0.62 kg more, 5.75 kg together. Before this study the estimate was head **5.14 kg** + wedge set **0.633 kg** = **5.77 kg**. The head alone (40 g over) waits for the CNC cartridge housings (they need the reducer drawings); this study is about the wedge set only, and changes no drawing.

![Head plus wedge for each option](../../../docs/img/08-weight-study.png)

## 1. The wedge set, part by part

| Part | Qty | g each | Source |
| --- | --- | --- | --- |
| ST-301 Base plate rev D | 1 | 105.6 | drawing |
| ST-302 Wedge lower plate rev D | 1 | 248.1 | drawing |
| ST-331 Wedge top plate rev D | 1 | 126.7 | drawing |
| ST-305 Latitude arc rev D | 2 | 10.0 | drawing |
| ST-304 Hinge pin | 1 | 41.0 | assembly.py (hard-coded 0.041 kg) |
| ST-307 3/8in-16 bushing (base) | 1 | 6.0 | assembly.py |
| ST-333 Dowel 4 m6 x 10 | 2 | 1.0 | assembly.py |
| ST-332 Wedge coin screw 3/8in-16 x 10 (modelled part) | 1 | 12.0 | assembly.py |
|  Base ST-301 to wedge lower plate ST-302 (azimuth lock): ISO 7380 M5 x 12 | 2 | 2.9 | joints.py formula |
|  Azimuth fine-adjust push screws ST-306: thumb M5 x 25 | 2 | 9.1 | joints.py formula |
|  Latitude arcs ST-305 to wedge top plate ST-331: ISO 7380 M5 x 12 | 4 | 2.9 | joints.py formula |
|  Hinge pin ST-304 retaining screws: ISO 7380 M3 x 6 | 2 | 0.6 | joints.py formula |
|  Latitude clamp knobs ST-308: thumb M5 x 16 | 2 | 8.0 | joints.py formula |
|  Latitude tangent screw ST-309 (D38): thumb M3 x 25 | 1 | 3.1 | joints.py formula |
|  Head onto the wedge top plate ST-331 (D39): coin 3/8 x 10 | 1 | 14.0 | joints.py formula |
|  Washers (hinge pin ends, azimuth lock) | 1 | 1.1 | joints.py |
| **Total as booked** | | **632.7** | P1 check 619 g + rev D drawings |

## 2. Three bookkeeping errors (no part changes)

| Correction | g |
| --- | --- |
| Coin screw ST-332 counted twice (part 12 g and joint table 14 g) | -14.0 |
| Hinge pin ST-304: 41 g booked, 31.3 g on its drawing | -9.7 |
| Thumb screws ST-306 x 2: catalogue 18.7 g each (booked 9.1) | +19.1 |
| Clamp knobs ST-308 x 2: catalogue 16.7 g each (booked 8.0) | +17.4 |
| Tangent screw ST-309: about 5.0 g (booked 3.1) | +1.9 |
| **Wedge set, corrected** | **647.4** |

So the real figure is worse: head + wedge **5.787 kg**, 37 g over 5.75 kg. The stainless DIN 464 thumb screws are much heavier than the formula assumed (a 20 mm solid stainless head).

**Also found:** Accu, the P1 source for ST-306/308/309 on the shopping list, marks its whole stainless DIN 464 range discontinued and out of stock (8 Dec 2026). P1 needs a new source either way.

## 3. Options (Q112)

**A. Plastic-head knurled screws with stainless studs for ST-306 and ST-308 (recommended).** Ganter GN 421, black polyamide knob d4 19 × h 14, stud AISI 304 (suffix NI); M5 lengths 10, 15, 20, 25. ST-306: GN 421-M5-25-NI (same length). ST-308: GN 421-M5-15-NI (no 16 mm; 15 still passes the 7 mm tower and reaches the arc, the knob stands 8 mm off instead of 9). ST-309 stays stainless DIN 464 M3 × 25. The knob is the same diameter as DIN 464 M5 (19 vs 20 mm), so hand torque, and the clamp force, stay the same. The knob is 2.5 mm taller (14 vs 11.5).

| Change | g |
| --- | --- |
| ST-306 x 2: GN 421-M5-25-NI instead of DIN 464 M5 x 25 | -25.4 |
| ST-308 x 2: GN 421-M5-15-NI instead of DIN 464 M5 x 16 | -23.4 |
| **Wedge set** | **598.6** |

Head + wedge **5.739 kg**, 11 g under 5.75; the wedge alone 0.599 kg, inside D91's 0.62. Cost: GN 421-NI is USD 1.96 each (1–99) and USD 1.47 (500+) at JW Winco; at most **+EUR 3.86 per head** against the parts-list estimates (which were never quoted). P1 check: clamp the latitude with payload P5 and leave it an hour (no creep).

**B. Keep stainless knobs; thin the plates and change the pin.**

| Change | g |
| --- | --- |
| ST-302 cross ribs 5 -> 4 mm (CAD) | -2.4 |
| ST-331 cross ribs 5 -> 4 mm (CAD) | -1.8 |
| ST-301 radial ribs 4 -> 3 mm (CAD) | -2.1 |
| ST-304 in Ti-6Al-4V instead of 303 | -14.0 |
| **Wedge set** | **627.1** |

Head + wedge **5.767 kg**: still 17 g over, with less stiff plates (the ribs carry the rest pads) and a titanium pin at several euros. Not recommended.

**C. Change nothing; restate D91 at 5.79 kg.** Possible, but option A costs little and also solves P1's sourcing problem.

## 4. What happens on approval

- Parts list, cost model and P2 order plan: ST-306 / ST-308 become GN 421-M5-25-NI / GN 421-M5-15-NI; P1 shopping list the same, from Ganter's shop or a Ganter dealer (JW Winco in the US).
- Joint table and P1 mass check: the three corrections and the catalogue masses go into `stcad/joints.py` and `stcad/assembly.py`, and the mass check is rerun (the Phase 3 figures move by the same grams).
- No drawing changes: the taps, slots and towers stay as drawn.

## 5. Applied (D135, 8 Dec 2026)

Bruno approved option A. `stcad/joints.py` now carries catalogue masses for GN 421-M5-25-NI (6.0 g), GN 421-M5-15-NI (5.0 g) and DIN 464 M3 × 20 stainless for ST-309 (5.0 g; M3 × 25 is not stocked in stainless, Q113 pending), and the coin-screw joint adds nothing (ST-332 is a modelled part); `stcad/assembly.py` books the hinge pin at 31.3 g. The P1 mass check (rev C wedge parts) moved from **619 g** to **585 g**; with the rev D drawings the production wedge set is **598.6 g** and head + wedge **5.739 kg**. Parts list, cost model and P2 order plan carry GN 421-NI at JW Winco's list price. P1 check: clamp the latitude with payload P5 and leave it an hour; no creep (docs/07-prototype.md, P1 check P1-W1).

Sources (read 8 Dec 2026): [Accu M5 × 25](https://accu-components.com/us/knurled-thumb-screws-din-464/21252-SKT-M5-25-A1), [Accu M5 × 16](https://accu-components.com/us/knurled-thumb-screws-din-464/21250-SKT-M5-16-A1), [JW Winco GN 421 stainless stud](https://www.jwwinco.com/en-us/products/2.2-Tensioning-clamping-with-handles/Knurled-screws-nuts/GN-421-Nylon-Plastic-Hollow-Knurled-Knobs-with-Stainless-Steel-Threaded-Stud), [Ganter GN 421](https://www.ganternorm.com/en/products/2.2-Tensioning-clamping-withknobs/Knurled-screws-Knurled-nuts/GN-421-Knurled-Screws-Plastic-Threaded-Stud-Stainless-Steel).
