# Canopus — P2 order plan and order guides

Deliverable 12 of Phase 8, next part. 7 Dec 2026. Six P2 heads (D115). **Nothing here is ordered before gate G0** (the P1 report, `hardware/production/pilot/README.md` section 4). Lines whose price rests on a P1 result are marked **◆ P1**, with the reason in the plan (`p2-order-plan.csv`, column *Pending P1*).

**Total before VAT: EUR 17,934** in 203 lines and 23 orders: parts for six heads EUR 10,840; line equipment, jigs, fixtures and label printer EUR 6,061; test kit EUR 813; shipping EUR 219. EUR 8,649 of it (48 %) is ◆ P1. Not in it: what P1 already bought and P2 reuses (bench tools, the T10/T11 gear of D120), and freight and duty on the reducer sets and the nozzle.

## 1. The orders

| Order | Supplier | Wave | Lines | EUR | ◆ P1 lines | Lead time |
|---|---|---|---|---|---|---|
| **A** | Strain-wave set maker chosen from CAN-RFQ-001 (Laifual, Leaderdrive, Homwing or Fenghua) | 1 | 4 | 4,853.37 | 4 | from the quote: this is L, the longest lead time of the pilot |
| **B** | JLCPCB parts account (JLCPCB library + Global Sourcing) | 1 | 19 | 425.12 | — | library parts at once; sourced parts 2-3 weeks to reach the account (P1 plan); TPS25751DREFR scarce (D90) |
| **C** | Line equipment, one set (CAN-RFQ-002: Bechtle, Bürklin, RS or keenlab, or the shops listed) | 1 | 24 | 4,009.78 | — | from the quote; most lines are stock items |
| **D** | Foam converter chosen from CAN-RFQ-004 (Epoli, Polyformes or GWP) + RAJA boxes | 1 | 1 | 468.24 | — | foam from the quote; RAJA boxes from stock |
| **E** | IPX4 spray nozzle, Shenzhen Chuangxin (Made-in-China) | 1 | 2 | 708.20 | — | about 2-4 weeks with courier freight (est) |
| **F** | JLCPCB boards (PCB + assembly) | 2 | 4 | 347.76 | 3 | 5-7 days + assembly, once the parts of order B are in the account |
| **G** | JLCCNC machined parts | 2 | 29 | 3,058.54 | 14 | from the instant quote |
| **H** | JLC3DP printed parts (MJF PA12, TPU) | 2 | 20 | 1,472.33 | 16 | about 72 h build + shipping (P1 plan) |
| **I** | StepperOnline, Germany warehouse | 3 | 2 | 120.44 | — | ships within 24 h from the DE warehouse (P1 plan) |
| **J** | Pulleys, belts and pins (Misumi Europe; Gates belt distributor) | 3 | 9 | 400.07 | 2 | stock items, 1-2 weeks (est); the 60T pulley is made to the set maker's drawing |
| **K** | Simply Bearings (V-rings, O-ring) | 3 | 4 | 131.90 | — | stock items, about 1 week (est) |
| **L** | RS Portugal (O-ring cord for the D98 seals, RTV silicone, thread locker and grease) | 3 | 5 | 13.80 | — | stock items, 1-3 days |
| **M** | Accu (stainless screws and washers) and Fastener Express (7075 screws) | 3 | 21 | 232.97 | — | Accu 1-3 days; Fastener Express from the USA, 1-2 weeks (est) |
| **N** | 3DJake Portugal (Ruthex heat-set inserts) | 3 | 3 | 33.69 | — | stock items, 1-3 days |
| **O** | Camera hardware: Arca clamp, bushings, coin screws, bubble levels | 3 | 5 | 236.37 | — | stock items, 1-2 weeks (est); shop picked at G0 |
| **P** | Loose electronics: GNSS antenna, OLED, harness parts, shutter jack | 3 | 6 | 108.49 | — | stock items, 1-2 weeks (est) |
| **Q** | NKON (cells, nickel strip) and the blade connectors | 3 | 4 | 187.57 | — | cells from stock (EU); connectors: part number first |
| **R** | Accessories in the box: hex keys, USB-C cables, quick-start cards, QR labels | 3 | 4 | 23.34 | — | stock items; Onlineprinters about 1 week |
| **S** | Board-jig bought parts: TME (INGUN probes, Pico 2 H, Debug Probe), DigiKey, welectron, partao | 3 | 25 | 685.53 | — | INGUN KS-050 sockets had 0 in stock at TME on 7 Dec: order first |
| **T** | P2 test kit, EU shops (Thomann, expondo, paulimot, local hardware store) | 3 | 5 | 105.12 | — | stock items, 1-2 weeks |
| **U** | Munbyn EU (box label printer) | 3 | 1 | 69.96 | — | stock item |
| **V** | Eurosender (transit test and field-use shipping) | 4 | 2 | 218.64 | — | booked on the pilot day it is needed |
| **W** | Gasket converter chosen from CAN-RFQ-005 (Stokvis Celix, Marian Europe or Dr. Dietrich Müller) | 1 | 4 | 22.50 | — | from the quote: samples about 2-3 weeks (est); added 8 Dec 2026 |

Waves: **1** at G0, day 0: long lead, scarce or quoted; **2** at G0, once the drawings are released: made parts; **3** at G0: stock items, to arrive by pilot day 1; **4** during the pilot.

## 2. Before any order

- The P1 report is signed and the pending-P1 numbers are filled (G0 items 1-3).
- I have told you the deliverable 2 drawings are released (G0 item 4): only then orders G and H.
- The quotes are back: reducers CAN-RFQ-001, equipment CAN-RFQ-002, foam CAN-RFQ-004 (G0 item 5). I put them into this plan first, so the table you order from has the quoted prices.
- TPS25751DREFR for 7 mainboards is in your JLCPCB account (G0 item 6, D90).
- Order in wave order: A to E on day 0, then B's parts must arrive before F; G and H when released; I to U any time to arrive by pilot day 1; V during the pilot.

**Files from the repo.** Files come from the repo on github.com: open **bmonte777/start-tracker-project**, click through to the folder, click the file, then **Download raw file** (the arrow at the top right). For a whole folder: open it on the repo's front page, click the green **Code** button, then **Download ZIP**, and take the folder out of the ZIP.

**Prices.** EUR before VAT. *parts list @100 × factor* = the 100-head price from the production parts list (6-7 Dec 2026) times the small-lot factor of `p2_pilot.py` (an estimate). The order page or the quote gives the real figure: send it to me and I update the plan and the cost model.

## Order A — Strain-wave set maker chosen from CAN-RFQ-001 (Laifual, Leaderdrive, Homwing or Fenghua)

**Wave 1.** The longest lead time of the pilot (L). Order the day G0 passes, and only from the supplier whose CAN-RFQ-001 samples passed the incoming check. If P0/P1 showed that component sets are not good enough, P2 uses housed LHT units in the P1 cartridge design instead (D87 fall-back): then this order changes and I rewrite it. **Lead time:** from the quote: this is L, the longest lead time of the pilot. **Where:** the supplier's reply to CAN-RFQ-001

**Files:**

- `hardware/production/rfq/reducers/ (the RFQ you sent: its line numbers are quoted below)`

**Steps:**

- **1.** Open the supplier's last reply to CAN-RFQ-001 (Alibaba message or e-mail).
- **2.** Reply with this text, filling in the prices from their quote: "Please confirm a sample order under CAN-RFQ-001: 13 component sets size 17 ratio 100 and 7 component sets size 14 ratio 100 (hollow), with 13 + 7 crossed-roller output bearings as quoted, delivered DAP Lisbon. Please send the proforma invoice with the lead time, and the input-side drawing if not yet sent."
- **3.** If they do not supply the bearings: order 13 RB4010 and 7 RB3010 class P5 crossed-roller bearings from the Yogie listing in the parts list instead (link in the table), same quantities.
- **4.** When the proforma invoice comes, send it to me before paying: I check the part numbers, the ratio, the bore and the delivery terms against the RFQ.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-221 | [Strain-wave component set, hollow, size 17, 100:1 (circular spline, flexspline, wave generator)](https://homwing.en.made-in-china.com/product/OwotUKFbfEGu/China-Harmonic-Drive-Reducer-Component.html) | 13 | — | 2,527.40 | ◆ |
| ST-222 | Strain-wave component set, hollow, size 14, 100:1 | 7 | — | 1,215.06 | ◆ |
| ST-223 | [Crossed-roller output bearing, size 17 set (about 40 x 65 x 10, RB4010 class, P5)](https://yogieindustry.en.made-in-china.com/product/AtkpcGiHvQhO/China-P5-P4-P2-Rb4010-Crossed-Roller-Bearing-Factory-Price-Bearing.html) | 13 | — | 722.09 | ◆ |
| ST-224 | Crossed-roller output bearing, size 14 set (about 30 x 55 x 10, RB3010 class, P5) | 7 | — | 388.82 | ◆ |
| | **Order A** | | | **4,853.37** | |

**Check before paying:** Quantities 13 + 7 sets and 13 + 7 bearings (one spare cartridge of each size). Hollow, ratio 100. **Send me:** The proforma invoice, then the shipping notice.

## Order B — JLCPCB parts account (JLCPCB library + Global Sourcing)

**Wave 1.** The chips JLCPCB places on the 7 mainboards, 19 cartridge boards and 7 battery boards. They must be in your JLCPCB parts account before order F. TPS25751DREFR is scarce (D90): G0 item 6 is to have it in hand already. **Lead time:** library parts at once; sourced parts 2-3 weeks to reach the account (P1 plan); TPS25751DREFR scarce (D90). **Where:** https://jlcpcb.com/parts

**Files:**

- `hardware/electronics/fab/st-501-prod/st-501-prod-bom.csv`
- `hardware/electronics/fab/st-520/st-520-bom.csv`
- `hardware/electronics/fab/st-602/st-602-bom.csv`

**Steps:**

- **1.** Open **jlcpcb.com**, sign in, click your account name, then **Parts Manager**.
- **2.** Library parts (numbers starting with C): click **JLCPCB Parts**, type the number, e.g. `C2150710`, click **Search**, set the quantity from the table and click **Buy** (or **Add to cart**). Do this for every C-number line.
- **3.** Other parts: click **Global Sourcing Parts** (or **Order Parts**), type the part number, e.g. `TPS25751DREFR`, click **Search**, set the quantity and click **Add to cart**. Do this for every line marked Global Sourcing.
- **4.** USB4725-03-C: if Global Sourcing does not find it, buy 14 at DigiKey Portugal (search `USB4725-03-C`) and send them to JLCPCB as consigned parts: in Parts Manager click **Consigned Parts**, then **Add**, and follow the shipping address JLCPCB shows.
- **5.** ITV4030L0815NR (battery-board fuse) is not placed by JLCPCB: buy 7 at DigiKey Portugal with the USB-C sockets if needed; I solder them at S1 (as on P1).
- **6.** Pay. The parts appear under **My Parts Lib** when they reach JLCPCB (2-3 weeks for sourced parts).

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-502 | [Wi-Fi/BLE module ESP32-S3-WROOM-1-N16R8](https://www.lcsc.com/product-detail/C2913202.html) | 7 | C2913202 (ESP32-S3-WROOM-1-N16R8) | 29.90 |  |
| ST-503 | [Motion MCU RP2354A (RP2350A + 2 MB flash, A4 stepping)](https://www.lcsc.com/product-detail/C41378174.html) | 7 | C41378174 (RP2354A) | 9.41 |  |
| ST-504 | [Stepper driver TMC2209-LA](https://www.lcsc.com/product-detail/C2150710.html) | 21 | C2150710 (TMC2209-LA-T, reel; D106) | 40.32 |  |
| ST-505 | [Buck-boost charger BQ25792RQMR](https://www.lcsc.com/product-detail/C2862876.html) | 7 | C2862876 (BQ25792RQMR) | 10.84 |  |
| ST-506 | [USB-C PD controller TPS25751D (port A, sink/source)](https://www.digikey.pt/en/products/detail/texas-instruments/TPS25751DREFR/23028775) | 7 | TPS25751DREFR (Global Sourcing) | 15.62 |  |
| ST-507 | [USB-C PD source controller TPS25752A (port B, camera)](https://www.ti.com/product/TPS25752A/part-details/TPS25752ASRSMR) | 7 | TPS25752ASRSMR (Global Sourcing) | 12.10 |  |
| ST-508 | [Buck-boost converter TPS55288 (port B rail)](https://www.lcsc.com/product-detail/C2864583.html) | 7 | TPS55288RPMR (Global Sourcing) | 14.20 |  |
| ST-509 | [Boost converter TPS61288 (motor rail 16 V / 10 V, D33, D43)](https://www.lcsc.com/product-detail/C5219223.html) | 7 | C5219223 (TPS61288RQQR) | 10.00 |  |
| ST-510 | [3.3 V buck converter TPS62932](https://www.lcsc.com/product-detail/C3032935.html) | 7 | C3032935 (TPS62932DRLR) | 3.61 |  |
| ST-511 | [GNSS module u-blox MAX-M10S](https://www.digikey.pt/en/products/detail/u-blox/MAX-M10S-00B/15712906) | 7 | MAX-M10S-00B (Global Sourcing; MAX-M10M-00B is the D90 alternate) | 83.16 |  |
| ST-513 | [Real-time clock RV-3028-C7 + MS621FE backup cell](https://www.lcsc.com/product-detail/C3019759.html) | 7 | RV-3028-C7 32.768kHz 1ppm TA QC + MS621FE-FL11E (Global Sourcing) | 19.24 |  |
| ST-514 | [IMU LSM6DSV (accelerometer + gyro)](https://www.lcsc.com/product-detail/C5267399.html) | 7 | LSM6DSVTR (Global Sourcing) | 26.54 |  |
| ST-515 | [Magnetometer MMC5983MA](https://www.lcsc.com/product-detail/C404329.html) | 7 | C404329 (MMC5983MA) | 11.09 |  |
| ST-517 | [USB-C receptacle, vertical SMT, sealed IP67: GCT USB4725-03-C + silicone gasket USBTJ-04 (D89, D105)](https://www.digikey.ie/en/products/detail/gct/USB4725-03-C/25576397 ; https://www.digikey.ie/en/products/detail/gct/USBTJ-04/16669071) | 14 | USB4725-03-C (Global Sourcing, or consigned from DigiKey) | 26.38 |  |
| ST-518 | [Tact switch TS-1187A](https://www.lcsc.com/product-detail/C318884.html) | 28 | C318884 (TS-1187A-B-A-B) | 0.34 |  |
| ST-519 | Status LEDs: red, green, blue, 0603 (set of 3) | 7 | C72043 green x2, C2286 red, C72041 blue (in the ST-501 BOM) | 1.51 |  |
| ST-521 | [Magnetic encoder MT6835GT, 21-bit](https://www.lcsc.com/product-detail/C2932578.html) | 19 | C2932578 (MT6835GT-STD-R) | 75.24 |  |
| ST-603 | [Fuel gauge + protector BQ40Z50-R2](https://www.lcsc.com/product-detail/C2845123.html) | 7 | C2845123 (BQ40Z50RSMR-R2) | 8.99 |  |
| ST-604 | [Second-level protector BQ294700 + three-terminal fuse ITV4030L0815NR (2-cell, 15 A)](https://www.lcsc.com/product-detail/C414622.html ; https://www.digikey.pt/en/products/detail/littelfuse-inc/ITV4030L0815NR/11618306) | 7 | C414622 (BQ294700DSGR) + ITV4030L0815NR (DigiKey; Mouser MOQ 5,000) | 26.63 |  |
| | **Order B** | | | **425.12** | |

**Check before paying:** Every line's quantity is for 7 mainboards (6 + 1 spare), 19 cartridge boards (18 + 1) or 7 battery boards. TMC2209 must be C2150710 (reel, D106), MT6835 C2932578 (D84). **Send me:** A screenshot of **My Parts Lib** once everything has arrived.

## Order C — Line equipment, one set (CAN-RFQ-002: Bechtle, Bürklin, RS or keenlab, or the shops listed)

**Wave 1.** The line equipment is bought at G0 (D108), once. Either the CAN-RFQ-002 winner supplies all of it, or you buy the lines from the shops listed (prices read 7 Dec). **Lead time:** from the quote; most lines are stock items. **Where:** hardware/production/rfq/equipment/

**Files:**

- `hardware/production/rfq/equipment/ (the RFQ, the Excel form and the shop list)`

**Steps:**

- **1.** If a CAN-RFQ-002 quote came back: forward it to me; I compare it with the shop prices below and tell you which to accept. Accept by replying to the supplier with their quote number.
- **2.** Otherwise buy line by line from the shops in the table: Open the shop's page from the **Link** column (or search the part number in the shop's search box). Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho). Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide. Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| E01 | [Heat-set insert press with depth stop (S1)](https://shop.inux3d.com/en/3d-printing/178-vlmp-heat-set-insert-press.html) | 1 | INUX3D VLMP heat-set insert press | 79.99 |  |
| E02 | [Soldering iron for the insert press (S1)](https://www.3djake.pt/ruthex/900m-loetkolben) | 1 | ruthex 900M | 39.42 |  |
| E03 | [Insert tips M3, M4, M5 (S1)](https://www.3djake.pt/ruthex/loetspitzen-einschmelzhilfe-set) | 1 | ruthex tip set | 14.22 |  |
| E04 | [Battery spot welder (S1)](https://www.keenlab.de/index.php/product-category/kspot-welder-kit/) | 1 | keenlab kWeld kit + kCap + kSupply + housings | 419.00 |  |
| E05 | DC supply for the spot welder charger (S1) | 1 | any 24 V / 5 A bench adapter | 30.00 |  |
| E06 | [Cell tester (S1)](https://www.akkuteile.de/en/charger/accessories-and-spare-parts/yr-1035-professional-internal-resistance-tester-for-batteries-up-to-100-volts_400012_3540) | 1 | Vapcell YR-1035+ | 50.34 |  |
| E07 | [Pack charger rack: lab supplies (S1)](https://www.reichelt.de/de/en/shop/search/labornetzger%C3%A4t%202%20kan%C3%A4le%2030%20V) | 2 | UNI-T P3305-II | 434.96 |  |
| E08 | [Gauge interface (SMBus) (S1)](https://www.digikey.pt/en/products/detail/texas-instruments/EV2400/2749408) | 1 | Texas Instruments EV2400 | 234.36 |  |
| E09 | [Torque screwdriver, low range (S2-S4)](https://www.voelkner.de/products/229445/Wera-7440-Werkstatt-Drehmoment-Schraubendreher-0.3-1.2-Nm.html) | 1 | Wera 7440 Kraftform (05074700001) | 83.08 |  |
| E10 | [Torque screwdriver, high range (S2-S4)](https://www.alternate.de/Wiha/Drehmoment-Schraubendreher-TorqueVario-S-electric/html/product/1738239) | 1 | Wiha TorqueVario-S 26626, 0.8-5.0 N·m | 114.20 |  |
| E11 | [Torque checker for the daily audit (S2-S4)](https://de.rs-online.com/web/p/drehmomentprufgerate/2522775) | 1 | Gedore CL 10 S Capture Lite (3297896) | 1,057.59 |  |
| E12 | [Arbor press (S2, S3)](https://www.testberichte.de/heimwerkerbedarf/werkstattpressen.html) | 1 | Holzmann DOP 1000 | 53.82 |  |
| E13 | [Belt tension meter (S2)](https://www.gates.com/us/en/knowledge-center/mobile-apps/gates-belt-drive-mobile-app.html) | 1 | Gates phone app (free); Gates Sonic 550C only if the app proves unreliable | 0.00 |  |
| E14 | [Test stand: USB-C load (S5)](https://www.reichelt.com/de/en/shop/product/electronic_load_usb_tester_35_w-243375) | 2 | Joy-IT JT-HD35 | 37.82 |  |
| E15 | [Test stand: USB-PD trigger (S5)](https://www.reichelt.de/de/en/shop/search/usb-pd%20trigger) | 2 | DEBO USB-PD 1 | 17.64 |  |
| E16 | [Test stand: shutter tester (S5)](https://www.reichelt.de/de/en/shop/search/klinkenstecker%202,5%20mm%20stereo) | 2 | Goobay 50457 cable + LEDs, resistors, coin cell, box | 18.68 |  |
| E17 | [Test stand: USB-C PD charger (S5)](https://www.anker.com/es/products/a2663) | 2 | Anker 715 Nano II 65 W (A2663) | 42.96 |  |
| E18 | [Test stand: stud base (S5)](https://www.photospecialist.ie/smallrig-1065-double-head-stud-2pcs-pack-with-3-8-to-3-8-thread) | 2 | ST-903 plate (JLCCNC) + SmallRig 1065 stud | 96.18 |  |
| E19 | [Station laptop (S4, S5)](https://www.pccomponentes.pt/portateis/lenovo/16gb-ram) | 1 | Lenovo V15 G5 IRL, i5-13420H, 16 GB, 512 GB | 603.78 |  |
| E20 | [Label printer (S5)](https://www.reichelt.de/de/en/shop/search/brother%20pt-p) | 1 | Brother PT-P900Wc | 247.90 |  |
| E21 | [Label tape (S5)](https://www.bechtle.com/be/shop/brother-tze-261-36mmx8m-label-tape-white--696152--p) | 5 | Brother TZe-261 | 144.95 |  |
| E22 | [ESD mat and wrist strap (S4)](https://www.reichelt.de/de/en/shop/search/esd%20matte) | 1 | Weller T0051403699 mat set | 70.92 |  |
| E23 | [Barcode / QR scanner (S1)](https://www.bechtle.com/pt-en/shop/zebra-ds2208-sr-scanner-usb-plus-stand-kit--4148403--p) | 1 | Zebra DS2208-SR USB + stand kit | 93.99 |  |
| E26 | [Board label tape (S1)](https://www.bechtle.com/de-en/shop/brother-tze-231-12mmx8m-label-tape-white--683116--p) | 2 | Brother TZe-231 | 23.98 |  |
| | **Order C** | | | **4,009.78** | |

**Check before paying:** 24 lines, EUR 4,010 before VAT at the shop prices. E13 (belt-tension app) is free. E26 is the board-label tape (D119). **Send me:** The quote or the order confirmations.

## Order D — Foam converter chosen from CAN-RFQ-004 (Epoli, Polyformes or GWP) + RAJA boxes

**Wave 1.** The 8 shipping boxes with their foam inserts (D115: one per head + two for the drop and transit tests). **Lead time:** foam from the quote; RAJA boxes from stock. **Where:** hardware/production/rfq/foam/

**Files:**

- `hardware/production/rfq/foam/ (CAN-RFQ-004 and the DXF/STEP files)`
- `hardware/production/packaging/README.md`

**Steps:**

- **1.** Foam: reply to the CAN-RFQ-004 supplier I recommended after the quotes, ordering 8 sets of layers L0-L7 at the quoted price. Send me their order confirmation and the cushion curve if they have not sent it.
- **2.** Boxes: open **raja.pt**, search `CAD4535AES`, set the quantity to 8 (or the smallest pack above 8), **Adicionar ao carrinho**, pay.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-804 | [Shipping box RAJA CAD4535AES (double wall, 450 x 350 x 350) + PE foam insert (8 layers) + 2 labels](https://www.rajapack.pt/caixas-cartao-contentores-caixas-postais/caixas-cartao-caixas-americanas/caixas-cartao-canelado-duplo/caixa-cartao-canelado-duplo-raja-45x35x35cm_skuCAD4535AES.html ; https://www.scatole.com/internal-shaped-foam-studio ; https://de.munbyn.com/products/munbyn-4-x-6-versandetiketten-kit-auf-rolle-fur-paketversand) | 8 | RAJA CAD4535AES + foam insert (CAN-RFQ-004) | 468.24 |  |
| | **Order D** | | | **468.24** | |

**Check before paying:** 8 boxes and 8 foam sets. The foam price in this plan (with the box) is the upper estimate until the quote. **Send me:** Both confirmations.

## Order E — IPX4 spray nozzle, Shenzhen Chuangxin (Made-in-China)

**Wave 1.** The IPX4 test (T12) on head 0002. Comes from China, so it goes out early. **Lead time:** about 2-4 weeks with courier freight (est). **Where:** https://szcx2016.en.made-in-china.com/

**Steps:**

- **1.** Open the listing from the table and click **Contact Now** (or **Send inquiry**).
- **2.** Send: "Please quote 1 hand-held IPX3/IPX4 spray nozzle to IEC 60529 with pressure gauge and removable shield, shipped by courier to Lisbon, Portugal. Please confirm in writing what is included (nozzle, gauge, shield, valve, hose fittings) and the delivery time."
- **3.** Send me the reply; pay only after I have checked what is included.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| kit | [IPX3/IPX4 hand-held spray nozzle with pressure gauge and removable shield, Shenzhen Chuangxin CX-IPX3/4 (USD 500-700, upper end taken; ex China)](https://szcx2016.en.made-in-china.com/product/WjeEhLHcnakN/China-China-Hand-Hold-IEC-60529type-Ipx3-Water-Spraying-Test-Device.html) | 1 | — | 648.20 |  |
| kit | Freight China to Lisbon for the nozzle (courier, about 3 kg) | 1 | — | 60.00 |  |
| | **Order E** | | | **708.20** | |

**Check before paying:** Pressure gauge and removable shield included (the pilot sets the flow by weighing the water, so no flow meter). **Send me:** The seller's reply and the tracking number.

## Order F — JLCPCB boards (PCB + assembly)

**Wave 2.** The production boards for the six heads (7 mainboards rev B, 19 cartridge boards, 7 battery boards) and two ST-934 jig interface boards. Order after the parts of order B are in your account. **Lead time:** 5-7 days + assembly, once the parts of order B are in the account. **Where:** https://jlcpcb.com/

**Files:**

- `hardware/electronics/fab/st-501-prod/: st-501-prod-gerbers.zip, st-501-prod-bom.csv, st-501-prod-cpl.csv`
- `hardware/electronics/fab/st-520/: st-520-gerbers.zip, st-520-bom.csv, st-520-cpl.csv`
- `hardware/electronics/fab/st-602/: st-602-gerbers.zip, st-602-bom.csv, st-602-cpl.csv`
- `hardware/electronics/fab/st-934/: st-934-gerbers.zip, st-934-bom.csv, st-934-cpl.csv`

**Steps:**

- **1.** On jlcpcb.com click **Order now**, then **Add gerber file**, and choose `st-501-prod-gerbers.zip`. Check **Layers** shows 6.
- **2.** ST-501 rev B: **PCB Qty** 10, **PCB Thickness** 1.6, **Surface Finish** ENIG, **Inner Copper Weight** 1 oz (D61), **Via Covering** *Epoxy Filled & Capped* (D51). Leave the rest as offered.
- **3.** Switch **PCB Assembly** on: **Assembly Side** *Both Sides*, **PCBA Qty** 7, **Tooling holes** *Added by JLCPCB*. Click **Next**.
- **4.** Upload the BOM and CPL and click **Process BOM & CPL**. U3, U6, U7, U21, U23, U24, BT1, J3 and J4 must match the parts in your account (J3/J4 = USB4725-03-C). A line with no match: send me a screenshot.
- **5.** On the placement view check that each chip's red pin-1 dot sits on the board's pin-1 mark. **Save to cart**.
- **6.** ST-520: same steps, 2 layers, lead-free HASL, **PCB Qty** 20, **Assembly Side** *Both Sides*, **PCBA Qty** 19. U1 must show C2932578.
- **7.** ST-602: 2 layers, lead-free HASL, **PCB Qty** 10, **PCBA Qty** 7. U1 C2845123, U2 C414622; F1 (the fuse) stays unticked: it is fitted by hand.
- **8.** ST-934: 4 layers, lead-free HASL, **PCB Qty** 5, **PCBA Qty** 2, **Assembly Side** *Top Side*. If LM4040B30 shows short stock, pick LM4040C30IDCKR (C701882) instead: same SC-70 pads, 0.5 % (the station's calibration takes it out).
- **9.** Pay for all four together. Forward me the order confirmation e-mail.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-501 | Mainboard: 6-layer PCB, assembly, passives, small semiconductors, inductors, connectors | 7 | hardware/electronics/fab/st-501-prod/ (rev B, D105) | 184.34 | ◆ |
| ST-520 | Cartridge board: 2-layer PCB, assembly, passives, connectors | 19 | hardware/electronics/fab/st-520/ | 37.28 | ◆ |
| ST-602 | Battery board: 2-layer PCB, assembly, passives, FETs, sense resistor, LEDs, button | 7 | hardware/electronics/fab/st-602/ | 15.88 | ◆ |
| ST-934 | station: ST-934 rev A jig interface board, JLCPCB assembled: two boards (one spare), parts, fees and shipping (st934_cost.py) | 1 | hardware/electronics/fab/st-934/ | 110.26 |  |
| | **Order F** | | | **347.76** | |

**Check before paying:** PCBA 7 / 19 / 7 / 2. The board prices in this plan are estimates (◆ P1, row 17) until the order page shows them. **Send me:** The order confirmation and, later, the shipping notice.

## Order G — JLCCNC machined parts

**Wave 2.** The machined product parts, the jig plates and the fixtures. The product drawings for P2 are the DFM revisions of deliverable 2, released after the P1 report: until then the files listed are the P1 revisions and must not be ordered. **Lead time:** from the instant quote. **Where:** https://jlccnc.com/

**Files:**

- `hardware/fab/cnc/ (P1 revisions: ST-207, 208, 215, 301, 302, 303 rev D, 305, 312 rev D, 313 rev D, 331); the cartridge housings ST-210/211 in aluminium come with deliverable 2`
- `hardware/production/board-jigs/step/ and drawings/ (frame ST-930-1 to -8; jigs ST-931-1 to ST-933-3, ST-932-4)`
- `hardware/production/fixtures/step/ and drawings/ (ST-901 to ST-905)`

**Steps:**

- **1.** Open **jlccnc.com**, click **Instant quote**, drag in the STEP files of one group (product, jigs, fixtures).
- **2.** Product parts: **Material** *Aluminum 6061-T6*; **Surface finish** *Bead blasting + Anodizing, black* (production colour, D88); ST-301 *Hard anodizing*. **Tolerance** *ISO 2768-m* and **Upload 2D drawing** = the matching PDF. **Threads** *Yes, as per drawing*. Quantities from the table.
- **3.** Jig plates ST-931/932/933 -1 to -3: **Material** *POM (Acetal), white or black*, no finish, ISO 2768-m with the PDF. ST-932-4 spindle: *Stainless steel 304*.
- **4.** Frame ST-930-1 to -8: *Aluminum 6061-T6*, *Anodizing, clear*, ISO 2768-m with the PDF; quantities: -4, -5 and -6 two each, the rest one each.
- **5.** Fixtures ST-901 to ST-904: *Aluminum 6061-T6*, *Anodizing, clear*; ST-905: *Stainless steel 304*, no finish.
- **6.** Click **Add to cart**. If the page asks about a thread or a tolerance, send me a screenshot before answering. Pay.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-207 | Motor plate with belt-tension block | 19 | — | 233.41 | ◆ |
| ST-208 | Encoder reference tube, size 17 (azimuth, altitude) | 13 | — | 53.23 | ◆ |
| ST-210 | Cartridge housing, size 14 (roll) | 7 | — | 238.88 | ◆ |
| ST-211 | Cartridge housing, size 17 (azimuth, altitude) | 13 | — | 585.59 | ◆ |
| ST-215 | Encoder reference tube, size 14 (roll) | 7 | — | 28.66 | ◆ |
| ST-301 | Base plate with 3/8in-16 socket | 6 | — | 122.85 | ◆ |
| ST-302 | Wedge lower plate with azimuth fine adjust | 6 | — | 147.42 | ◆ |
| ST-303 | Head base plate (azimuth reducer mount, 3/8in-16 tripod socket) | 6 | — | 163.80 | ◆ |
| ST-305 | Wedge latitude arc with clamp | 12 | — | 163.80 | ◆ |
| ST-312 | Altitude arm | 6 | — | 180.18 | ◆ |
| ST-313 | Roll shelf (L-arm) with clamp seat | 6 | — | 163.80 | ◆ |
| ST-331 | Wedge top plate (removable wedge, D39) | 6 | — | 147.42 | ◆ |
| ST-931-1 | ST-931-1 POM-C plate (JLCCNC) | 1 | — | 32.40 |  |
| ST-931-2 | ST-931-2 POM-C plate (JLCCNC) | 1 | — | 41.66 |  |
| ST-931-3 | ST-931-3 POM-C plate (JLCCNC) | 1 | — | 37.03 |  |
| ST-932-1 | ST-932-1 POM-C plate (JLCCNC) | 1 | — | 32.40 |  |
| ST-932-2 | ST-932-2 POM-C plate (JLCCNC) | 1 | — | 41.66 |  |
| ST-932-3 | ST-932-3 POM-C plate (JLCCNC) | 1 | — | 37.03 |  |
| ST-932-4 | ST-932-4 spindle, 304 (JLCCNC turned) | 1 | — | 13.89 |  |
| ST-933-1 | ST-933-1 POM-C plate (JLCCNC) | 1 | — | 32.40 |  |
| ST-933-2 | ST-933-2 POM-C plate (JLCCNC) | 1 | — | 41.66 |  |
| ST-933-3 | ST-933-3 POM-C plate (JLCCNC) | 1 | — | 37.03 |  |
| ST-930-1 | ST-930-1 base, -2 platen, -3 bridge, -8 upright: 6061 plates, JLCCNC | 1 | — | 152.76 |  |
| ST-930-4/-5 | ST-930-4/-5 pillars (4), -6 stop sleeves (2), -7 coupling: 6061 turned, JLCCNC | 1 | — | 51.84 |  |
| ST-901 | Cartridge assembly nest, size 17 (fixture, S2) | 1 | hardware/production/fixtures/step/ST-901.step | 69.44 | ◆ |
| ST-902 | Cartridge assembly nest, size 14 (fixture, S2) | 1 | hardware/production/fixtures/step/ST-902.step | 64.81 | ◆ |
| ST-903 | Test-stand base plate (fixture, S5) | 2 | hardware/production/fixtures/step/ST-903.step | 74.06 |  |
| ST-904 | Payload dummy rail (Arca-type) (fixture, S5, type tests) | 1 | hardware/production/fixtures/step/ST-904.step | 27.77 |  |
| ST-905 | Payload dummy mass (fixture, S5, type tests) | 1 | hardware/production/fixtures/step/ST-905.step | 41.66 |  |
| | **Order G** | | | **3,058.54** | |

**Check before paying:** Do not order the product parts or ST-901/902 before I tell you the deliverable 2 files are released (◆ P1). Check that the frame's stop sleeves ST-930-6 come as a pair of equal length (84.20 +-0.02). **Send me:** The quote page as a PDF (the instant quote's **Download quote**), then the order confirmation.

## Order H — JLC3DP printed parts (MJF PA12, TPU)

**Wave 2.** The MJF PA12 body, tower, covers, bezels, carriers and pack shells (dyed black, D88), the TPU parts, and the four MJF fixtures. Same rule as order G: product files from deliverable 2 where the part changes. **Lead time:** about 72 h build + shipping (P1 plan). **Where:** https://jlc3dp.com/

**Files:**

- `hardware/cad/stl/ (product parts)`
- `hardware/fab/cnc/ST-310-MJF.step, ST-311-MJF.step (body and tower)`
- `hardware/production/fixtures/stl/ (ST-911, ST-912, ST-913, ST-921)`

**Steps:**

- **1.** Open **jlc3dp.com**, click **Instant quote** and upload the files of the table.
- **2.** MJF parts: **Technology** *MJF*, **Material** *PA12-HP Nylon*, **Color** *Black (dyed)*. Quantities from the table (ST-315 bezel: 8, two for the seal-land squeeze test, D105).
- **3.** ST-316, ST-320, ST-322: **Material** *TPU 95A* (the technology the page offers for it), black.
- **4.** Fixtures ST-911 to ST-921: MJF PA12, grey or black (colour does not matter), quantity 1.
- **5.** Leave the finish as standard, click **Add to cart** and pay. Tell me if any part is far above the table.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-212 | Cartridge rear cover / encoder-board carrier, size 17 | 13 | — | 23.14 | ◆ |
| ST-216 | Cartridge rear cover / encoder-board carrier, size 14 | 7 | — | 12.46 | ◆ |
| ST-217 | Roll cartridge enclosure | 7 | — | 197.82 | ◆ |
| ST-310 | Azimuth body (main housing) | 6 | — | 281.10 | ◆ |
| ST-311 | Tower (altitude housing) | 6 | — | 281.10 | ◆ |
| ST-315 | Front bezel with OLED window | 8 | — | 52.96 | ◆ |
| ST-316 | Button cap | 24 | — | 11.04 | ◆ |
| ST-317 | Battery bay tray | 6 | — | 30.54 | ◆ |
| ST-318 | Battery door with latch | 6 | — | 30.54 | ◆ |
| ST-319 | Top cover with GNSS window | 6 | — | 44.28 | ◆ |
| ST-320 | Cable guide / strain relief | 18 | — | 10.08 | ◆ |
| ST-322 | End-stop bumper | 12 | — | 5.52 | ◆ |
| ST-605 | Pack shell, lower half | 7 | — | 62.37 | ◆ |
| ST-606 | Cell holder (end) | 14 | — | 10.64 | ◆ |
| ST-611 | Pack light pipe + button | 7 | — | 3.57 | ◆ |
| ST-612 | Pack shell, upper half | 7 | — | 58.80 | ◆ |
| ST-911 | Insert-press nest, body, top face up (fixture, S1) | 1 | hardware/production/fixtures/step/ST-911.step | 109.26 |  |
| ST-912 | Insert-press nest, body, bezel face up (fixture, S1) | 1 | hardware/production/fixtures/step/ST-912.step | 89.93 |  |
| ST-913 | Insert-press nest, tower, wall face up (fixture, S1) | 1 | hardware/production/fixtures/step/ST-913.step | 141.54 |  |
| ST-921 | Pack welding nest (fixture, S1) | 1 | hardware/production/fixtures/step/ST-921.step | 15.64 |  |
| | **Order H** | | | **1,472.33** | |

**Check before paying:** Body and tower 6 each. MJF prices are per gram, so the estimate is close; the real figure is in the cart (◆ P1 row 17). **Send me:** The cart total or the order confirmation.

## Order I — StepperOnline, Germany warehouse

**Wave 3.** Motors for 19 cartridges (18 + 1 spare of each size). **Lead time:** ships within 24 h from the DE warehouse (P1 plan). **Where:** https://www.omc-stepperonline.com/

**Steps:**

- **1.** Open the motor page from the table, choose the **Germany** warehouse (DE), set the quantity, **Add to cart**.
- **2.** Repeat for the second motor. Pay.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-203 | [Stepper motor NEMA 17, 1.8 deg, 42 N.cm, 1.5 A, 38 mm (altitude, roll)](https://www.omc-stepperonline.com/e-series-nema-17-bipolar-42ncm-59-49oz-in-1-5a-42x42x38mm-4-wires-w-1m-cable-connector-17he15-1504s) | 13 | 17HE15-1504S | 58.03 |  |
| ST-214 | [Stepper motor NEMA 17, 1.8 deg, 59 N.cm, 2.0 A, 48 mm (azimuth)](https://www.omc-stepperonline.com/nema-17-bipolar-59ncm-84oz-in-2a-42x48mm-4-wires-w-1m-cable-connector-17hs19-2004s1) | 7 | 17HS19-2004S1 | 62.41 |  |
| | **Order I** | | | **120.44** | |

**Check before paying:** 13 x 17HE15-1504S (altitude, roll + spares), 7 x 17HS19-2004S1 (azimuth + spare). **Send me:** The order confirmation.

## Order J — Pulleys, belts and pins (Misumi Europe; Gates belt distributor)

**Wave 3.** Pulleys, belts, magnets and the wedge pins. The 60T pulley (ST-205) is bored to the set maker's input drawing: its price and its order wait on that drawing (◆ P1, row 18). **Lead time:** stock items, 1-2 weeks (est); the 60T pulley is made to the set maker's drawing. **Where:** https://eu.misumi-ec.com/

**Files:**

- `hardware/bom/production-parts-list.csv (the Supplier and Source columns)`

**Steps:**

- **1.** Open the shop's page from the **Link** column (or search the part number in the shop's search box).
- **2.** Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho).
- **3.** Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide.
- **4.** Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model.
- **5.** ST-205: do not order until I send its drawing; it may go to JLCCNC instead (order G).

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-204 | [GT2 pulley 20T, 9 mm belt, bore 5 mm, 2 x M4 set screws (2 mm key), TIR <= 0.03](https://ycgear.en.made-in-china.com/product/LslEtmQjOgkv/China-20-Teeth-5mm-Bore-Gt2-Timing-Belt-Pulley-Aluminum-Synchronous-Pulley.html) | 19 | — | 38.08 |  |
| ST-205 | GT2 pulley 60T, 9 mm belt, hollow bore, TIR <= 0.03 | 19 | — | 62.24 | ◆ |
| ST-206 | [Timing belt 2GT, 200 or 202 mm closed loop (100 or 101 teeth), 9 mm wide (D132)](https://www.zoro.com/gates-timing-belt-200-2mgt-09-200-2mgt-09/i/G916211795/) | 19 | Gates 2MGT 9 mm, 200 or 202 mm (D132) | 215.00 |  |
| ST-209 | Encoder magnet, dia 6 x 2.5, diametric, N35SH | 19 | — | 10.49 |  |
| ST-304 | Wedge hinge pin, dia 8 h6 x 80, ends tapped M3 | 6 | — | 16.38 | ◆ |
| ST-306 | Azimuth fine-adjust knurled screw, Ganter GN 421-M5-25-NI | 12 | — | 26.06 |  |
| ST-308 | Latitude clamp knob, Ganter GN 421-M5-15-NI | 12 | — | 26.06 |  |
| ST-309 | Latitude tangent screw, knurled thumb screw DIN 464 M3 x 20, stainless A1 | 6 | — | 3.60 |  |
| ST-333 | Dowel pin 4 m6 x 10, stainless | 12 | — | 2.16 |  |
| | **Order J** | | | **400.07** | |

**Check before paying:** 19 of each pulley and belt (6 x 3 + 1 spare cartridge). **Send me:** The order confirmations.

## Order K — Simply Bearings (V-rings, O-ring)

**Wave 3.** V-rings for azimuth (VA-75) and altitude and roll (VA-65 = V-65A, D104), and the roll O-ring. **Lead time:** stock items, about 1 week (est). **Where:** https://simplybearings.co.uk/

**Steps:**

- **1.** Open the shop's page from the **Link** column (or search the part number in the shop's search box).
- **2.** Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho).
- **3.** Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide.
- **4.** Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-213 | [V-ring VA-75, NBR (azimuth, on ST-303)](https://simplybearings.co.uk/shop/p515247/VA75-FKM-Rubber-V-Ring-For-Shafts-73-78mm/product_info.html) | 7 | VA75 (NBR) | 61.00 |  |
| ST-218 | [V-ring VA-65, NBR (altitude, on the arm seat ring; same seal as ST-219, D95)](https://simplybearings.co.uk/shop/p515245/VA65-FKM-Rubber-V-Ring-For-Shafts-63-68mm/product_info.html) | 7 | VA65 (NBR) = V-65A | 34.55 |  |
| ST-219 | [V-ring VA-65, NBR (roll, on the shelf)](https://simplybearings.co.uk/shop/p515245/VA65-FKM-Rubber-V-Ring-For-Shafts-63-68mm/product_info.html) | 7 | VA65 (NBR) = V-65A | 34.55 |  |
| ST-329 | O-ring 80 x 2, NBR 70 (roll enclosure on the cartridge sleeve) | 8 | O-ring 80 x 2 NBR 70 | 1.80 |  |
| | **Order K** | | | **131.90** | |

**Check before paying:** NBR, not FKM (the listing links show FKM; pick NBR on the page). **Send me:** The confirmation.

## Order L — RS Portugal (O-ring cord for the D98 seals, RTV silicone, thread locker and grease)

**Wave 3.** 3.0 mm NBR 70 cord for the D98 cord seals (cut to length and joined at S3), RTV silicone for the pack connector, Loctite and grease. **Lead time:** stock items, 1-3 days. **Where:** https://pt.rs-online.com/

**Steps:**

- **1.** Open the shop's page from the **Link** column (or search the part number in the shop's search box).
- **2.** Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho).
- **3.** Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide.
- **4.** Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model.
- **5.** Cord: two 8.5 m reels of RS PRO 159-1490 cover all 8 heads' cord seals (the rows ST-323, ST-324 and ST-328 are the same cord; buy the reels, not 24 pieces). Add Loctite 406 to join the ends.
- **6.** RTV: one 82.8 ml tube of Momentive RTV162 (ST-614) is enough for every pilot pack.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-323 | [Gasket, body to tower](https://pt.rs-online.com/web/p/o-ring-cords/1591490) | 8 | RS PRO 159-1490 (3 mm NBR cord, 8.5 m reel) | 2.64 |  |
| ST-324 | Gasket, top cover | 8 | RS PRO 159-1490 (3 mm NBR cord, 8.5 m reel) | 2.76 |  |
| ST-328 | Gasket, roll enclosure | 8 | RS PRO 159-1490 (3 mm NBR cord, 8.5 m reel) | 2.04 |  |
| ST-614 | [Neutral-cure RTV silicone round the pack connector ST-608 (Momentive RTV162 class), per pack](https://buerklin.com/en/p/momentive/sealants-potting-compounds/rtv-162-weiss-83ml/12L698) | 7 | Momentive RTV162, 82.8 ml tube | 0.84 |  |
| ST-708 | Thread locker and grease (per head) | 8 | — | 5.52 |  |
| | **Order L** | | | **13.80** | |

**Check before paying:** 2 reels of cord and 1 tube of RTV162; the per-gasket rows are for the cost model only. **Send me:** The confirmation.

## Order M — Accu (stainless screws and washers) and Fastener Express (7075 screws)

**Wave 3.** Screws and washers for six heads + 20 % (stainless at Accu, 7075 aluminium at Fastener Express). **Lead time:** Accu 1-3 days; Fastener Express from the USA, 1-2 weeks (est). **Where:** https://accu-components.com/

**Files:**

- `hardware/bom/production-parts-list.csv`

**Steps:**

- **1.** Open the shop's page from the **Link** column (or search the part number in the shop's search box).
- **2.** Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho).
- **3.** Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide.
- **4.** Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-710 | Screw ISO 4762 M3 x 6, stainless A2 | 15 | — | 0.67 |  |
| ST-711 | Screw ISO 4762 M3 x 8, stainless A2 | 101 | — | 4.54 |  |
| ST-712 | Screw ISO 4762 M3 x 10, stainless A2 | 116 | — | 5.22 |  |
| ST-713 | Screw ISO 4762 M3 x 12, stainless A2 | 195 | — | 8.77 |  |
| ST-714 | Screw ISO 4762 M3 x 16, stainless A2 | 137 | — | 8.22 |  |
| ST-715 | Screw ISO 4762 M3 x 30, stainless A2 | 72 | — | 5.40 |  |
| ST-716 | Screw ISO 4762 M3 x 45, aluminium 7075-T6 | 58 | — | 39.15 |  |
| ST-717 | Screw ISO 4762 M3 x 50, aluminium 7075-T6 | 173 | — | 116.78 |  |
| ST-720 | Screw ISO 7380 M3 x 5, stainless A2 | 15 | — | 0.90 |  |
| ST-721 | Screw ISO 7380 M3 x 6, stainless A2 | 116 | — | 6.96 |  |
| ST-722 | Screw ISO 7380 M3 x 8, stainless A2 | 101 | — | 6.06 |  |
| ST-723 | Screw ISO 7380 M3 x 10, stainless A2 | 130 | — | 7.80 |  |
| ST-724 | Screw ISO 7380 M3 x 12, stainless A2 | 44 | — | 2.64 |  |
| ST-730 | Screw ISO 4762 M4 x 16, stainless A2 | 29 | — | 2.61 |  |
| ST-732 | Screw ISO 7380 M4 x 10, stainless A2 | 29 | — | 2.61 |  |
| ST-733 | Screw ISO 7380 M4 x 12, stainless A2 | 29 | — | 2.61 |  |
| ST-740 | Screw ISO 7380 M5 x 12, stainless A2 | 44 | — | 5.94 |  |
| ST-741 | Screw ISO 7380 M5 x 16, stainless A2 | 29 | — | 4.35 |  |
| ST-750 | Washer ISO 7089 M3, stainless A2 | 87 | — | 1.30 |  |
| ST-751 | Washer ISO 7093 M3, stainless A2 | 15 | — | 0.22 |  |
| ST-752 | Washer ISO 7089 M5, stainless A2 | 15 | — | 0.22 |  |
| | **Order M** | | | **232.97** | |

**Check before paying:** Round each quantity up to the shop's pack size. **Send me:** Both confirmations.

## Order N — 3DJake Portugal (Ruthex heat-set inserts)

**Wave 3.** Heat-set inserts for the MJF parts (pressed with E01/E02 at S1). **Lead time:** stock items, 1-3 days. **Where:** https://www.3djake.pt/

**Steps:**

- **1.** Open the shop's page from the **Link** column (or search the part number in the shop's search box).
- **2.** Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho).
- **3.** Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide.
- **4.** Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-760 | Heat-set insert M3 (Ruthex M3 standard), brass | 569 | Ruthex M3 standard | 22.76 |  |
| ST-761 | Heat-set insert M4 (Ruthex M4 standard), brass | 87 | Ruthex M4 standard | 6.09 |  |
| ST-762 | Heat-set insert M5 (Ruthex M5 standard), brass | 44 | Ruthex M5 standard | 4.84 |  |
| | **Order N** | | | **33.69** | |

**Check before paying:** Packs of 100: M3 6 packs, M4 1, M5 1. **Send me:** The confirmation.

## Order O — Camera hardware: Arca clamp, bushings, coin screws, bubble levels

**Wave 3.** Arca clamps (Sunwayfoto DDC-60i), 3/8"-16 bushings, coin screws, bubble levels. **Lead time:** stock items, 1-2 weeks (est); shop picked at G0.

**Steps:**

- **1.** I name the shop for these at G0 (prices are the parts-list figures).
- **2.** Open the shop's page from the **Link** column (or search the part number in the shop's search box).
- **3.** Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho).
- **4.** Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide.
- **5.** Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-307 | 3/8in-16 stainless thread bushing | 12 | — | 19.58 |  |
| ST-314 | [Arca-Swiss clamp, 60 mm, screw knob (Sunwayfoto DDC-60i)](https://sunwayfoto.com/collections/qr-clamps) | 6 | Sunwayfoto DDC-60i | 201.60 |  |
| ST-321 | Bubble level, dia 12 | 6 | — | 6.55 |  |
| ST-330 | Clamp screw 3/8in-16 x 12, coin slot, stainless | 6 | — | 4.32 |  |
| ST-332 | Wedge screw 3/8in-16 x 10, coin slot, stainless | 6 | — | 4.32 |  |
| | **Order O** | | | **236.37** | |

**Check before paying:** 6 clamps; 12 bushings. **Send me:** The confirmations.

## Order P — Loose electronics: GNSS antenna, OLED, harness parts, shutter jack

**Wave 3.** Parts that are not on a board: GNSS antenna, OLED module, the JST harness parts, the shutter jack, the OLED window. **Lead time:** stock items, 1-2 weeks (est).

**Files:**

- `hardware/electronics/ harness purchase list (as for P1)`

**Steps:**

- **1.** Same shops as the P1 order (order plan wave 3), six heads' worth.
- **2.** Open the shop's page from the **Link** column (or search the part number in the shop's search box).
- **3.** Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho).
- **4.** Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide.
- **5.** Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-326 | OLED window, clear PC 38 x 22 x 1 mm | 6 | — | 2.16 |  |
| ST-512 | GNSS active patch antenna 25 x 25 mm with U.FL lead | 6 | — | 13.10 |  |
| ST-516 | [OLED display 1.3 in, 128 x 64, SH1106, I2C](https://tcclcd.en.made-in-china.com/product/RSjxoIAhXsrD/China-4-Pin-128X64-White-OLED-Module-Sh1106-Driver-1-3-Inch-Graphic-LCD-Display.html) | 6 | — | 21.31 |  |
| ST-530 | Axis harness, JST-GH 15-way (190 / 280 / 680 mm) | 18 | — | 49.03 |  |
| ST-531 | Power and battery-bay harness | 6 | — | 13.10 |  |
| ST-532 | Shutter port: 2.5 mm jack + 2 optocouplers | 6 | — | 9.79 |  |
| | **Order P** | | | **108.49** | |

**Check before paying:** OLED pin order VCC-GND-SCL-SDA ("VGSS"). **Send me:** The confirmations.

## Order Q — NKON (cells, nickel strip) and the blade connectors

**Wave 3.** 28 cells for 7 packs, nickel strip, and the blade connectors (no part number yet: I choose it before G0; ST-922 waits on it too). **Lead time:** cells from stock (EU); connectors: part number first. **Where:** https://www.nkon.nl/

**Steps:**

- **1.** Open the shop's page from the **Link** column (or search the part number in the shop's search box).
- **2.** Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho).
- **3.** Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide.
- **4.** Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-601 | [Li-ion cell Molicel INR-21700-P50B](https://thebatteryshop.eu/Molicel-INR21700-P50B-Li-Ion-battery-cell) | 28 | Molicel INR-21700-P50B | 150.86 |  |
| ST-607 | Nickel strip set | 7 | — | 6.13 |  |
| ST-608 | Battery blade connector, pack side, 5-way | 7 | — | 15.29 |  |
| ST-609 | Battery blade connector, head side, 5-way | 7 | — | 15.29 |  |
| | **Order Q** | | | **187.57** | |

**Check before paying:** Molicel P50B, one lot. The cells are matched within 30 mV at S1. **Send me:** The confirmation.

## Order R — Accessories in the box: hex keys, USB-C cables, quick-start cards, QR labels

**Wave 3.** What goes in each box: hex keys, USB-C cable, quick-start card, QR labels. **Lead time:** stock items; Onlineprinters about 1 week.

**Files:**

- `hardware/production/packaging/quick-start-card.pdf`

**Steps:**

- **1.** Quick-start card: **onlineprinters.pt**, *Postcards A6*, 4/4 colour, 300 g/m², upload the PDF, quantity 50 (smallest run).
- **2.** Open the shop's page from the **Link** column (or search the part number in the shop's search box).
- **3.** Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho).
- **4.** Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide.
- **5.** Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-801 | Hex key set 2 / 2.5 / 3 mm | 6 | — | 8.16 |  |
| ST-802 | USB-C cable, 1 m, 60 W | 6 | — | 10.92 |  |
| ST-803 | QR label set (maintenance guide links) | 6 | — | 2.16 |  |
| ST-805 | [Quick-start card A6, 4/4 colour, 300 gsm](https://www.onlineprinters.ie/p/postcards-a6) | 6 | — | 2.10 |  |
| | **Order R** | | | **23.34** | |

**Check before paying:** 6 of each, 50 cards. **Send me:** The confirmations.

## Order S — Board-jig bought parts: TME (INGUN probes, Pico 2 H, Debug Probe), DigiKey, welectron, partao

**Wave 3.** Probes, sockets, the Pico 2 H, Debug Probe, USB-UART and the Korad supply for the board-test station (D113). **Lead time:** INGUN KS-050 sockets had 0 in stock at TME on 7 Dec: order first. **Where:** https://www.tme.eu/pt/

**Files:**

- `hardware/production/board-jigs/board-jigs-cost.csv`

**Steps:**

- **1.** TME first: open **tme.eu/pt**, search each INGUN number, set the quantity, **Add to cart**; the KS-050 sockets were out of stock on 7 Dec: if still out, put them on back-order and tell me.
- **2.** Open the shop's page from the **Link** column (or search the part number in the shop's search box).
- **3.** Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho).
- **4.** Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide.
- **5.** Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-931 | [ST-931: INGUN GKS-050 214 050 A 2000](https://www.tme.eu/pt/details/gks-050-0002/) | 15 | — | 48.45 |  |
| ST-931 | [ST-931: INGUN GKS-100 214 130 A 2000](https://www.tme.eu/pt/details/gks-100-0008/test-probes/ingun/gks-100-214-130-a-2000/) | 23 | — | 64.63 |  |
| ST-931 | [ST-931: INGUN GKS-100 306 300 A 3000](https://www.tme.eu/pt/details/gks-100-0244/test-probes/ingun/gks-100-306-300-a-3000/) | 3 | — | 7.89 |  |
| ST-931 | [ST-931: INGUN KS-050 30 E08](https://www.tme.eu/pt/details/ks-05030e08/) | 12 | — | 23.52 |  |
| ST-931 | [ST-931: INGUN KS-100 30 G](https://www.tme.eu/pt/details/ks-10030g/test-probe-sockets/ingun/ks-100-30-g/) | 21 | — | 12.81 |  |
| ST-931 | ST-931: Tooling pins ISO 8734 3 m6 x 10, PU pads, hook-up wire, connector to ST-934 | 1 | — | 10.00 |  |
| ST-932 | [ST-932: INGUN GKS-050 214 050 A 2000](https://www.tme.eu/pt/details/gks-050-0002/) | 11 | — | 35.53 |  |
| ST-932 | [ST-932: INGUN KS-050 30 E08](https://www.tme.eu/pt/details/ks-05030e08/) | 9 | — | 17.64 |  |
| ST-932 | ST-932: Tooling pins ISO 8734 3 m6 x 10, PU pads, hook-up wire, connector to ST-934 | 1 | — | 10.00 |  |
| ST-933 | [ST-933: INGUN GKS-050 214 050 A 2000](https://www.tme.eu/pt/details/gks-050-0002/) | 5 | — | 16.15 |  |
| ST-933 | [ST-933: INGUN GKS-100 214 130 A 2000](https://www.tme.eu/pt/details/gks-100-0008/test-probes/ingun/gks-100-214-130-a-2000/) | 4 | — | 11.24 |  |
| ST-933 | [ST-933: INGUN GKS-100 306 300 A 3000](https://www.tme.eu/pt/details/gks-100-0244/test-probes/ingun/gks-100-306-300-a-3000/) | 5 | — | 13.15 |  |
| ST-933 | [ST-933: INGUN KS-050 30 E08](https://www.tme.eu/pt/details/ks-05030e08/) | 4 | — | 7.84 |  |
| ST-933 | [ST-933: INGUN KS-100 30 G](https://www.tme.eu/pt/details/ks-10030g/test-probe-sockets/ingun/ks-100-30-g/) | 7 | — | 4.27 |  |
| ST-933 | ST-933: Tooling pins ISO 8734 3 m6 x 10, PU pads, hook-up wire, connector to ST-934 | 1 | — | 10.00 |  |
| ST-930 | [ST-930: Destaco 603-M straight-line toggle clamp, 31.8 mm stroke, 2,670 N (Partao, in stock)](https://partao.com/destaco-de603m-clamp-destaco.html) | 1 | — | 74.37 |  |
| ST-930 | [ST-930: Linear ball bushing LMF12UU, round flange (DHM 04050403)](https://www.dhm-online.com/en/linear-bushings-with-round-flange/315-round-flange-linear-bearing-lmf12uu.html) | 2 | — | 9.76 |  |
| ST-930 | [ST-930: Guide post 12 h6 x 165, hardened and ground, M6 both ends (cncshop.at, cut to length)](https://www.cncshop.at/Linearwelle-Praezisionswelle-O-12-mm-gehaertet-millimetergenauer-Zuschnitt) | 2 | — | 24.00 |  |
| ST-930 | ST-930: Hex standoffs M4 female-female 30 mm (4) and 25 mm (4), brass; shims 0.1 mm | 1 | — | 8.00 |  |
| ST-930 | ST-930: Screws ISO 10642 / 4762 M4-M6, dowels ISO 8734 6 m6 x 8 (6) and x 20 (2), M8 stud DIN 976-1 (length in the frame check) with three M8 nuts ISO 4032, PU 90A washer, 4 rubber feet M6 | 1 | — | 15.00 |  |
| station | [station: Raspberry Pi Pico 2 H SC1632 (plugs into ST-934's sockets)](https://www.tme.eu/lu/en/details/sc1632/raspberry-pi-embedded/raspberry-pi/raspberry-pi-pico-2-h/) | 1 | — | 5.36 |  |
| station | [station: Raspberry Pi Debug Probe SC0889 (SWD to the RP2354A)](https://www.tme.eu/pt/details/sc0889/) | 1 | — | 11.11 |  |
| station | [station: Pololu 1317 CP2102N USB-UART with DTR + RTS (ESP32 auto-boot)](https://www.digikey.pt/en/products/detail/pololu/1317/18069949) | 1 | — | 13.27 |  |
| station | station: Korad KA3305P two-channel programmable supply, USB (board power; in series = the ST-602 cell simulator) | 1 | — | 217.65 |  |
| ST-922 | Pack blade adapter (fixture, S1) | 1 | specification only | 13.89 |  |
| | **Order S** | | | **685.53** | |

**Check before paying:** Probe counts per jig as in board-jigs-cost.csv. **Send me:** The confirmations.

## Order T — P2 test kit, EU shops (Thomann, expondo, paulimot, local hardware store)

**Wave 3.** Stand, clamp, scale, hose and feeler gauges for T12, MASS and SEAL. **Lead time:** stock items, 1-2 weeks.

**Steps:**

- **1.** Open the shop's page from the **Link** column (or search the part number in the shop's search box).
- **2.** Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho).
- **3.** Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide.
- **4.** Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| kit | [Light stand Millenium LST-250 (1.25-2.60 m) to hold the nozzle 300-500 mm from the head](https://thomann.pt/millenium_lichtstativ_lst250.htm) | 1 | — | 23.58 |  |
| kit | [Manfrotto 035 Super Clamp (13-55 mm jaw; the nozzle handle is a 28 mm tube)](https://thomann.pt/manfrotto_035.htm) | 1 | — | 15.77 |  |
| kit | Garden hose 15 m, quick couplings, 20 L bucket, inline mesh filter | 1 | — | 30.00 |  |
| kit | [Parcel scale Steinberg SBS-PT-40/1, 40 kg / 1 g (head, wedge, pack, boxed unit; nozzle flow check)](https://www.expondo.pt/steinberg-systems-balanca-de-pacotes-digital-40-kg-1g-basic-lcd-externo-10030135) | 1 | — | 33.33 |  |
| kit | [Feeler gauge set, 20 blades 0.05-1.00 mm (USB-C seal-land squeeze, D105)](https://www.paulimot.de/en-gb/set-of-20-feeler-gauges-measuring-range-0.05-1.00-mm) | 1 | — | 2.44 |  |
| | **Order T** | | | **105.12** | |

**Check before paying:** The fan, anemometer, heated box and logger come from the P1 order (D120): not here. **Send me:** The confirmations.

## Order U — Munbyn EU (box label printer)

**Wave 3.** Prints the 100 x 150 mm box labels at S6. **Lead time:** stock item. **Where:** https://de.munbyn.com/

**Steps:**

- **1.** Open the shop's page from the **Link** column (or search the part number in the shop's search box).
- **2.** Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho).
- **3.** Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide.
- **4.** Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| tool | [Box label printer Munbyn RW403B (4 in, 203 dpi)](https://de.munbyn.com/products/munbyn-403b-thermodrucker-black) | 1 | RW403B | 69.96 |  |
| | **Order U** | | | **69.96** | |

**Check before paying:** RW403B, EU plug. **Send me:** The confirmation.

## Order V — Eurosender (transit test and field-use shipping)

**Wave 4.** Transit test for 0002 (pilot step D) and field use of 0004-0006 (step E). **Lead time:** booked on the pilot day it is needed. **Where:** https://www.eurosender.com/

**Steps:**

- **1.** On the day: open **eurosender.com**, enter Lisbon and the destination, 1 package, 10 kg, 45 x 35 x 30 cm (the RAJA box), pick the cheapest door-to-door offer, pay.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ship | [Transit test: CAN-P2-0002 boxed, Portugal to Germany and back (Eurosender 10 kg, 2 x EUR 27.33)](https://www.eurosender.com/) | 1 | — | 54.66 |  |
| ship | [Field use (D117): heads 0004-0006 boxed to three users and back, at the same Eurosender 10 kg rate (6 x EUR 27.33, est: EU addresses)](https://www.eurosender.com/) | 1 | — | 163.98 |  |
| | **Order V** | | | **218.64** | |

**Check before paying:** Book the return leg at the same time. **Send me:** The tracking numbers.

## Order W — Gasket converter chosen from CAN-RFQ-005 (Stokvis Celix, Marian Europe or Dr. Dietrich Müller)

**Wave 1.** The die-cut silicone foam gaskets: bezel ST-327, door ST-325 (D126, D128) and pack ST-610 (D129), and the pack window overlay ST-613 (D130). **Lead time:** from the quote: samples about 2-3 weeks (est); added 8 Dec 2026. **Where:** hardware/production/rfq/gaskets/

**Files:**

- `hardware/production/rfq/gaskets/ (CAN-RFQ-005 and the DXF/STEP files)`
- `hardware/production/drawings/ST-613-rev-A.pdf`

**Steps:**

- **1.** Gaskets: reply to the CAN-RFQ-005 supplier I recommended after the quotes, ordering 10 sets (line S of the RFQ) at the quoted price. Ask them to measure the sheet thickness (1.6 +-0.25).
- **2.** Overlay ST-613: ask the same converter whether it also prints and cuts it; if not, I name a label printer at G0.

| ID | Item | Qty | Part no. / file | EUR | ◆ P1 |
|---|---|---|---|---|---|
| ST-325 | [Gasket, battery door](https://www.silex.co.uk/shop/sheeting/ht800-flame-retardant-silicone-sponge-sheet/) | 6 | ST-325 rev D, die-cut HT-800 1.6 (CAN-RFQ-005, hardware/production/drawings/ST-325-rev-D.dxf) | 4.32 |  |
| ST-327 | [Gasket, bezel](https://www.silex.co.uk/shop/sheeting/ht800-flame-retardant-silicone-sponge-sheet/) | 6 | ST-327 rev D, die-cut HT-800 1.6 (CAN-RFQ-005, hardware/production/drawings/ST-327-rev-D.dxf) | 6.84 |  |
| ST-610 | [Pack seal, die-cut silicone foam HT-800 1.6 (rev D; D129)](https://www.silex.co.uk/shop/sheeting/ht800-flame-retardant-silicone-sponge-sheet/) | 7 | ST-610 rev D, die-cut HT-800 1.6 (CAN-RFQ-005, hardware/production/drawings/ST-610-rev-D.dxf) | 6.30 |  |
| ST-613 | Pack light-pipe window overlay, printed polyester 0.21 with adhesive (rev A) | 7 | ST-613 rev A overlay (hardware/production/drawings/ST-613-rev-A.dxf) | 5.04 |  |
| | **Order W** | | | **22.50** | |

**Check before paying:** 10 sets of three gaskets; 10 overlays. Prices in this plan are the cost-model estimates until the quote. **Send me:** The order confirmation and the thickness they measured.

## Why the ◆ P1 lines are pending

- **G0 item 4: drawing revised after the P1 report (deliverable 2); small-lot price from the P1 JLCCNC invoice (row 17)** — ST-207, ST-208, ST-210, ST-211, ST-215, ST-301, ST-302, ST-303, ST-304, ST-305, ST-312, ST-313, ST-331
- **pockets re-cut from the deliverable 2 housing drawing (after P1)** — ST-901, ST-902
- **row 17: board price from the P1 JLCPCB invoice (small-lot factor 1.8 is an estimate)** — ST-501, ST-520, ST-602
- **row 17: first real MJF/TPU price with the P1 JLC3DP invoice; files from deliverable 2 where the part changes (D98 grooves)** — ST-212, ST-216, ST-217, ST-310, ST-311, ST-315, ST-316, ST-317, ST-318, ST-319, ST-320, ST-322, ST-605, ST-606, ST-611, ST-612
- **row 18: bored to the set maker's input drawing (D85)** — ST-205
- **rows 1, 18: P0 M3 and the P1 report decide component sets or the housed fall-back; sample price from CAN-RFQ-001** — ST-221, ST-222, ST-223, ST-224

## Sources

Every price and link comes from a file in the repo, each with its own sources and reading date: `hardware/bom/production-parts-list.csv` (6-7 Dec 2026), `tools/production/equipment_rfq.py` (7 Dec), `hardware/production/board-jigs/board-jigs-cost.csv` (7 Dec), `hardware/production/fixtures/fixtures.csv` (7 Dec), `tools/production/p2_pilot.py` (test kit and shipping, 7 Dec). New this time: the O-ring cord, [RS PRO 159-1490](https://pt.rs-online.com/web/p/o-ring-cords/1591490) (3 mm NBR, 8.5 m reel; read 7 Dec 2026, also listed by [Rubix](https://uk.rubix.com/en/o-ring-cord/p-G1530022130) and [Polymax](https://www.polymax.co.uk/nbr-cord-3-mm-dia-70-shore-a) per metre). Generated by `tools/production/p2_order_plan.py`.
