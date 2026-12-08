# Scarce chips for P0/P1: sourcing search (8 Dec 2026)

Three chips on the P0+P1 order lines showed no stock at LCSC or DigiKey on 8 Dec 2026: **TPS25751DREFR** (ST-506, 2 pcs), **MT6835GT-STD-R** (ST-521, 5 pcs) and **RV-3028-C7** (ST-513, 2 pcs). This page records the search of every franchised distributor and the makers' own stores, done for **D134**, the broker exception for the prototypes.

D134 allows a broker for these prototype pieces only, and only if this search, repeated when the order goes in, finds no franchised stock. Broker parts get an incoming check and are proven at bring-up; see the bring-up companion, section "Chips bought from a broker (D134, prototypes only)". P2 and production keep D90: franchised sources only.

**How it was read.** Many distributor sites refuse automated reading: Mouser, Farnell, Newark, RS, Arrow, Rutronik, Future, Avnet, Octopart and OEMsecrets. Each figure below says how it was read: **page** (read directly), **feed** (the shop's own product-data feed), **snippet** (search-engine text, possibly old) or **via** another site (Findchips, OEMsTrade). Aggregator stock without a date that contradicts a live page is left out.

## Result in one table

| Chip | Franchised stock found today | Best genuine route | Broker, only under D134 | What it blocks |
|---|---|---|---|---|
| TPS25751DREFR | None verified. Mouser's page could not be read: 78 on 1 Nov, 12,000 due 15 Jan 2027 | Mouser: buy if in stock, else backorder 2 against 15 Jan 2027 | HS-Electronik or HQ Online, by quote | P1 only (P0 runs from the bench supply) |
| MT6835GT-STD-R | None | Samples from MagnTek and Ineltek; LCSC stock alert (it restocks now and then) | **Win Source**, 28,430 shown, USD 1.40–1.80 | **P0**: the cartridge board needs it |
| RV-3028-C7 | None | **Micro Crystal free samples** (5 pcs + demoboard), from the maker | Component Stockers (QC) or Unikey (QA) | Nothing for P0 (U23 may stay empty, D83) |

## TPS25751DREFR (ST-501 U3; WQFN-38 REF, 6 × 4 mm)

| Source | Type | Stock | Price | Date / lead time | How read |
|---|---|---|---|---|---|
| [TI.com store](https://www.ti.com/product/TPS25751/part-details/TPS25751DREFR) | Maker | Out of stock | — | — | page |
| [DigiKey](https://www.digikey.com/en/products/detail/texas-instruments/TPS25751DREFR/23028775) | Franchised | 0 | USD 3.39 @1, 2.543 @10, 2.0996 @100 (EUR 3.01 / 2.257 / 1.8638 on .pt) | 3,000 due **7 Oct 2027**; maker lead time 26 weeks | page |
| [LCSC C30169739](https://www.lcsc.com/product-detail/C30169739.html) | Franchised for TI | 0 (no third-party stock) | USD 2.3406 @1, 2.2382 @100 | no date | feed |
| [JLCPCB parts](https://jlcpcb.com/partdetail/TexasInstruments-TPS25751DREFR/C30169739) | LCSC stock | none shown | — | — | page |
| [Mouser 595-TPS25751DREFR](https://www.mouser.pt/ProductDetail/Texas-Instruments/TPS25751DREFR) | Franchised | **could not be read** (78 on 1 Nov 2026) | USD 3.48 @1, 2.60 @10 (1 Nov) | **12,000 due 15 Jan 2027**: the earliest franchised restock | 1 Nov figures from a public GitHub log; the rest snippet |
| [Arrow](https://www.arrow.com/en/products/tps25751drefr/texas-instruments) | Franchised | none | about USD 3.70 @3,000 | maker lead 12 weeks | snippet |
| TME, Farnell / Newark | Franchised | not listed | — | — | page / search |
| RS, Rutronik, Future, Avnet | Franchised | unknown | — | — | refused |

**Other variants:**
- **TPS25751SRSMR and TPS25751ASRSMR do not fit.** They come in a different package (VQFN-32, 4 × 4 mm), drive external FETs and have no internal 5 A switch. They are the only ones in stock (DigiKey 4,933 and 2,198).
- **TPS25751ADREFR fits the pads but is not a drop-in.** It is the newer A silicon in the same REF package with the same power pins (datasheet SLVSJG7, May 2026). Its liquid detection moves from GPIO4/5 to GPIO0/2, and it needs its own configuration image. It is not in stock either: DigiKey "available to order", 26 weeks.
- **There is no small-reel variant.** Only 3,000-piece reels exist.

**Brokers (D134 fallback):**

| Broker | Stock | Price | How read |
|---|---|---|---|
| [HS-Electronik](https://www.hs-electronik.com/products/communication-interface-ics/usb-hub/texas-instruments-tps25751drefr) | 1,190 | USD 1.81 @3,000+ | snippet |
| [HQ Online](https://www.hqonline.com/product-detail/usb-hub-and-card-reader-chip-ti-tps25751drefr-2500444599) | "In stock", no quantity | quote | page |

## MT6835GT-STD-R (ST-520 U1; TSSOP-16, 0.65 mm)

The MT6835 datasheet (MagnTek, Rev 1.3, Oct 2022, page 3) gives the "GT" suffix as TSSOP-16, MSL 3. Every variant is the same die in the same package with the same pinout:
- **-STD** is the base part; **-STD-R** is its tape-and-reel code.
- **-M5F** and **-A10K** are factory EEPROM presets. M5F is in the Chinese datasheet. A10K is probably ABZ at 10,000 pulses per turn; that is inferred, not confirmed.
- The angle registers 0x003–0x006 and the SPI commands are the same on all of them. The user settings are EEPROM registers that can be rewritten over SPI.

So A10K would work in ST-520, but it is sold out too (LCSC C2984637, "sold_out", a snippet says not for new designs).

| Source | Type | Stock | Price | Date / lead time | How read |
|---|---|---|---|---|---|
| [LCSC C2932578](https://www.lcsc.com/product-detail/C2932578.html) | Catalogue distributor | 0 (850 on 24 Nov; older snippets show 514–5,847) | USD 4.9132 @1, 4.3150 @10, 3.5628 @100 | no date, status normal | feed |
| [LCSC C2984637](https://www.lcsc.com/product-detail/C2984637.html) (A10K) | Catalogue distributor | 0, sold out | USD 6.8663 @1 | — | feed |
| [DigiKey](https://www.digikey.com/en/products/detail/novosense/MT6835GT-STD-R/27688190) | Franchised (NOVOSENSE) | 0, **no backorders** | USD 4.19037 @3,000 (reel only) | maker lead 16 weeks (snippet) | page |
| Mouser, TME, Farnell, RS, Arrow, Rutronik, Future | — | not listed / refused | — | — | page or search |
| [Ineltek](https://www.ineltek.com/) (DE/IT) | Has a "MagnTek / Novosense MT6835" page, samples on request; franchise not stated | — | — | — | search |
| [MagnTek contact form](https://www.magntek.com.cn/123/) | Maker | MT6835 can be chosen in the model list | — | — | page |

**Broker (D134 fallback):** [Win Source](https://www.findchips.com/search/MT6835GT-STD-R) lists **28,430 MT6835GT-STD-R** at USD 1.40–1.80, read via Findchips on 8 Dec; its own site refused automated reading. The price is well under the franchised USD 3.56 at 100, which is a warning sign. Ask for the date code, photos and a certificate of conformance before paying. An eBay.de seller (3 pcs, USD 17.70, snippet) is a last resort only.

## RV-3028-C7 (ST-501 U23; C7 package, 3.2 × 1.5 mm)

Micro Crystal order codes (datasheet V1.3 09/2021; distributor listings): **TA QC 203591-MG01** (Mouser 428-203591-MG01), **TA QA (AEC-Q200) 203603-MG01** (Mouser 428-203603-MG01). Both are on 1,000-piece reels and either fits (D90: QA as alternate). LCSC lists QC as C3019759 and QA as C3304278.

| Source | Type | Stock | Price | Date / lead time | How read |
|---|---|---|---|---|---|
| [Micro Crystal free samples](https://www.microcrystal.com/en/contacts/order-free-samples-demoboard/selectproduct/RV-3028-C7) | Maker | 5 samples and/or a demoboard per request | free | not stated | page |
| [DigiKey QC](https://www.digikey.com/en/products/detail/micro-crystal-ag/RV-3028-C7-32-768KHZ-1PPM-TA-QC/10431070) | Franchised | 0 | USD 2.41 @1, 1.461 @100 | 1,000 due **7 May 2027**; lead 31 weeks | page |
| [DigiKey QA](https://www.digikey.com/en/products/detail/micro-crystal-ag/RV-3028-C7-32-768KHZ-1PPM-TA-QA/10499248) | Franchised | 0 | USD 2.52 @1, 1.5305 @100 | 1,000 due **30 Apr 2027**; lead 17 weeks | page |
| Mouser QC / QA | Franchised | 0 / 0 | USD 2.41 / 2.59 @1 | — | via OEMsTrade (Mouser refused) |
| LCSC C3019759 (QC) | Distributor | 0 | from USD 2.6849 | — | snippet |
| [LCSC C3304278](https://www.lcsc.com/product-detail/C3304278.html) (QA) | Distributor | 0 | USD 2.7915 @1, 2.3786 @10 | no date | feed (re-check, 8 Dec, sixteenth session) |
| [Dove Electronic](https://doveonline.com/rv-3028-c7-32-768khz-1ppm-ta-qc.html) | Distributor | 0 / 0, nothing incoming | — | lead "unknown" | page |
| Farnell, RS, Avnet, Rutronik, Arrow (chip) | Franchised | unknown | — | — | refused |
| Arrow / Verical evaluation board (one chip fitted) | Franchised | 4 + 4 | USD 17.42–17.96 | — | via OEMsTrade |

**Brokers (D134 fallback),** all read via [OEMsTrade](https://www.oemstrade.com/search/RV-3028-C7) on 8 Dec with no date on the stock:

| Broker | Grade | Stock | Price |
|---|---|---|---|
| Component Stockers | QC | 40,000 | USD 3.30 @1 |
| Unikey Electronic | QA | 7,130 | USD 2.0207 @10, minimum 13 pcs |
| IC Components | QA | 4,170 | USD 3.4003 @1 |

## Re-check (8 Dec 2026, sixteenth session)

Bruno reported nothing sent, bought or received yet. The same day's re-check, through LCSC's own product-data feed (read directly) and search-engine text:

| Code | Part | LCSC stock | LCSC price @1 / @10 (USD) | Change since the first search |
|---|---|---|---|---|
| C30169739 | TPS25751DREFR | 0 | 2.3406 / 2.2976 | none |
| C2932578 | MT6835GT-STD-R | 0 | 4.9132 / 4.3150 | none |
| C2984637 | MT6835GT-A10K | 0 | 6.8663 / 5.8798 | none |
| C3019759 | RV-3028-C7 TA QC | 0 | 2.7017 / 2.3361 | first direct read (was a snippet) |
| C3304278 | RV-3028-C7 TA QA | 0 | 2.7915 / 2.3786 | first read (was not readable) |

**Mouser, TPS25751DREFR:** still not readable here. Search-engine text from Mouser's own pages disagrees with itself: mouser.com shows "8,627 Can Ship Immediately", mouser.ca "2,012 in stock, 6,000 on order, expected 7 Sep 2026". Neither has a date, and the 7 Sep 2026 date has already passed, so both are old copies. **The only reliable reading is Bruno's own look at mouser.pt** (step 1 below). If it shows stock, that settles the TPS25751 without a broker.

Nothing changed, so the routes below stay. The two-week mark for the MT6835 (step 4) is **22 Dec 2026**.

**Second re-check (8 Dec 2026, seventeenth session).** Bruno: none of steps 1–3 done yet (no look at mouser.pt, no sample requests, no LCSC stock alert); no reply from anyone. LCSC product-data feed read again at 10:55 UTC: C30169739, C2932578, C2984637, C3019759 and C3304278 all **0**, prices unchanged. ST-934's reference LM4040B30 C2156877: 10; its alternative LM4040C30 C701882: 10. Steps 1–3 below are still the "today" steps: the MT6835 samples take time to come from China, and every day without a request brings the 22 Dec broker step closer.

**Third re-check (8 Dec 2026, eighteenth session).** Bruno: still nothing done on steps 1–3 and no reply from anyone. LCSC product-data feed read at 11:25 UTC: C30169739, C2932578, C2984637, C3019759 and C3304278 all **0**, prices unchanged (USD 2.3406, 4.9132, 6.8663, 2.7017, 2.7915 @1). LM4040B30 C2156877: 10 (USD 1.4656); LM4040C30 C701882: 10 (USD 0.801). The broker date for the MT6835 stays **22 Dec 2026**.

**Fourth re-check (8 Dec 2026, nineteenth session).** Bruno: still no look at mouser.pt, no sample requests, no stock alert, no reply from anyone. LCSC product-data feed read at 12:36 UTC: C30169739, C2932578, C2984637, C3019759 and C3304278 all **0**, prices unchanged (USD 2.3406, 4.9132, 6.8663, 2.7017, 2.7915 @1). LM4040B30 C2156877: 10; LM4040C30 C701882: 10. Broker date for the MT6835 still **22 Dec 2026**; steps 1–3 below are still the "today" steps.

**Fifth re-check (8 Dec 2026, twentieth session).** Bruno: still nothing done on any front (no look at mouser.pt, no sample requests, no stock alert, no RFQ sent, nothing ordered, no reply); working book Edition 14 approved. LCSC product-data feed read at 12:46 UTC: C30169739, C2932578, C2984637, C3019759 and C3304278 all **0**, prices unchanged (USD 2.3406, 4.9132, 6.8663, 2.7017, 2.7915 @1). LM4040B30 C2156877: 10 (USD 1.4656); LM4040C30 C701882: 10 (USD 0.8010). Broker date for the MT6835 still **22 Dec 2026**; steps 1–3 below are still the "today" steps.

**Sixth re-check (8 Dec 2026, twenty-first session).** Bruno: nothing yet on any front (no look at mouser.pt, no sample requests, no stock alert, no Destaco STEP, no RFQ sent, nothing ordered, no reply); working book Edition 15 approved. LCSC product-data feed read at 14:11 UTC: C30169739, C2932578, C2984637, C3019759 and C3304278 all **0**, prices unchanged (USD 2.3406, 4.9132, 6.8663, 2.7017, 2.7915 @1). LM4040B30 C2156877: 10 (USD 1.4656); LM4040C30 C701882: 10 (USD 0.8010). Broker date for the MT6835 still **22 Dec 2026**; steps 1–3 below are still the "today" steps.

**Seventh re-check (8 Dec 2026, twenty-second session).** Bruno: nothing yet on any front; working book Edition 16 approved. LCSC product-data feed read at 14:31 UTC: C30169739, C2932578, C2984637, C3019759 and C3304278 all **0**, prices unchanged. LM4040B30 C2156877: 10; LM4040C30 C701882: 10. Broker date for the MT6835 still **22 Dec 2026**; steps 1–3 below are still the "today" steps.

## What to do (point and click)

1. **TPS25751, today.** Open [mouser.pt](https://www.mouser.pt/ProductDetail/Texas-Instruments/TPS25751DREFR) in your browser. If it shows stock, put **3** in the basket (2 + 1 spare) and order. If it shows 0, put **2** in the basket anyway: Mouser takes them as a backorder against the 15 Jan 2027 delivery. Tell me what the page showed. Ordering through JLCPCB Global sourcing works too, but direct is faster to read.
2. **RV-3028-C7, today.** Open the [Micro Crystal samples form](https://www.microcrystal.com/en/contacts/order-free-samples-demoboard/selectproduct/RV-3028-C7). Tick **Samples** (5 pcs). Fill in company "Canopus (Bruno Monte)", your address and phone, market segment the closest choice (consumer or industrial), application "Real-time clock in a motorised telescope mount (prototype)". In the comments write "RV-3028-C7 TA QC, or TA QA if QC is not available". Tick the export box and send.
3. **MT6835, today.** Open the [MagnTek contact form](https://www.magntek.com.cn/123/), pick **MT6835** in the model list and ask for **5 samples of MT6835GT-STD-R** for a prototype, shipped to Portugal. Also send the same request through the contact form on [ineltek.com](https://www.ineltek.com/). On [lcsc.com](https://www.lcsc.com/product-detail/C2932578.html), click **Notify me** (stock alert) on C2932578.
4. **MT6835, if no samples and no LCSC stock by 22 Dec 2026 (two weeks).** This is D134's broker route. On Win Source, search MT6835GT-STD-R and ask for a quote for **6 pcs**. Ask for the date code, photos of the reel or tube label and a certificate of conformance. Send me the reply before paying.
5. **Board orders.** If the MT6835 is not in your JLCPCB account when you order ST-520, untick U1 at the BOM step: the boards arrive without it, and it is soldered by hand (TSSOP-16). If the clock is missing, leave U23 empty (D83).
6. **On arrival from a broker:** do the incoming check in the bring-up companion before anything goes on a board.
