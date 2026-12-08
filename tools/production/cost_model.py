"""Canopus - Phase 8 deliverable 11: production parts list and cost model at 100 / 500 / 1,000 heads.

Writes:
  hardware/bom/production-parts-list.csv              one row per part, unit and line prices at 100 / 500 / 1,000 heads (EUR)
  hardware/production/cost/canopus-cost-model.xlsx    the live model (formulas): Inputs, Parts, Tooling, Summary, Market, Sources
  hardware/production/cost/cost_model.json            the same totals, for the docs

Starting point: hardware/bom/master-parts-list.csv (Phase 2-4 prices at 1 / 100 / 1,000, EUR at USD 1 = EUR 0.91).
Production changes (D87-D99) and prices read on 6 Dec 2026 are applied on top, line by line, in PROD below.
A line not in PROD keeps its master-list price; its 500-head price is interpolated on a log-log line between
100 and 1,000 (p500 = p100 * (p1000 / p100) ** log10(5)), labelled "est (interpolated)".

Two reducer cases (D87): "sets" = strain-wave component sets in our own CNC housings with a bought crossed-roller
bearing (the production design), "housed" = housed LHT-class units as on P0/P1. Lines carry case "all", "sets" or "housed".

Price labels: "quoted" (none yet), "list price <date>" (read from a supplier page), "est" (estimate, with basis).

Run:  python3 tools/production/cost_model.py   (openpyxl), then recalculate the workbook (xlsx skill recalc.py, LibreOffice)
      so its cells carry values for viewers that do not compute formulas.
"""
import csv
import json
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
# deliverable 8: assembly and end-of-line test time per head (run tools/production/assembly_line.py first)
_LINE = json.load(open(os.path.join(ROOT, "hardware", "production", "assembly", "line.json"), encoding="utf-8"))
MASTER = os.path.join(ROOT, "hardware", "bom", "master-parts-list.csv")
CSV_OUT = os.path.join(ROOT, "hardware", "bom", "production-parts-list.csv")
OUT_DIR = os.path.join(ROOT, "hardware", "production", "cost")
XLSX_OUT = os.path.join(OUT_DIR, "canopus-cost-model.xlsx")
JSON_OUT = os.path.join(OUT_DIR, "cost_model.json")

DATE = "6 Dec 2026"
VOL = (100, 500, 1000)

# ----------------------------------------------------------------------------------------------- inputs
INPUTS = {
    "usd_eur": (round(1 / 1.0801, 4), "EUR per USD", "ECB reference rate 4 Dec 2026: EUR 1 = USD 1.0801 "
                "(https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml)"),
    "gbp_eur": (round(1 / 0.83413, 4), "EUR per GBP", "ECB reference rate 4 Dec 2026: EUR 1 = GBP 0.83413"),
    "master_usd_eur": (0.91, "EUR per USD", "rate the master parts list (Phase 2-4) was converted at; its EUR prices are kept as they are"),
    "vat": (0.23, "", "Portugal standard VAT, for comparing with shop prices only"),
    "scrap": (0.05, "of materials", "est: scrap, rework and spares (spec 9.1 used 5 %)"),
    "freight": (0.04, "of materials", "est: inbound freight to Portugal (sea at 500-1,000, air at 100), D92"),
    "duty": (0.02, "of materials", "est: average EU import duty on the non-EU share (most electronic parts and "
             "connectors 0 %, aluminium parts and reducers up to about 2.7-4.5 %)"),
    "labour_rate": ((25.0, 24.0, 22.0), "EUR per hour", "est: spec 9.1 (EUR 25 at 100, EUR 22 at 1,000); Portugal, Bruno + one helper (D92)"),
    "labour_hours": (tuple(_LINE["labour_hours"][k] for k in ("100", "500", "1000")), "hours per head",
                     "est: deliverable 8 line model (tools/production/assembly_line.py, 6 Dec 2026): "
                     f"{_LINE['operator_min_per_head']} operator min per head from the CAD joint table and the simulator's "
                     f"end-of-line run, +{int(_LINE['allowance'] * 100)} % allowance, x1.3 / 1.0 / 0.9 learning at 100 / 500 / 1,000; "
                     "component-set case (housed units: about 0.4 h less). Pending P1 build times"),
    "markups": ((2.0, 2.5, 3.5), "x landed", "spec 9.3: 2.0 lean direct, 2.5 direct with support and warranty, 3.5 through dealers"),
}

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import equipment_rfq as _eq  # noqa: E402
_EQ_SET, _EQ_LATER = _eq.total(_eq.LINES), _eq.total(_eq.LATER)
_FIX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "hardware", "production",
                                   "fixtures", "fixtures.json")))
_PACK = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "hardware", "production",
                                    "packaging", "packaging.json")))
_JIG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "hardware", "production",
                                   "board-jigs", "board-jigs.json")))
_MOULD = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "hardware", "production",
                                     "rfq", "moulded-parts", "rfq.json")))
_MOULD_PARTS = {p["part"] for t in _MOULD["tools"] for p in t["parts"]}
# Tooling (EUR or USD), and the first volume it is paid at. Amortised over the volume of the column.
TOOLING = [
    # name, amount, currency, from volume, label, basis
    ("Injection moulds, 7 tools: CAN-RFQ-006 M1 top cover, M2 bezel, M3 tray + door, M4 pack shells, M5 cell holders "
     "(+ carriers later), M6 light pipe; M7 roll enclosure ST-217 with the cartridge parts",
     float(_MOULD["est_total_usd"]), "USD", 500, "est", "tools/production/moulding_rfq.py (8 Dec 2026): per-tool estimates "
     "USD 3,000-6,000 (aluminium; steel or steel inserts for PA66-GF30 and the clear pipe), from vendor ranges EUR 500-5,000 "
     "(Imprimakers) and up to USD 10,000 (Xometry); was 6 x USD 4,000 (doc section 3). The light pipe needs its own tool "
     "(clear PC cannot share the PA66 holder tool). Moulding from 500 heads - D107"),
    ("Assembly and test fixtures ST-9xx (deliverable 7: cartridge nests, insert-press nests, pack welding nest, test-stand "
     "plates, payload dummy, blade adapter)", _FIX["total_usd"], "USD", 100, "est",
     "tools/production/fixtures.py (7 Dec 2026): MJF parts by weight at the JLC3DP rate, CNC parts estimated; quotes to confirm"),
    ("Board test and programming jigs ST-930 to ST-934 (pogo-pin, ST-501 / ST-520 / ST-602; frame, interface board, "
     "station tools)", _JIG["total_eur"], "EUR", 100, "page + est",
     "tools/production/board_jigs.py (7 Dec 2026): probes, receptacles, clamp and tools at page prices (TME, DigiKey, Partao); "
     "POM-C plates, frame and ST-934 estimated; replaces the USD 3,000 estimate"),
    ("Line and test-station equipment, one set (RFQ CAN-RFQ-002, D108)", round(_EQ_SET, 2), "EUR", 100, "list price",
     "tools/production/equipment_rfq.py: list prices read 7 Dec 2026, EUR excl. VAT; replaces the spec's USD 1,000 test station"),
    ("Electric torque screwdriver and supply (1,000-head pace)", round(_EQ_LATER, 2), "EUR", 1000, "list price",
     "equipment_rfq.py lines E24-E25 (DPV Elektronik)"),
    ("Packaging: thermal label printer Munbyn RW403B (box labels, 4 x 6 in)", 69.96, "EUR", 100, "list price",
     "https://de.munbyn.com/products/munbyn-403b-thermodrucker-black (7 Dec 2026)"),
    ("Packaging: six steel-rule dies for foam layers L1-L6 (USD 300 each, the low end of Foam Molders' USD 300-3,000)",
     1800.0, "USD", 500, "est", "deliverable 10 (tools/production/box_and_foam.py): at 100 the foam is CNC-cut, no die; "
     "https://foammolders.com/products/foam-packing-materials/"),
    ("Packaging: one-colour flexo plate for a printed box (corrugator quote to come)", 300.0, "EUR", 500, "est", "deliverable 10"),
]

# ----------------------------------------------------------------------------------------------- production lines
# id -> dict of overrides. Prices: "p" = (p100, p500, p1000) in "cur" (EUR or USD). Missing keys keep the master value.
# "case": all / sets / housed. "group": override of the ST-xyy group.
MJF_USD_G = 0.275           # JLC3DP MJF PA12, USD per gram since 13 Aug 2025 (jlc3dp.com blog, rechecked 6 Dec 2026)
MOULD_USD = (2.40, 2.00)    # moulded cover piece at 500 / 1,000, USD (doc section 3: USD 2.00, band 0.60-4.00)
MOULD_SMALL_USD = (0.95, 0.80)


def mjf(g):
    return g * MJF_USD_G


PROD = {}
DROP = {"ST-000", "ST-010", "ST-020", "ST-030", "ST-040", "ST-050"}   # assemblies: no price of their own


def put(pid, **kw):
    PROD.setdefault(pid, {}).update(kw)


# D133 (8 Dec 2026): metal parts and boards asked by CAN-RFQ-008 (tools/production/cnc_rfq.py) and CAN-RFQ-009
# (tools/production/boards_rfq.py); the estimates stay until the quotes are back.
RFQ_ASKED = {"ST-331": "asked by CAN-RFQ-008 line C1", "ST-302": "asked by CAN-RFQ-008 line C2",
             "ST-305": "asked by CAN-RFQ-008 line C3", "ST-301": "asked by CAN-RFQ-008 line C4",
             "ST-304": "asked by CAN-RFQ-008 line C5",
             "ST-501": "asked by CAN-RFQ-009 line A1 (rev B, turnkey with its chips)",
             "ST-520": "asked by CAN-RFQ-009 line A2 (turnkey with the MT6835)",
             "ST-602": "asked by CAN-RFQ-009 line A3 (turnkey with its chips)",
             "ST-506": "TPS25751DREFR: 0 at LCSC (C30169739) and DigiKey on 8 Dec 2026; buffer asked by CAN-RFQ-009",
             "ST-521": "MT6835GT-STD-R: 0 at LCSC (C2932578) and DigiKey on 8 Dec 2026; buffer asked by CAN-RFQ-009"}


# Reducers (D87): housed units for the "housed" case, component sets + crossed-roller bearings for the "sets" case.
# Filled in from the research of 6 Dec (see RESEARCH below); the spec's USD 95 per set stays until a price is found.
NEW_LINES = []  # (id, name, qty, make/buy, supplier, process100, process1000, case, group)

# covers and printed parts: (id, grams printed, moulded piece class or None)
MJF_PARTS = {
    "ST-212": (7, "small"), "ST-216": (7, "small"), "ST-217": (111, "cover"),
    "ST-315": (26, "cover"), "ST-317": (20, "cover"), "ST-318": (20, "cover"), "ST-319": (29, "cover"),   # deliverable 2 STEP masses (8 Dec)
    "ST-605": (35, "cover"), "ST-606": (3, "small"), "ST-612": (33, "cover"), "ST-611": (2, "small"),   # rev D STEP masses (8 Dec, twelfth session)
}
TPU_PARTS = {"ST-316": 0.5, "ST-320": 2, "ST-322": 0.2}   # stay printed TPU (D88): JLC3DP TPU, priced as MJF per gram + handling
CORD_MM = {"ST-323": 360, "ST-324": 390, "ST-328": 280}  # O-ring cord (D98), length est; ST-324 from ST-319 rev D (387 mm)
# die-cut closed-cell silicone foam HT-800 1.6 mm (D126 bezel, D128 door, D129 pack): blank area x sheet price
# + die-cutting margin. Sheet: Silex UK, HT800 1.6 mm x 915 mm x 1 m, GBP 71.36 ex VAT (8 Dec 2026) = about EUR 90 / m2.
# Quoted by CAN-RFQ-005 (hardware/production/rfq/gaskets/).
FOAM_EUR = {"ST-327": (0.95, 0.60, 0.45), "ST-325": (0.60, 0.40, 0.30), "ST-610": (0.75, 0.45, 0.35)}
FOAM_SRC = "https://www.silex.co.uk/shop/sheeting/ht800-flame-retardant-silicone-sponge-sheet/"
# deliverable 2 (8 Dec 2026): ST-319 rev D has 12 screws and 12 inserts (D125, was 8); the tray-to-door screws are M3 x 6 (were x 8)
QTY_PROD = {"ST-723": 18, "ST-760": 79, "ST-721": 16, "ST-722": 14}
CORD_EUR_M = (0.60, 0.45, 0.35)    # est: 3.0 mm NBR/EPDM O-ring cord per metre incl. cut and bond, at 100 / 500 / 1,000


# ----------------------------------------------------------------------------------------------- production changes and prices
def ladder(steps, n):
    """Price for buying n pieces from a price ladder {min qty: unit price}: the highest step <= n."""
    best = None
    for q in sorted(steps):
        if q <= n:
            best = steps[q]
    return best if best is not None else steps[min(steps)]


def by_ladder(steps, qty):
    return [ladder(steps, qty * v) for v in VOL]


LCSC = {  # LCSC number -> (MPN, stock on 6 Dec, ladder in USD). Read with the LCSC product API on 6 Dec 2026.
    "C2913202": ("ESP32-S3-WROOM-1-N16R8", 34482, {1: 5.5093, 10: 4.8343, 30: 4.3049, 100: 3.845, 650: 3.6779, 1300: 3.6084}),
    "C41378174": ("RP2354A", 7610, {1: 1.264, 10: 1.2392, 30: 1.2227, 100: 1.2061, 500: 1.1995, 1000: 1.1962}),
    "C2150710": ("TMC2209-LA-T", 11466, {1: 2.7974, 10: 2.4653, 30: 2.2307, 100: 1.7251, 500: 1.6276, 1000: 1.5863}),
    "C2862876": ("BQ25792RQMR", 5626, {1: 2.1161, 10: 1.7988, 30: 1.5998, 100: 1.396, 500: 1.3039, 1000: 1.2644}),
    "C30169739": ("TPS25751DREFR", 0, {1: 2.3406, 10: 2.2976, 30: 2.2679, 100: 2.2382}),
    "C2864583": ("TPS55288RPMR", 3535, {1: 2.1778, 10: 2.0225, 30: 1.925, 100: 1.8242, 500: 1.7796, 1000: 1.7598}),
    "C5219223": ("TPS61288RQQR", 6878, {1: 1.9794, 10: 1.6672, 30: 1.4706, 100: 1.2805, 500: 1.1897, 1000: 1.1517}),
    "C3032935": ("TPS62932DRLR", 9074, {1: 0.7371, 10: 0.5979, 30: 0.5284, 100: 0.4605, 500: 0.4191, 1000: 0.3975}),
    "C3019759": ("RV-3028-C7-32.768kHz-1ppm-TA-QC", 0, {1: 2.7017, 10: 2.3361, 30: 2.1078, 100: 1.8729, 500: 1.767, 1000: 1.7207}),
    "C5267399": ("LSM6DSVTR", 4272, {1: 5.0447, 10: 4.3004, 30: 3.8571, 100: 3.4106, 500: 3.2038, 1000: 3.1095}),
    "C404329": ("MMC5983MA", 0, {1: 1.9973, 10: 1.7542, 30: 1.5823, 100: 1.4269, 500: 1.3326, 1000: 1.3029}),
    "C318884": ("TS-1187A-B-A-B", 189660, {20: 0.0198, 200: 0.0151, 600: 0.013, 4000: 0.0112, 8000: 0.0106, 20000: 0.0102}),
    "C2932578": ("MT6835GT-STD-R", 0, {1: 4.9132, 10: 4.315, 30: 3.9332, 100: 3.5628}),
    "C2845123": ("BQ40Z50RSMR-R2", 9052, {1: 1.8277, 10: 1.5333, 30: 1.348, 100: 1.1595, 500: 1.0735, 1000: 1.0371}),
    "C414622": ("BQ294700DSGR", 1021, {1: 0.6244, 10: 0.5234, 30: 0.4787, 100: 0.424, 500: 0.3644, 1000: 0.3512}),
    "C2843970": ("GT-USB-7051A", 6742, {1: 0.4093, 10: 0.334, 30: 0.2964, 450: 0.2682, 900: 0.2343, 1800: 0.2305}),
}


def lcsc(pid, code, qty, extra_usd=0.0, note=""):
    mpn, stock, steps = LCSC[code]
    p = [x + extra_usd for x in by_ladder(steps, qty)]
    st = f"{stock:,} in stock" if stock else "0 in stock on 6 Dec (D90: buffer buy when stock returns)"
    put(pid, cur="USD", p=p, label=f"list price {DATE} (LCSC ladder for {qty:g} x heads)",
        source=f"https://www.lcsc.com/product-detail/{code}.html", date=DATE,
        note=(f"{mpn}, LCSC {code}, {st}. " + note).strip())


def apply_production():
    # --- electronics: LCSC ladders read 6 Dec 2026 (USD), bought quantity = qty per head x heads
    lcsc("ST-502", "C2913202", 1)
    lcsc("ST-503", "C41378174", 1)
    lcsc("ST-504", "C2150710", 3, note="Reel part C2150710 (D106): 11,089 at LCSC on 6 Dec 2026")
    lcsc("ST-505", "C2862876", 1)
    lcsc("ST-506", "C30169739", 1, note="Price ladder stops at 100")
    lcsc("ST-508", "C2864583", 1)
    lcsc("ST-509", "C5219223", 1)
    lcsc("ST-510", "C3032935", 1)
    lcsc("ST-513", "C3019759", 1, extra_usd=0.60, note="JLCPCB stock C3019759 (D90). + MS621FE backup cell, est USD 0.60")
    lcsc("ST-514", "C5267399", 1)
    lcsc("ST-515", "C404329", 1)
    lcsc("ST-518", "C318884", 4)
    lcsc("ST-521", "C2932578", 3, note="Price ladder stops at 100")
    lcsc("ST-603", "C2845123", 1)
    # --- motors: StepperOnline list prices read 6 Dec 2026 (USD); no published tier above 100 pieces
    put("ST-203", cur="USD", p=[4.02, 4.02, 4.02], label=f"list price {DATE} (100+ tier; OEM quote to come)",
        source="https://www.omc-stepperonline.com/e-series-nema-17-bipolar-42ncm-59-49oz-in-1-5a-42x42x38mm-4-wires-w-1m-cable-connector-17he15-1504s",
        date=DATE, note="17HE15-1504S: USD 4.72 one, 4.02 at 100+. Above 100 a sales-rep price on a blanket order: asked by "
                        "CAN-RFQ-007 line R1 with an OEM lead option")
    put("ST-214", cur="USD", p=[8.03, 8.03, 8.03], label=f"list price {DATE} (100+ tier; OEM quote to come)",
        source="https://www.omc-stepperonline.com/nema-17-bipolar-59ncm-84oz-in-2a-42x48mm-4-wires-w-1m-cable-connector-17hs19-2004s1",
        date=DATE, note="17HS19-2004S1: USD 9.62 one, 8.03 at 100+ (D32). Asked by CAN-RFQ-007 line R2")
    # --- housings and printed parts (D88)
    for pid in ("ST-310", "ST-311"):
        put(pid, cur="USD", p=[mjf(184)] * 3, process="MJF PA12, dyed black (D88); moulding re-quoted with the 1,000 order",
            label="est: 184 g x JLC3DP MJF rate", source="JLC3DP MJF PA12 price basis (see Notes)", date=DATE,
            note="Same process at every volume in this model (D88). Heat-set inserts ST-760-762 stay")
    for pid, (g, cls) in MJF_PARTS.items():
        mould = MOULD_USD if cls == "cover" else MOULD_SMALL_USD
        put(pid, cur="USD", p=[mjf(g), mould[0], mould[1]],
            process="MJF PA12 at 100; injection-moulded, aluminium tool, at 500 and 1,000 (D88, D107)",
            label="est: MJF g x rate at 100; moulded piece price at 500/1,000", source="doc section 3 (MJF vs moulding)",
            date=DATE, note=f"{g:g} g as printed; moulded piece USD {mould[0]:.2f} / {mould[1]:.2f} (band USD 0.60-4.00)"
            + ("; quoted by CAN-RFQ-006" if pid in _MOULD_PARTS else ""))
    for pid, g in TPU_PARTS.items():
        put(pid, cur="USD", p=[max(0.50, g * 0.30)] * 3, process="TPU 95A printed (D88)",
            label="est: JLC3DP TPU, USD 0.30 / g, USD 0.50 minimum per piece", source="JLC3DP", date=DATE, note=f"{g:g} g")
    for pid, mm in CORD_MM.items():
        put(pid, cur="EUR", p=[mm / 1000 * x for x in CORD_EUR_M], process="3.0 mm O-ring cord in a 2.27 mm groove (D98, S12b-FIX)",
            label="est: cord length x price per metre", source="D98; length from the CAD outline", date=DATE,
            note=f"about {mm} mm of cord, cut and bonded")
    for pid, p in FOAM_EUR.items():
        put(pid, cur="EUR", p=list(p), make="buy", supplier="die-cutter (Rogers BISCO HT-800 class foam)",
            process="die-cut closed-cell silicone foam HT-800 1.6 mm, squeezed to 1.0 on a hard-stop rim (D126, D128; pack D129)",
            label="est: blank area x sheet price (EUR 90 / m2) + die-cutting margin",
            source=FOAM_SRC, date="8 Dec 2026",
            note="quoted by CAN-RFQ-005 (gaskets); thickness 1.6 +-0.25 asked of the converter")
    if "ST-610" in FOAM_EUR:
        put("ST-610", name="Pack seal, die-cut silicone foam HT-800 1.6 (rev D; D129)", make="buy")
    for pid, q in QTY_PROD.items():
        put(pid, qty=q)
    # deliverable 2, twelfth session (8 Dec 2026): base plate rev D (6 ribs, same set-ups) and turned hinge pin rev D
    put("ST-301", note="rev D: 6 radial ribs under the tripod ring (+9 g), same two set-ups, price unchanged (est)")
    put("ST-304", process="303 stainless turned, 8 h6 ground, ends tapped M3 (rev D)",
        note="Misumi PSSFGW is f8; INA W08 h6 stainless is the bought alternative; turned to drawing from 500 heads")
    # D135 (8 Dec 2026): Ganter GN 421-NI knurled screws, plastic knob, stainless stud, for ST-306 and ST-308
    # (2 per head each): JW Winco list USD 1.96 (1-499 pieces at 100 heads), USD 1.47 (500+ pieces at 500 / 1,000 heads)
    for pid, n in (("ST-306", "Azimuth fine-adjust knurled screw, Ganter GN 421-M5-25-NI"),
                   ("ST-308", "Latitude clamp knob, Ganter GN 421-M5-15-NI")):
        put(pid, name=n, cur="USD", p=[1.96, 1.47, 1.47], process="PA knob, stainless 304 stud (catalogue part)",
            supplier="Ganter (JW Winco or a Ganter dealer)", label="list price 8 Dec 2026 (JW Winco GN 421-NI; volume quote to come)",
            source="jwwinco.com GN 421 stainless stud", date="8 Dec 2026", note="D135: 49 g lighter per wedge than stainless DIN 464")
    for pid in ("ST-210", "ST-211"):
        put(pid, process="aluminium 6061-T6 CNC, anodised (D88); carries the crossed-roller bearing in case 1 (D87)",
            label="est (JLCCNC class, spec 9.1 production column); 500 interpolated", supplier="JLCCNC (Xometry Europe backup)")
    for pid, p in (("ST-760", (0.04, 0.03, 0.025)), ("ST-761", (0.07, 0.055, 0.045)), ("ST-762", (0.11, 0.09, 0.075))):
        put(pid, cur="EUR", p=list(p), process="brass heat-set (MJF parts) or ultrasonic (moulded parts) insert",
            label="est: Phase 3 pack price, bulk at 500/1,000", note="kept in production: body and tower stay MJF (D88)")

    # --- reducers (D87). Read 6 Dec 2026. No maker publishes volume prices for hollow component sets or crossed-roller
    #     bearings: those lines stay estimates until CAN-RFQ-001 is answered.
    RED_TAPER = (1.0, 0.90, 0.80)   # Laifual's published LSS tiers (Alibaba, read 24 Nov): -10 % at 500, -20 % at 1,000
    for pid in ("ST-201", "ST-202"):
        put(pid, case="housed", cur="USD", p=[270.0 * t for t in RED_TAPER], supplier="Laifual LHT-17/14-100-U-III (AIFit Lab list)",
            process="housed hollow strain-wave unit (as P0/P1, D18, D82)",
            label=f"list price {DATE} (USD 270, all sizes) x Laifual LSS taper (est)",
            source="https://aifitlab.com/products/laifual-lht-%E2%85%B2-series-reducer", date=DATE,
            note="AIFit Lab (US reseller) lists every LHT-III size at USD 270, no tiers. Honpine FHG-III-17 USD 625 at ozrobotics; "
                 "Homwing HST 17-100 USD 266.67 FOB (Made-in-China)")
    NEW_LINES.extend([
        dict(id="ST-613", name="Pack light-pipe window overlay, printed polyester 0.21 with adhesive (rev A)",
             group=group_of("ST-613"), qty=1, make="buy", supplier="overlay printer (Autotex V150 + 3M 467MP class)",
             process="die-cut printed polyester overlay sealing the light-pipe window (D130)", cur="EUR",
             p=[0.60, 0.30, 0.20], label="est: small printed overlay, set-up heavy at 100", case="all", date="8 Dec 2026",
             source="no quote yet; searched 8 Dec 2026 (16th session): no overlay maker publishes a price list (Maverick Label, "
                    "Express Corp, MPC: quote forms only); Labelprint24's public calculator has PP/PE/PVC film, no polyester",
             note="37.6 x 15.6 mm; quote it with the label printer (box label, D112). At EUR 0.20-0.60 it moves landed cost "
                  "by under 0.1 %"),
        dict(id="ST-614", name="Neutral-cure RTV silicone round the pack connector ST-608 (Momentive RTV162 class), per pack",
             group=group_of("ST-614"), qty=1, make="buy", supplier="Buerklin / Farnell", process="bead of about 0.3 ml, cured 24 h",
             cur="EUR", p=[0.10, 0.08, 0.06], label="list price 8 Dec 2026 (EUR 22 per 83 ml tube) x 0.3 ml + waste; less in 310 ml cartridges",
             source="https://buerklin.com/en/p/momentive/sealants-potting-compounds/rtv-162-weiss-83ml/12L698", case="all",
             date="8 Dec 2026", note="Seals the closed connector window of ST-605 rev D"),
        dict(id="ST-221", name="Strain-wave component set, hollow, size 17, 100:1 (circular spline, flexspline, wave generator)",
             group=group_of("ST-221"), qty=2, process="bought component set in our CNC housing ST-211 (D87)", make="buy",
             supplier="Laifual / Leaderdrive / Homwing / Fenghua (CAN-RFQ-001)", cur="USD", p=[140.0 * t for t in RED_TAPER],
             label="est: Homwing non-hollow set USD 111.11 + 25 % for the hollow type, x LSS taper", case="sets", date=DATE,
             source="https://homwing.en.made-in-china.com/product/OwotUKFbfEGu/China-Harmonic-Drive-Reducer-Component.html",
             note="Low confidence. Fenghua CSD-17-100 hollow: USD 534 (100-499) / 445 (500+) FOB, above a housed unit, not used. "
                  "Spec 9.3 had assumed USD 95"),
        dict(id="ST-222", name="Strain-wave component set, hollow, size 14, 100:1", group=group_of("ST-222"), qty=1,
             process="bought component set in our CNC housing ST-210 (D87)", make="buy",
             supplier="Laifual / Leaderdrive / Homwing (CAN-RFQ-001)", cur="USD", p=[125.0 * t for t in RED_TAPER],
             label="est: size 17 estimate - 10 %", case="sets", date=DATE, source="no published price found (6 Dec 2026)",
             note="Low confidence; first number to replace from CAN-RFQ-001"),
        dict(id="ST-223", name="Crossed-roller output bearing, size 17 set (about 40 x 65 x 10, RB4010 class, P5)",
             group=group_of("ST-223"), qty=2, process="bought, pressed into ST-211 (D87)", make="buy",
             supplier="Yogie / HIWIN / IKO class", cur="USD", p=[40.0, 40.0, 40.0],
             label=f"list price {DATE} (FOB, MOQ 1, no tiers)", case="sets", date=DATE,
             source="https://yogieindustry.en.made-in-china.com/product/AtkpcGiHvQhO/China-P5-P4-P2-Rb4010-Crossed-Roller-Bearing-Factory-Price-Bearing.html",
             note="USD 38-43. Must reach 6.4 x 10^4 N.m/rad moment stiffness (D87). IKO CRBH3010 USD 307 at VXB (branded reference)"),
        dict(id="ST-224", name="Crossed-roller output bearing, size 14 set (about 30 x 55 x 10, RB3010 class, P5)",
             group=group_of("ST-224"), qty=1, process="bought, pressed into ST-210 (D87)", make="buy",
             supplier="Yogie / HIWIN / IKO class", cur="USD", p=[40.0, 40.0, 40.0],
             label="est: priced as the size 17 bearing", case="sets", date=DATE, source="as ST-223",
             note="Must reach 3.6 x 10^4 N.m/rad (D87)"),
    ])
    # --- other bought parts, read 6 Dec 2026
    put("ST-511", cur="EUR", p=[9.90, 8.089, 8.089], label=f"list price {DATE} (DigiKey PT, 1 and 500 reel)",
        source="https://www.digikey.pt/en/products/detail/u-blox/MAX-M10S-00B/15712906", date=DATE,
        note="MAX-M10S-00B: 0 in stock, 500 due 8 Dec 2026, 20 weeks; LCSC C4153167 USD 10.89, 213 in stock. "
             "Alternate MAX-M10M-00B EUR 6.98 / 5.70 (D90)")
    put("ST-507", cur="EUR", p=[1.4421, 1.3310, round(1.274 * INPUTS["usd_eur"][0], 4)],
        label=f"list price {DATE} (DigiKey PT at 100 / 500; TI store 1k USD 1.274)",
        source="https://www.ti.com/product/TPS25752A/part-details/TPS25752ASRSMR", date=DATE,
        note="TPS25752ASRSMR: TI 41,382 in stock, DigiKey 917")
    put("ST-506", cur="EUR", p=[1.8638, 1.7426, round(1.475 * INPUTS["usd_eur"][0], 4)],
        label=f"list price {DATE} (DigiKey PT at 100 / 500; TI store 1k USD 1.475)",
        source="https://www.digikey.pt/en/products/detail/texas-instruments/TPS25751DREFR/23028775", date=DATE,
        note="TPS25751DREFR: 0 in stock at TI, DigiKey and LCSC on 6 Dec; DigiKey's next 3,000 due 7 Oct 2027 (D90 risk is worse)")
    bq = [x * INPUTS["usd_eur"][0] for x in by_ladder(LCSC["C414622"][2], 1)]
    fuse = [2.775, 2.2964, 2.2436]
    put("ST-604", cur="EUR", p=[a + b for a, b in zip(bq, fuse)],
        label=f"list price {DATE} (LCSC ladder + DigiKey PT fuse)",
        source="https://www.lcsc.com/product-detail/C414622.html ; https://www.digikey.pt/en/products/detail/littelfuse-inc/ITV4030L0815NR/11618306",
        date=DATE, note="BQ294700DSGR (LCSC C414622, 1,021 in stock) + ITV4030L0815NR fuse EUR 2.78 / 2.30 / 2.24 (DigiKey, 274 in stock)")
    put("ST-601", cur="EUR", p=[4.49, 4.20, 3.90], label=f"list price {DATE} at 100 (net); 500/1,000 est by a US tier taper",
        source="https://thebatteryshop.eu/Molicel-INR21700-P50B-Li-Ion-battery-cell", date=DATE,
        note="EUR 4.49 net (out of stock to 21 Dec 2026); taper -14 % from 100 to 1,000 as 18650 Battery Store (USD 7.25 / 6.25). "
             "NKON blocked from here")
    put("ST-314", cur="EUR", p=[28.0, 26.0, 24.0], label=f"est from Sunwayfoto's own 60 mm screw clamps {DATE} (USD 28.95-29.95)",
        source="https://sunwayfoto.com/collections/qr-clamps", date=DATE,
        note="DDC-60i (D35) is no longer in Sunwayfoto's own store; still at dealers (tanotis INR 6,350, photogear NZD 64). "
             "OEM quote asked by CAN-RFQ-007 line C1 (8 Dec 2026): DDC-60i again or an equal <= 13 mm, <= 75 g")
    put("ST-206", name="Timing belt 2GT, 200 or 202 mm closed loop (100 or 101 teeth), 9 mm wide (D132)", cur="USD", p=[10.19, 10.19, 10.19], label=f"list price {DATE} (Gates 200-2MGT-09, no tiers)",
        source="https://www.zoro.com/gates-timing-belt-200-2mgt-09-200-2mgt-09/i/G916211795/", date=DATE,
        note="GoVets USD 13.99 special / 19.59 regular. 200 mm is on Gates' North American list only; Europe stocks 194 and "
             "202 mm (KeilriemenExpress 202-2MGT3-9 EUR 15.94 incl. VAT); 202 fits the ST-207 slots (D132). Asked by CAN-RFQ-007 B1")
    put("ST-204", cur="USD", p=[1.80, 0.98, 0.98], label=f"list price {DATE} (generic GT2 20T 5 mm bore, FOB)",
        source="https://ycgear.en.made-in-china.com/product/LslEtmQjOgkv/China-20-Teeth-5mm-Bore-Gt2-Timing-Belt-Pulley-Aluminum-Synchronous-Pulley.html",
        date=DATE, note="USD 1.80 at 100+ (YC Gear); USD 0.98 at 400+ (Alibaba listing, search result). TIR <= 0.03 and 2 x M4 set "
                        "screws specified in CAN-RFQ-007 line P1 (8 Dec 2026)")
    put("ST-218", cur="GBP", p=by_ladder({1: 3.11, 5: 3.08, 10: 2.95, 20: 2.89, 50: 2.80, 100: 2.74, 500: 2.58, 1000: 2.18}, 1),
        label=f"list price {DATE} (Simply Bearings VA65 FKM ladder; NBR cheaper)",
        source="https://simplybearings.co.uk/shop/p515245/VA65-FKM-Rubber-V-Ring-For-Shafts-63-68mm/product_info.html", date=DATE,
        note="FKM price as an upper bound; NBR V-rings not readable live (123bearing VA75 NBR USD 2.78 at 100, search result)")
    put("ST-219", cur="GBP", p=by_ladder({1: 3.11, 5: 3.08, 10: 2.95, 20: 2.89, 50: 2.80, 100: 2.74, 500: 2.58, 1000: 2.18}, 1),
        label=PROD["ST-218"]["label"], source=PROD["ST-218"]["source"], date=DATE, note=PROD["ST-218"]["note"])
    put("ST-213", cur="GBP", p=by_ladder({1: 5.51, 5: 5.45, 10: 5.23, 20: 5.12, 50: 4.96, 100: 4.85, 500: 4.57, 1000: 3.86}, 1),
        label=f"list price {DATE} (Simply Bearings VA75 FKM ladder; NBR cheaper)",
        source="https://simplybearings.co.uk/shop/p515247/VA75-FKM-Rubber-V-Ring-For-Shafts-73-78mm/product_info.html", date=DATE,
        note="FKM price as an upper bound")
    put("ST-517", name="USB-C receptacle, vertical SMT, sealed IP67: GCT USB4725-03-C + silicone gasket USBTJ-04 (D89, D105)",
        cur="EUR", p=[1.4834 + 0.0856, 1.30720 + 0.0856, 1.24483 + 0.0856], supplier="GCT via DigiKey (2nd sources: Amphenol LTW "
        "UC-00PFFT-QF7001, Stewart SS-52400-012, Kycon KUSBV67X-SMT-CS-24-BTR)", process="bought; gasket fitted after reflow",
        label=f"list price {DATE} (DigiKey IE ladder for 2 x heads: 100 / 600 / 1,200 steps)",
        source="https://www.digikey.ie/en/products/detail/gct/USB4725-03-C/25576397 ; https://www.digikey.ie/en/products/detail/gct/USBTJ-04/16669071",
        date=DATE, note="3,347 connectors and 6,888 gaskets in stock at DigiKey. Not at LCSC: JLCPCB global sourcing or consigned parts. "
                        "P0/P1 keep GT-USB-7051A (D49)")
    put("ST-516", cur="USD", p=[3.20, 3.15, 3.10], label=f"list price {DATE} (FOB, tiers 2-499 / 500-999 / 1,000+)",
        source="https://tcclcd.en.made-in-china.com/product/RSjxoIAhXsrD/China-4-Pin-128X64-White-OLED-Module-Sh1106-Driver-1-3-Inch-Graphic-LCD-Display.html",
        date=DATE, note="4-pin I2C SH1106 module; pin order VCC-GND-SCL-SDA to confirm with the supplier")
    # Packaging (deliverable 10, tools/production/box_and_foam.py and box_print.py, prices read 7 Dec 2026)
    pk = _PACK
    foam_l = pk["foam"]["volume_m3"] * 1000.0
    scat = [2.43, 1.45, 1.43]                     # Scatole: 300 x 200 x 30 mm insert, cutting and set-up included
    foam = [x / 1.8 * foam_l for x in scat]       # per litre of foam, x the insert's litres
    label = [0.040 * 2, 0.038 * 2, 0.036 * 2]     # Munbyn 4 x 6 thermal labels (500 / 1,000 / 5,000 rolls): panel + box label
    put("ST-804", name="Shipping box RAJA CAD4535AES (double wall, 450 x 350 x 350) + PE foam insert (8 layers) + 2 labels",
        cur="EUR", p=[round(b + f + l, 2) for b, f, l in zip(pk["box"]["price_eur"], foam, label)], supplier="RAJA PT; foam converter (RFQ)",
        process="bought; insert CNC-cut at 100, die-cut from 500", label=f"list price 7 Dec 2026 (box, labels); foam est from the only EU instant price",
        source=pk["box"]["url"] + " ; https://www.scatole.com/internal-shaped-foam-studio ; "
               "https://de.munbyn.com/products/munbyn-4-x-6-versandetiketten-kit-auf-rolle-fur-paketversand",
        date="7 Dec 2026", note=f"foam {foam_l:.1f} L at Scatole's rate per litre (EUR {foam[0]:.2f} / {foam[1]:.2f} / {foam[2]:.2f}); an upper "
                        "estimate until the converter quotes (Foam Molders: USD 2-8 per die-cut insert at 5,000 a year)")
    put("ST-805", name="Quick-start card A6, 4/4 colour, 300 gsm", cur="EUR", p=[0.349, 0.0732, 0.0419], supplier="Onlineprinters",
        process="printed", label=f"list price 7 Dec 2026 (order of 100 / 500 / 1,000, net)",
        source="https://www.onlineprinters.ie/p/postcards-a6", date="7 Dec 2026", note="EUR 34.90 / 36.61 / 41.90 per order, 3 working days")


def load_master():
    rows = []
    with open(MASTER, newline="") as f:
        for r in csv.DictReader(f):
            q = float(r["Qty per head"])
            if q <= 0:
                continue
            rows.append(r)
    return rows


def interp500(p100, p1000):
    if p100 <= 0 or p1000 <= 0:
        return round((p100 + p1000) / 2, 4)
    return p100 * (p1000 / p100) ** math.log10(5)


def group_of(pid):
    n = int(pid.split("-")[1])
    return {2: "Axis cartridges (ST-2xx)", 3: "Structure, wedge, clamp, covers (ST-3xx)", 5: "Electronics (ST-5xx)",
            6: "Battery pack (ST-6xx)", 7: "Fasteners, seals, consumables (ST-7xx)", 8: "Accessories and packaging (ST-8xx)"}[n // 100]


# ----------------------------------------------------------------------------------------------- build the line list
def build_lines():
    """Returns a list of dicts: id, name, group, qty, process, make, supplier, cur, p (3 unit prices in cur),
    eur (3 unit prices EUR), label, source, date, case, note, customer (D13 customer-handled part)."""
    fx = INPUTS["usd_eur"][0]
    lines = []
    for r in load_master():
        pid = r["ID"]
        if pid in DROP:
            continue
        p100, p1000 = float(r["Unit price EUR @100"]), float(r["Unit price EUR @1000"])
        d = dict(id=pid, name=r["Name"], group=group_of(pid), qty=float(r["Qty per head"]),
                 process=r["Material (production)"], make=r["Make/Buy"], supplier=r["Supplier"], cur="EUR",
                 p=[p100, interp500(p100, p1000), p1000], label=r["Price source"] + "; 500 interpolated",
                 source="master-parts-list.csv (Phase 2-4)", date="20-24 Nov 2026", case="all", note=r["Note"])
        lines.append(d)
    for nl in NEW_LINES:
        lines.append(dict(nl))
    by = {d["id"]: d for d in lines}
    for pid, kw in PROD.items():
        if pid not in by:
            raise KeyError(f"PROD names {pid}, which is not in the master list or NEW_LINES")
        by[pid].update(kw)
    for pid, n in RFQ_ASKED.items():               # D133: which open RFQ will replace the estimate
        if pid in by:
            by[pid]["note"] = (by[pid]["note"] + "; " if by[pid]["note"] else "") + n
    for d in lines:
        d["p"] = [round(float(x), 4) for x in d["p"]]
        k = {"USD": fx, "GBP": INPUTS["gbp_eur"][0], "EUR": 1.0}[d["cur"]]
        d["eur"] = [round(x * k, 4) for x in d["p"]]
        d["line"] = [round(d["qty"] * x, 4) for x in d["eur"]]
    lines.sort(key=lambda d: (int(d["id"].split("-")[1]), d["id"]))
    return lines


def totals(lines):
    fx = INPUTS["usd_eur"][0]
    res = {}
    for case in ("sets", "housed"):
        mat = [sum(d["line"][i] for d in lines if d["case"] in ("all", case)) for i in range(3)]
        groups = {}
        for d in lines:
            if d["case"] in ("all", case):
                g = groups.setdefault(d["group"], [0.0, 0.0, 0.0])
                for i in range(3):
                    g[i] += d["line"][i]
        red = [sum(d["line"][i] for d in lines if d["case"] == case) for i in range(3)]
        rows = {}
        for i, v in enumerate(VOL):
            m = mat[i]
            scrap = m * INPUTS["scrap"][0]
            freight = m * INPUTS["freight"][0]
            duty = m * INPUTS["duty"][0]
            labour = INPUTS["labour_rate"][0][i] * INPUTS["labour_hours"][0][i]
            tool = sum((a * (fx if c == "USD" else 1.0)) for _, a, c, f, _, _ in TOOLING if v >= f)
            cogs = m + scrap + freight + duty + labour
            landed = cogs + tool / v
            rows[v] = dict(materials=round(m, 2), scrap=round(scrap, 2), freight=round(freight, 2), duty=round(duty, 2),
                           labour=round(labour, 2), cogs=round(cogs, 2), tooling_total=round(tool, 2),
                           tooling_per_head=round(tool / v, 2), landed=round(landed, 2), reducers=round(red[i], 2),
                           retail={f"{k:.1f}x": round(landed * k, 0) for k in INPUTS["markups"][0]},
                           retail_vat={f"{k:.1f}x": round(landed * k * (1 + INPUTS["vat"][0]), 0) for k in INPUTS["markups"][0]})
        res[case] = dict(by_volume=rows, groups={g: [round(x, 2) for x in v] for g, v in groups.items()})
    return res


# ----------------------------------------------------------------------------------------------- market (filled from research)
MARKET = [   # (product, price, currency, VAT, where, read, note, url) - read 6 Dec 2026 from the live pages
    ("Benro Polaris Astro", 999.00, "USD", "excl. sales tax", "Benro USA (official)", DATE,
     "3-axis head with Astro module. Out of stock at Benro USA until about 5 Feb 2027", "https://benrousa.com/polaris-astro-edition-3-axis/"),
    ("Benro Polaris Astro", 999.00, "USD", "excl. sales tax", "Adorama", DATE, "List 1,248.75, '20 % off'; unchanged since 24 Nov",
     "https://www.adorama.com/bebr209.html"),
    ("Benro Polaris Astro", 1080.06, "EUR", "incl. 19 % DE VAT (EUR 907.61 ex VAT)", "Calumet (DE)", DATE,
     "RRP EUR 1,270.00 incl. VAT = EUR 1,067.23 ex VAT; back in stock in 1-3 weeks",
     "https://www.calumet.de/product/benro-polaris-astro-3-achsen-kopf"),
    ("Benro Polaris Astro", 1100.00, "GBP", "incl. 20 % UK VAT (GBP 916.67 ex VAT)", "Park Cameras (UK)", DATE, "",
     "https://www.parkcameras.com/shop/benro-polaris-astro-3-axis-head_6375994k"),
    ("ZWO AM3N", 1499.00, "USD", "excl. sales tax", "ZWO global store (list price)", DATE,
     "Holiday sale USD 1,349 incl. a free TC40 tripod until about 3 Jan 2027", "https://www.zwoastro.com/product/am3n/"),
    ("ZWO AM3N", 1349.00, "USD", "excl. sales tax", "High Point Scientific (sale)", DATE,
     "Was 1,848 with TC40; sale price valid until 4 Jan 2027", "https://www.highpointscientific.com/zwo-am3-harmonic-drive-equatorial-mount-am3n-2025"),
    ("ZWO AM3N", 1790.00, "EUR", "incl. 19 % DE VAT (EUR 1,504.20 ex VAT)", "Teleskop-Express (DE), head only", DATE,
     "RRP EUR 1,990 incl. VAT = EUR 1,672 ex VAT; pre-order, expected 20 Dec 2026",
     "https://www.teleskop-express.de/en/asi-zwo-129/mounts-equatorial-with-goto-20/zwo-am3-harmonic-equatorial-mount-travelmount-head-19005"),
    ("ZWO AM3N", 1438.00, "GBP", "incl. 20 % UK VAT (GBP 1,198 ex VAT)", "First Light Optics (UK), head", DATE,
     "Was 1,599; Christmas sale to 3 Jan 2027", "https://www.firstlightoptics.com/zwo-mounts/zwo-am3n-harmonic-drive-equatorial-mount.html"),
    ("Asterra Z+", 699.00, "USD", "excl. tax", "The Asterra (official)", DATE,
     "Single-axis camera star tracker (5 kg, 850 g): a lighter class, not a 3-axis head. No EU retailer found",
     "https://www.theasterra.com/products/asterra-z-plus"),
]


# ----------------------------------------------------------------------------------------------- Excel
def build_xlsx(lines, tot, path):
    from openpyxl import Workbook
    from openpyxl.comments import Comment
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter as L

    F = "Arial"
    BLUE, GREEN = "0000FF", "008000"
    HEAD = PatternFill("solid", fgColor="0B1020")
    KEY = PatternFill("solid", fgColor="FFFF00")
    SUB = PatternFill("solid", fgColor="EDE6D8")
    thin = Side(style="thin", color="BBBBBB")
    eur = '#,##0.00;(#,##0.00);"-"'
    eur0 = '#,##0;(#,##0);"-"'

    def head(ws, row, names, widths=None):
        for j, n in enumerate(names, 1):
            c = ws.cell(row=row, column=j, value=n)
            c.font = Font(name=F, bold=True, color="EDE6D8")
            c.fill = HEAD
            c.alignment = Alignment(wrap_text=True, vertical="center")
        if widths:
            for j, w in enumerate(widths, 1):
                ws.column_dimensions[L(j)].width = w

    def font_all(ws):
        for row in ws.iter_rows():
            for c in row:
                if c.font is None or c.font.name != F:
                    c.font = Font(name=F, bold=c.font.bold if c.font else False,
                                  color=c.font.color if c.font and c.font.color else None,
                                  size=c.font.size if c.font and c.font.size else 10)

    wb = Workbook()
    # ---------------------------------------------------------------- Inputs
    wi = wb.active
    wi.title = "Inputs"
    wi["A1"] = "Canopus - production cost model: inputs"
    wi["A1"].font = Font(name=F, bold=True, size=14)
    wi["A2"] = (f"Built {DATE} by tools/production/cost_model.py. Blue cells are inputs: change them and every sheet "
                "recalculates. Yellow = key assumption. EUR without VAT unless stated.")
    head(wi, 4, ["Input", "100 heads", "500 heads", "1,000 heads", "Unit", "Source / basis"], [34, 12, 12, 12, 16, 110])
    REF = {}
    r = 5
    for key, label in (("usd_eur", "Exchange rate USD"), ("gbp_eur", "Exchange rate GBP"), ("master_usd_eur", "Rate of the master list"), ("vat", "VAT (Portugal)"),
                       ("scrap", "Scrap, rework, spares"), ("freight", "Inbound freight"), ("duty", "Import duty"),
                       ("labour_rate", "Labour rate"), ("labour_hours", "Assembly + test time"), ("markups", "Retail markups")):
        val, unit, src = INPUTS[key]
        wi.cell(row=r, column=1, value=label)
        if isinstance(val, tuple):
            for j, v in enumerate(val):
                c = wi.cell(row=r, column=2 + j, value=v)
                c.font = Font(name=F, color=BLUE)
            REF[key] = [f"Inputs!${L(2 + j)}${r}" for j in range(3)]
        else:
            c = wi.cell(row=r, column=2, value=val)
            c.font = Font(name=F, color=BLUE)
            REF[key] = f"Inputs!$B${r}"
        if key in ("vat", "scrap", "freight", "duty"):
            wi.cell(row=r, column=2).number_format = "0.0%"
        if key in ("scrap", "freight", "duty", "labour_hours", "usd_eur", "gbp_eur"):
            for j in range(3 if isinstance(val, tuple) else 1):
                wi.cell(row=r, column=2 + j).fill = KEY
        if key == "markups":
            for j in range(3):
                wi.cell(row=r, column=2 + j).number_format = '0.0"x"'
            wi.cell(row=4 + 0, column=1)
        wi.cell(row=r, column=5, value=unit)
        wi.cell(row=r, column=6, value=src).alignment = Alignment(wrap_text=True)
        r += 1
    wi.cell(row=r + 1, column=1, value="Markups apply to all three volumes: columns B-D of that row are 2.0x, 2.5x and 3.5x, "
            "not volumes.").font = Font(name=F, italic=True)
    wi.cell(row=r + 2, column=1, value="Price labels in Parts: quoted = supplier quote (none yet); list price = read from the "
            "supplier page on the date shown; est = estimate, basis in the note.").font = Font(name=F, italic=True)

    # ---------------------------------------------------------------- Parts
    wp = wb.create_sheet("Parts")
    cols = ["ID", "Name", "Group", "Case", "Qty per head", "Production process / material", "Make/Buy", "Supplier",
            "Price currency", "Unit @100", "Unit @500", "Unit @1000", "EUR per unit of currency",
            "Unit EUR @100", "Unit EUR @500", "Unit EUR @1000", "Line EUR @100", "Line EUR @500", "Line EUR @1000",
            "Price label", "Source", "Date read", "Note"]
    head(wp, 1, cols, [9, 52, 22, 8, 7, 30, 8, 30, 8, 10, 10, 10, 9, 10, 10, 10, 11, 11, 11, 28, 50, 12, 60])
    wp.freeze_panes = "C2"
    for i, d in enumerate(lines, 2):
        vals = [d["id"], d["name"], d["group"], d["case"], d["qty"], d["process"], d["make"], d["supplier"], d["cur"],
                d["p"][0], d["p"][1], d["p"][2]]
        for j, v in enumerate(vals, 1):
            c = wp.cell(row=i, column=j, value=v)
            if j in (5, 10, 11, 12):
                c.font = Font(name=F, color=BLUE)
            if j in (10, 11, 12):
                c.number_format = "#,##0.0000"
        wp.cell(row=i, column=13, value=f'=IF(I{i}="USD",{REF["usd_eur"]},IF(I{i}="GBP",{REF["gbp_eur"]},1))').number_format = "0.0000"
        for j, src in enumerate("JKL"):
            wp.cell(row=i, column=14 + j, value=f"={src}{i}*$M{i}").number_format = eur
            wp.cell(row=i, column=17 + j, value=f"=$E{i}*{L(14 + j)}{i}").number_format = eur
        wp.cell(row=i, column=20, value=d["label"])
        wp.cell(row=i, column=21, value=d["source"])
        wp.cell(row=i, column=22, value=d["date"])
        wp.cell(row=i, column=23, value=d["note"])
    last = len(lines) + 1
    tr = last + 2
    wp.cell(row=tr, column=2, value="Sum of every line (both reducer cases, so not a head cost: see Summary)").font = Font(name=F, italic=True)
    for j in range(3):
        c = wp.cell(row=tr, column=17 + j, value=f"=SUM({L(17 + j)}2:{L(17 + j)}{last})")
        c.number_format = eur
    wp.auto_filter.ref = f"A1:{L(len(cols))}{last}"

    # ---------------------------------------------------------------- Tooling
    wt = wb.create_sheet("Tooling")
    head(wt, 1, ["Tooling item", "Amount", "Currency", "EUR", "Paid from (heads)", "Label", "Basis"], [70, 12, 9, 12, 10, 8, 100])
    for i, (n, a, c, f, lab, basis) in enumerate(TOOLING, 2):
        wt.cell(row=i, column=1, value=n).alignment = Alignment(wrap_text=True)
        wt.cell(row=i, column=2, value=a).font = Font(name=F, color=BLUE)
        wt.cell(row=i, column=2).number_format = eur0
        wt.cell(row=i, column=3, value=c)
        wt.cell(row=i, column=4, value=f'=B{i}*IF(C{i}="USD",{REF["usd_eur"]},1)').number_format = eur0
        wt.cell(row=i, column=5, value=f).font = Font(name=F, color=BLUE)
        wt.cell(row=i, column=6, value=lab)
        wt.cell(row=i, column=7, value=basis).alignment = Alignment(wrap_text=True)
    tl = len(TOOLING) + 1
    TOOL_EUR, TOOL_FROM = f"Tooling!$D$2:$D${tl}", f"Tooling!$E$2:$E${tl}"

    # ---------------------------------------------------------------- Summary
    ws = wb.create_sheet("Summary", 0)
    ws["A1"] = "Canopus - landed cost per head and retail price (EUR, without VAT)"
    ws["A1"].font = Font(name=F, bold=True, size=14)
    ws["A2"] = ("Two reducer cases (D87). 'Component sets' is the production design: strain-wave sets in our own CNC housings "
                "with bought crossed-roller bearings. 'Housed units' keeps the P0/P1 LHT-class reducers. No supplier has quoted yet: "
                "every figure is a list price or an estimate (labels in Parts).")
    ws["A2"].alignment = Alignment(wrap_text=True)
    ws.merge_cells("A2:H2")
    ws.row_dimensions[2].height = 42
    ws.column_dimensions["A"].width = 46
    for c in "BCDEFGH":
        ws.column_dimensions[c].width = 13
    row = 4
    PQ = "Parts!$D$2:$D$%d" % last
    SUMREF = {}
    for case, title in (("sets", "Case 1 - component sets (production design, D87)"), ("housed", "Case 2 - housed units (as P0/P1)")):
        ws.cell(row=row, column=1, value=title).font = Font(name=F, bold=True, size=12)
        row += 1
        head(ws, row, ["Per head", "100 heads", "500 heads", "1,000 heads"])
        row += 1
        top = row
        items = ["Materials (parts list)", "Scrap, rework, spares", "Inbound freight", "Import duty", "Assembly and test labour",
                 "Cost of goods", "Tooling paid at this volume (total)", "Tooling per head", "Landed cost per head",
                 "of which the three reducers (+ bearings)"]
        for k, name in enumerate(items):
            ws.cell(row=row + k, column=1, value=name)
        for j in range(3):
            col = L(2 + j)
            lc = L(17 + j)
            rng = f"Parts!${lc}$2:${lc}${last}"
            vol = VOL[j]
            ws[f"{col}{row}"] = f'=SUMIFS({rng},{PQ},"all")+SUMIFS({rng},{PQ},"{case}")'
            ws[f"{col}{row + 1}"] = f"={col}{row}*{REF['scrap']}"
            ws[f"{col}{row + 2}"] = f"={col}{row}*{REF['freight']}"
            ws[f"{col}{row + 3}"] = f"={col}{row}*{REF['duty']}"
            ws[f"{col}{row + 4}"] = f"={REF['labour_rate'][j]}*{REF['labour_hours'][j]}"
            ws[f"{col}{row + 5}"] = f"=SUM({col}{row}:{col}{row + 4})"
            ws[f"{col}{row + 6}"] = f'=SUMIFS({TOOL_EUR},{TOOL_FROM},"<="&{vol})'
            ws[f"{col}{row + 7}"] = f"={col}{row + 6}/{vol}"
            ws[f"{col}{row + 8}"] = f"={col}{row + 5}+{col}{row + 7}"
            ws[f"{col}{row + 9}"] = f'=SUMIFS({rng},{PQ},"{case}")'
            for k in range(10):
                ws[f"{col}{row + k}"].number_format = eur
            for k in (5, 8):
                ws[f"{col}{row + k}"].font = Font(name=F, bold=True)
        for k in (5, 8):
            ws.cell(row=row + k, column=1).font = Font(name=F, bold=True)
            for j in range(4):
                ws.cell(row=row + k, column=1 + j).fill = SUB
        landed_row = row + 8
        SUMREF[case] = landed_row
        row += 11
        head(ws, row, ["Retail before VAT", "100 heads", "500 heads", "1,000 heads", "with 23 % VAT @100", "@500", "@1000"])
        row += 1
        for m in range(3):
            ws.cell(row=row, column=1, value=f"=TEXT({REF['markups'][m]},\"0.0\")&\"x landed\"")
            for j in range(3):
                col = L(2 + j)
                c = ws[f"{col}{row}"]
                c.value = f"={col}{landed_row}*{REF['markups'][m]}"
                c.number_format = eur0
                c2 = ws.cell(row=row, column=5 + j, value=f"={col}{row}*(1+{REF['vat']})")
                c2.number_format = eur0
            row += 1
        row += 1
        ws.cell(row=row, column=1, value="Materials by group").font = Font(name=F, bold=True)
        row += 1
        groups = sorted({d["group"] for d in lines}, key=lambda g: g[-6:])
        for g in groups:
            ws.cell(row=row, column=1, value=g)
            for j in range(3):
                lc = L(17 + j)
                rng = f"Parts!${lc}$2:${lc}${last}"
                gq = f"Parts!$C$2:$C${last}"
                c = ws.cell(row=row, column=2 + j,
                            value=f'=SUMIFS({rng},{gq},$A{row},{PQ},"all")+SUMIFS({rng},{gq},$A{row},{PQ},"{case}")')
                c.number_format = eur
            row += 1
        row += 2

    # target check
    ws.cell(row=row, column=1, value="Working retail figure (docs/08-production.md)").font = Font(name=F, bold=True)
    row += 1
    ws.cell(row=row, column=1, value="Working retail before VAT")
    ws.cell(row=row, column=2, value=1700).font = Font(name=F, color=BLUE)
    ws.cell(row=row, column=2).number_format = eur0
    wr = row
    row += 1
    ws.cell(row=row, column=1, value="Landed-cost ceiling it was set against")
    ws.cell(row=row, column=2, value=800).font = Font(name=F, color=BLUE)
    ws.cell(row=row, column=2).number_format = eur0
    ceil_row = row
    row += 1
    ws.cell(row=row, column=1, value="Markup it gives on case 1 at 1,000 heads")
    ws.cell(row=row, column=2, value=f"=B{wr}/D{SUMREF['sets']}").number_format = '0.00"x"'
    row += 1
    ws.cell(row=row, column=1, value="Case 1 at 1,000 heads within the ceiling?")
    ws.cell(row=row, column=2, value=f'=IF(D{SUMREF["sets"]}<=B{ceil_row},"yes","no")')
    row += 1
    ws.cell(row=row, column=1, value="Case 1 at 1,000 heads: gap to the ceiling")
    ws.cell(row=row, column=2, value=f"=D{SUMREF['sets']}-B{ceil_row}").number_format = eur

    # ---------------------------------------------------------------- Market
    wm = wb.create_sheet("Market")
    head(wm, 1, ["Product", "Price", "Currency", "VAT", "Where", "Read", "Note", "URL"], [26, 10, 9, 14, 30, 12, 60, 70])
    for i, m in enumerate(MARKET, 2):
        for j, v in enumerate(m, 1):
            c = wm.cell(row=i, column=j, value=v)
            if j == 2:
                c.number_format = "#,##0.00"
                c.font = Font(name=F, color=BLUE)

    # ---------------------------------------------------------------- Sources
    wsrc = wb.create_sheet("Notes")
    wsrc.column_dimensions["A"].width = 150
    for i, t in enumerate(NOTES, 1):
        wsrc.cell(row=i, column=1, value=t).alignment = Alignment(wrap_text=True)

    for w in wb.worksheets:
        font_all(w)
    wb.save(path)


NOTES = [
    "Canopus production cost model - notes (Phase 8 deliverable 11, built 6 Dec 2026 by tools/production/cost_model.py)",
    "",
    "Status: no supplier has quoted yet (CAN-RFQ-001 sent date pending). Every price is a list price read on the date shown or an "
    "estimate with its basis. P0 and P1 have not been built or measured, so labour hours and scrap are estimates too.",
    "Starting point: hardware/bom/master-parts-list.csv (Phase 2-4). Lines not refreshed keep that price; their 500-head price is "
    "interpolated on a log-log line between 100 and 1,000.",
    "Production design applied: D87 (component sets + crossed-roller bearings, case 1), D88 (CNC cartridge housings; body and tower "
    "MJF; covers MJF at 100 and moulded from aluminium tools at 1,000 - and at 500 (D107)), D89 (sealed USB-C, "
    "ST-517 = GCT USB4725-03-C + gasket, D105), D90 (scarce chips), D92 (assembly in Portugal), D98 (O-ring cord gaskets).",
    "Bought quantity per price step = quantity per head x heads (e.g. TMC2209 at 100 heads = 300 pieces).",
    "Exchange rates: ECB reference rates of 4 Dec 2026 (EUR 1 = USD 1.0801 = GBP 0.83413). The master list used USD 1 = EUR 0.91.",
    "Landed cost = materials x (1 + scrap + freight + duty) + labour + tooling / heads. Tooling is paid again for each column "
    "(each column is a separate run of that size, not a cumulative total).",
    "Retail = landed x markup (spec 9.3). VAT 23 % (Portugal) only for comparing with shop prices.",
    "Market prices were read on 6 Dec 2026 from the pages listed in the Market sheet; several big shops block scripted reading "
    "(Newegg, B&H, Agena, Astroshop.eu, Wex, Amazon).",
    "Sites that blocked price reading on 6 Dec: NKON, Alibaba (captcha), Mouser, Farnell, RS, DigiKey (curl; DigiKey PT read through "
    "a browser fetch). Their figures are from the last successful read where used.",
    "Reducer component-set and crossed-roller bearing prices are the weakest numbers (no maker publishes them): replace them from "
    "CAN-RFQ-001 first.",
]


def write_csv(lines, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ID", "Name", "Group", "Case", "Qty per head", "Production process / material", "Make/Buy", "Supplier",
                    "Price currency", "Unit @100", "Unit @500", "Unit @1000", "Unit EUR @100", "Unit EUR @500", "Unit EUR @1000",
                    "Line EUR @100", "Line EUR @500", "Line EUR @1000", "Price label", "Source", "Date read", "Note"])
        for d in lines:
            w.writerow([d["id"], d["name"], d["group"], d["case"], f"{d['qty']:g}", d["process"], d["make"], d["supplier"], d["cur"]] +
                       [f"{x:.4f}" for x in d["p"]] + [f"{x:.2f}" for x in d["eur"]] + [f"{x:.2f}" for x in d["line"]] +
                       [d["label"], d["source"], d["date"], d["note"]])


def main():
    apply_production()
    lines = build_lines()
    tot = totals(lines)
    os.makedirs(OUT_DIR, exist_ok=True)
    write_csv(lines, CSV_OUT)
    build_xlsx(lines, tot, XLSX_OUT)
    with open(JSON_OUT, "w") as f:
        json.dump(dict(date=DATE, inputs={k: v[0] for k, v in INPUTS.items()}, totals=tot, lines=len(lines),
                       tooling=[dict(name=t[0], amount=t[1], currency=t[2], from_heads=t[3]) for t in TOOLING]), f, indent=1)
    for case in ("sets", "housed"):
        for v in VOL:
            t = tot[case]["by_volume"][v]
            print(f"{case:7s} {v:5d}: materials {t['materials']:8.2f}  cogs {t['cogs']:8.2f}  tooling/head {t['tooling_per_head']:7.2f}  "
                  f"landed {t['landed']:8.2f}  reducers {t['reducers']:7.2f}")
    return lines, tot


if __name__ == "__main__":
    main()
