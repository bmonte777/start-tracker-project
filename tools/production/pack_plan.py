"""Canopus - Phase 8: battery pack build plan (D109) and the pack RFQ CAN-RFQ-003 to two EU pack assemblers.

D109 (7 Dec 2026): packs are built by us at S1 for P2 and the first 100 heads; for 500 heads and up an RFQ goes to two
EU pack assemblers and the cheaper landed pack wins. Cells, ST-602 board and shell stay our design either way.

Writes:
  hardware/production/packs/pack-build-plan.md     the plan: process, checks, records, costs, when to switch
  hardware/production/packs/pack-build-plan.html   the same with a Day/Night toggle
  hardware/production/packs/pack-cost.json         own-build cost per pack and the break-even price for a bought pack
  hardware/production/packs/pack-record-template.csv  one row per pack (S1 record)
  hardware/production/rfq/battery-pack/            RFQ CAN-RFQ-003: canopus-pack-rfq.html/.pdf, quote form .xlsx,
                                                   canopus-pack-drawings.zip, message.txt (README.md is hand-written)

Inputs: hardware/bom/production-parts-list.csv (ST-6xx prices), hardware/production/assembly/operations.csv and line.json
(timed pack operations), tools/production/equipment_rfq.py (pack equipment prices), web research of 7 Dec 2026 (sources
below; "snippet" = read from a search result, not the page).

Run:  python3 tools/production/pack_plan.py      (needs openpyxl; Chrome or /opt/pw-browsers/chromium for the PDF)
"""
import csv
import html
import json
import os
import re
import sys
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
from reducer_rfq import CSS, JS, TD, rfq_top  # noqa: E402
import equipment_rfq  # noqa: E402

OUT = os.path.join(ROOT, "hardware", "production", "packs")
RFQ = os.path.join(ROOT, "hardware", "production", "rfq", "battery-pack")
RFQ_NO = "CAN-RFQ-003"
DATE = "7 December 2026"
REPLY_BY = "22 January 2027"
VOLS = (100, 500, 1000)

# ---------------------------------------------------------------- inputs read from the repo
PACK_IDS = ("ST-601", "ST-602", "ST-603", "ST-604", "ST-605", "ST-606", "ST-607", "ST-608", "ST-610", "ST-611", "ST-612",
            "ST-613", "ST-614")
CELL_ID = "ST-601"
KIT_IDS = ("ST-602", "ST-603", "ST-604", "ST-605", "ST-606", "ST-608", "ST-610", "ST-611", "ST-612", "ST-613", "ST-614")  # what we would consign


def parts():
    out = {}
    with open(os.path.join(ROOT, "hardware", "bom", "production-parts-list.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["ID"] in PACK_IDS:
                out[r["ID"]] = dict(name=r["Name"], qty=float(r["Qty per head"]),
                                    line=[float(r[f"Line EUR @{n}"]) for n in VOLS], label=r["Price label"])
    assert set(out) == set(PACK_IDS), set(PACK_IDS) - set(out)
    return out


def pack_minutes():
    """Operator minutes per pack from the line model (S1 pack rows + the pack shell screws)."""
    m = 0.0
    with open(os.path.join(ROOT, "hardware", "production", "assembly", "operations.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["station"] == "S1" and (r["operation"].startswith("Battery pack") or "Pack shell" in r["operation"]):
                m += float(r["minutes"])
    line = json.load(open(os.path.join(ROOT, "hardware", "production", "assembly", "line.json")))
    return m, line["allowance"], {int(k): v for k, v in line["learning"].items()}


LABOUR_RATE = (25.0, 24.0, 22.0)       # EUR per hour, cost model input labour_rate (spec 9.1)
CONSUMABLES = 0.46                     # EUR per pack: 4 fish-paper rings (EUR 0.033) + 0.5 m Kapton (EUR 0.65/m); est
CELL_SCRAP = 0.03                      # cells rejected at the match check (est; P2 sets it)
PACK_EQUIP = ("E04", "E05", "E06", "E07", "E08")   # spot welder + supply, cell tester, charger rack, EV2400


def equipment():
    rows = {i: (it, q * p) for i, it, q, _, _, _, _, p, _, _, _ in equipment_rfq.LINES}
    return {i: rows[i] for i in PACK_EQUIP}


def costs():
    P = parts()
    mins, allow, learn = pack_minutes()
    eq = equipment()
    eq_total = sum(v for _, v in eq.values())
    res = {}
    for j, n in enumerate(VOLS):
        cells = P[CELL_ID]["line"][j] * (1 + CELL_SCRAP)
        nickel = P["ST-607"]["line"][j]
        kit = sum(P[i]["line"][j] for i in KIT_IDS)
        lab_h = mins * (1 + allow) * learn[n] / 60.0
        labour = lab_h * LABOUR_RATE[j]
        own = cells + nickel + kit + CONSUMABLES + labour
        # what a bought pack has to beat: the parts the assembler would supply plus our labour. The kit (board, shell,
        # holders, connector, seal, light pipe, overlay, RTV) is consigned and costs the same either way.
        breakeven_a = cells + nickel + CONSUMABLES + labour          # option A: assembler buys the cells
        breakeven_b = nickel + CONSUMABLES + labour                  # option B: we consign the cells too
        res[n] = dict(cells=round(cells, 2), nickel=round(nickel, 2), kit=round(kit, 2), consumables=CONSUMABLES,
                      labour_min=round(lab_h * 60, 1), labour=round(labour, 2), own_total=round(own, 2),
                      breakeven_option_a=round(breakeven_a, 2), breakeven_option_b=round(breakeven_b, 2))
    return dict(per_volume=res, operator_min_raw=round(mins, 2), allowance=allow, learning=learn,
                labour_rate=LABOUR_RATE, cell_scrap=CELL_SCRAP,
                equipment={i: dict(item=it, eur=round(v, 2)) for i, (it, v) in eq.items()},
                equipment_total=round(eq_total, 2), equipment_per_pack_first_100=round(eq_total / 100, 2),
                parts={i: dict(name=P[i]["name"], line=P[i]["line"], label=P[i]["label"]) for i in PACK_IDS})


# ---------------------------------------------------------------- the process
STEPS = [
    ("1", "Cells in (per lot)", "Log the lot and date code. Measure every cell on the cell tester (E06): open-circuit voltage "
     "and 1 kHz AC resistance; write both on the cell with a paint pen and in the lot sheet. Reject a cell above the lot "
     "median resistance + 20 % or below 3.0 V. One cell in 50: full capacity test on the charger rack (≥ 4,850 mAh)",
     "per cell 10 s", "Cell tester, lot sheet"),
    ("2", "Match", "Pick four cells within 10 mV and 10 % resistance of each other (the in-process check in the line plan). "
     "Two of them make each parallel group", "in step 1", "Lot sheet"),
    ("3", "Load the nest", "Fish-paper ring on each positive end. Cells into the two end holders ST-606, holders into the pack "
     "welding nest ST-921 (fixture), polarity by the marks moulded in the holder", "—", "ST-921 nest"),
    ("4", "Weld", "0.15 × 8 mm pure nickel (Ni200/201) strips from the strip set ST-607: series link and the two parallel "
     "links, 16 welds, two pulses per weld point. Energy set on the welder (E04) from the first-pack peel test",
     "16 × 5 s", "Spot welder"),
    ("5", "Peel test", "First pack of every session: weld a strip to a scrap cell with the same setting and tear it off. Pass: "
     "the strip tears around the weld, leaving nickel on the cell. Log the setting and the result",
     "1 per session", "Scrap cells, pliers"),
    ("6", "Board", "Kapton over the strip edges near the cell cans. Solder the ST-602 board's five tabs to the strips "
     "(B+, BM, B−, and the two sense tabs), 320 °C, under 3 s per joint, no flux on the cells", "5 × 20 s", "Iron, Kapton"),
    ("7", "Gauge", "EV2400 on the blade connector (through the adapter ST-922). Wake the gauge with the charger, load the "
     "golden image (data memory, one file for all packs), write the pack serial, calibrate voltage, current and "
     "temperature, seal. TI method: data-memory programming for mass production (SLUA743); TI's BQ-PRODUCTION-SW does "
     "golden image + calibration in one run", "2 min", "EV2400, laptop"),
    ("8", "Close", "Foam seal ST-610 on the lower shell's wall top (adhesive side down, over the four screw bosses), light "
     "pipe ST-611 onto its pad, upper shell ST-612, four screws (ST-605/612) until the rim stops on the lower shell. The "
     "blade connector ST-608 was bonded into the lower shell's window with RTV silicone (ST-614) in a batch the day before; "
     "window overlay ST-613 on the upper shell (D129, D130; RTV bead 30 s and overlay 15 s are in the line model, station S1)",
     "1.4 min", "Torque screwdriver"),
    ("9", "Charge and check", "On the charger rack (E07): charge to the storage voltage 7.70 V at 1 A (about 90 min, "
     "unattended). Read the gauge: cell voltages within 30 mV (pending P1, row 9), cycle count 0, state of health 100 %, "
     "no safety or permanent-fail flag, sealed. One pack in 50: a full learning cycle (discharge on the USB load E14 "
     "through ST-922, then charge)", "2 min + 90 min rack", "Charger rack, EV2400"),
    ("10", "Label and record", "Pack serial label (CANPK-<batch>-<nnnn>, same printer and tape as the heads) on the shell "
     "underside; one row in the pack record. The pack goes into the box of the head with the same number", "in step 9",
     "Label printer, pack record"),
]

RECORD_FIELDS = ["pack_serial", "date", "operator", "cell_lot", "cell1_v", "cell1_mohm", "cell2_v", "cell2_mohm", "cell3_v",
                 "cell3_mohm", "cell4_v", "cell4_mohm", "weld_setting", "peel_test_today", "gauge_image", "gauge_serial",
                 "cal_done", "sealed", "storage_v", "cell_dv_mv", "cycle_count", "soh_pct", "flags", "learning_cycle",
                 "verdict", "head_serial", "note"]

SOURCES = [
    ("TI SLUA743, bq40z50 data memory programming for mass production", "https://www.ti.com/lit/pdf/slua743"),
    ("TI BQ-PRODUCTION-SW (golden image and calibration)", "https://www.ti.com/tool/BQPRODUCTION"),
    ("Jauch battery development (prototypes and small series built in Germany; UN 38.3 in-house)",
     "https://www.jauch.com/en-INT/consulting/battery_development"),
    ("AceOn battery pack assembly (no strict MOQ; 21700; spot welding; BMS fitted)",
     "https://www.aceongroup.com/custom-battery-packs/battery-pack-manufacturing/battery-pack-assembly/"),
    ("AceOn contact form", "https://www.aceongroup.com/contact-us/"),
    ("EDM Tech, Oiã (Aveiro), custom batteries", "https://edmtech.pt/baterias-en"),
    ("Cell Pack Solutions (UK), MOQ 10 packs on stocked cells (snippet)", "https://cellpacksolutions.co.uk/services/custom-battery-packs/"),
    ("akkuteile.de Molicel P50B, EUR 7.48 net single", "https://www.akkuteile.de/en/lithium-ionen-battery/size-21700/molicel/molicel-inr21700-p50b-5000mah-60a-3-6-3-7v-li-ion-battery_100638_3505"),
    ("18650BatteryStore P50B tiers (USD 7.25 at 100+, 6.25 at 1,000+)", "https://www.18650batterystore.com/products/molicel-21700-p50b-5000mah-50a-battery"),
    ("Rotorama fish-paper rings, EUR 1.59 per sheet of 48", "https://www.rotorama.com/product/liion+fishpaper"),
    ("asmetec Kapton tape K-60-019, EUR 21.50 net per 33 m", "https://www.asmetec-shop.de/de/Polyimid-Klebeband-K60-019.html"),
    ("Pure nickel strip 0.15 × 8 mm, about EUR 0.70–1.71 per m (snippet)", "https://www.ebay.de/itm/157212521800"),
]


def build_md(c):
    pv = c["per_volume"]
    L = []
    a = L.append
    a("# Canopus — battery pack build plan (ST-050)\n")
    a(f"Phase 8, D109. {DATE}. Rev A. Generated by `tools/production/pack_plan.py` (edit the script, not this file).\n")
    a("**D109:** we build the packs ourselves at S1 for P2 and the first 100 heads. For 500 heads and up, RFQ "
      f"{RFQ_NO} goes to two EU pack assemblers and the cheaper landed pack wins. Cells, the ST-602 board and the shell "
      "stay our design either way; the pack stays tool-free for the customer and sealed (D13). **Nothing here has been "
      "built:** times are estimates until P2, prices are list prices (7 Dec 2026).\n")
    a("## 1. The pack\n")
    a("2S2P, four Molicel INR21700-P50B (ST-601), 7.2 V nominal, 10 Ah, 72 Wh. ST-602 board: BQ40Z50-R2 gauge and "
      "protector (ST-603), BQ294700 second-level protector and a three-terminal fuse (ST-604), four LEDs and a button. "
      "Two end holders ST-606, shell halves ST-605/612 with the die-cut foam seal ST-610, light pipe ST-611 behind a window "
      "overlay ST-613, 5-way blade connector ST-608 bonded in a closed window with RTV (ST-614). Outside 50 × 50 × 103 mm.\n")
    a("## 2. Build steps (S1, the helper)\n")
    a("| # | Step | What | Time | Tools |\n|---|---|---|---|---|")
    for n, s, w, t, tool in STEPS:
        a(f"| {n} | {s} | {w} | {t} | {tool} |")
    a(f"\nOperator time per pack: **{c['operator_min_raw']:.1f} min** from the line model "
      f"(`operations.csv`), {c['operator_min_raw'] * (1 + c['allowance']):.1f} min with the 15 % allowance; "
      "plus 90 min on the rack, unattended. The rack takes four packs, so it keeps up with 5–6 heads a day.\n")
    a("## 3. Checks and limits\n")
    a("| Check | Limit | Where | Status |\n|---|---|---|---|")
    for r in [("Cell open-circuit voltage", "≥ 3.0 V, and within 10 mV in a pack", "step 1–2", "working value"),
              ("Cell AC resistance (1 kHz)", "≤ lot median + 20 %; within 10 % in a pack", "step 1–2", "working value"),
              ("Cell capacity, 1 in 50", "≥ 4,850 mAh", "step 1", "Molicel minimum"),
              ("Weld peel test", "strip tears around the weld", "step 5, every session", "set on P2"),
              ("Pack cell balance after charge", "≤ 30 mV", "step 9", "pending P1, row 9"),
              ("Gauge", "sealed, cycle count 0, SoH 100 %, no flags", "step 9", "—"),
              ("Learning cycle, 1 in 50", "full capacity ≥ 9,700 mAh", "step 9", "working value")]:
        a("| " + " | ".join(r) + " |")
    a("\nA pack that fails is opened only before the shell is closed; after that it is scrapped (cells to recycling). "
      "Every pack has a row in the pack record (`pack-record-template.csv`) kept against its serial.\n")
    a("## 4. Storage and handling at S1\n")
    a("Cells stay in their supplier boxes in a closed steel cabinet until step 1; finished packs at storage voltage on "
      "the shelf next to it. The welder and the rack sit on a non-flammable bench top. A damaged or hot cell goes into "
      "the sand bucket under the bench.\n")
    a("## 5. Cost per pack, own build (EUR)\n")
    a("| | 100 heads | 500 heads | 1,000 heads |\n|---|---|---|---|")
    for key, lab in [("cells", f"4 cells (+{int(CELL_SCRAP * 100)} % rejected at matching)"), ("nickel", "Nickel strip set ST-607"),
                     ("kit", "Board, gauge, protector + fuse, shell, holders, connector, gasket, light pipe"),
                     ("consumables", "Fish paper, Kapton"), ("labour", "Labour")]:
        a(f"| {lab} | " + " | ".join(f"{pv[n][key]:.2f}" for n in VOLS) + " |")
    a("| Labour minutes (with allowance and learning) | " + " | ".join(f"{pv[n]['labour_min']:.1f}" for n in VOLS) + " |")
    a("| **Own pack** | " + " | ".join(f"**{pv[n]['own_total']:.2f}**" for n in VOLS) + " |")
    a(f"\nEquipment used only for packs (from the equipment RFQ): spot welder and its supply, cell tester, charger rack "
      f"and EV2400, **EUR {c['equipment_total']:,.2f}**, or EUR {c['equipment_per_pack_first_100']:.2f} a pack over the "
      "first 100. It is bought once for the line (D108) and stays useful for repairs and spare packs after a switch.\n")
    a("## 6. When to switch to a bought pack\n")
    a("The kit (board, shell, holders, connector, gasket, light pipe) is ours and is consigned to the assembler, so it "
      "costs the same either way. A bought pack is worth it when the assembler's price per pack, delivered to Lisbon, "
      "is below what we spend on the rest:\n")
    a("| Break-even price per pack, delivered | 500 heads | 1,000 heads |\n|---|---|---|")
    a("| Option A: assembler buys the cells | " + " | ".join(f"EUR {pv[n]['breakeven_option_a']:.2f}" for n in VOLS[1:]) + " |")
    a("| Option B: we consign the cells | " + " | ".join(f"EUR {pv[n]['breakeven_option_b']:.2f}" for n in VOLS[1:]) + " |")
    a("\nOption B leaves only welding, gauge work and test to the assembler: worth it only if their labour is cheaper "
      "than ours, or the line needs the helper's time (at 1,000 heads the two people are busy about three days in four, "
      "line plan section 1). Our labour is only EUR 3–4 a pack, so a bought pack wins only if the assembler buys "
      "cells well below our price or the helper's time is needed; expect the quotes to show that. They go into this "
      "table; the switch is a decision for Bruno at the 500-head order.\n")
    a(f"## 7. RFQ {RFQ_NO} (500 heads and up)\n")
    a("In `hardware/production/rfq/battery-pack/`: to **Jauch Quartz** (Villingen-Schwenningen, Germany: prototypes "
      "and small series built in Germany, UN 38.3 in its own lab) and **AceOn Group** (Telford, UK: no strict MOQ, "
      "21700 and spot welding listed). Reserves: **EDM Tech** (Oiã, Aveiro, Portugal; local, own BMS work) and "
      "**Cell Pack Solutions** (UK, MOQ 10 packs on stocked cells). The RFQ asks for both options, 500 and 1,000 a year, "
      "ten samples, the transport test (UN 38.3) and its summary, and whether they accept our boards and golden image.\n")
    a("## 8. Pending\n")
    a("| What | Filled by |\n|---|---|\n| Weld energy and pulse count | first P2 packs, peel test |\n"
      "| Cell match limits and reject rate | P2 cell lots |\n| Pack balance limit (30 mV) | P1, row 9 |\n"
      f"| Pack operator time ({c['operator_min_raw']:.0f} min est) | P2 stopwatch |\n| Golden image file | first ST-602 on the bench (P0/P1, bqStudio) |\n"
      "| Assembler prices | RFQ replies |\n")
    a("## Sources (read 7 Dec 2026)\n")
    for t, u in SOURCES:
        a(f"- [{t}]({u})")
    return "\n".join(L) + "\n"


def md_to_html(md, title):
    """Small Markdown subset (headings, tables, paragraphs, lists, bold, code, links) to the RFQ look."""
    e = html.escape

    def inline(s):
        s = e(s)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
        return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    out, rows, ul = [], [], False
    for line in md.split("\n") + [""]:
        if line.startswith("|"):
            cells = [x.strip() for x in line.strip("|").split("|")]
            if not all(re.fullmatch(r"-+", x) for x in cells):
                rows.append(cells)
            continue
        if rows:
            out.append("<table>" + "".join("<tr>" + "".join(f"<{'th' if i == 0 else 'td'}>{inline(x)}</{'th' if i == 0 else 'td'}>"
                                                         for x in r) + "</tr>" for i, r in enumerate(rows)) + "</table>")
            rows = []
        if line.startswith("- "):
            if not ul:
                out.append("<ul>")
                ul = True
            out.append(f"<li>{inline(line[2:])}</li>")
            continue
        if ul:
            out.append("</ul>")
            ul = False
        if line.startswith("# "):
            out.append(f'<div class="tn-top">{TD.theme_button()}</div>{TD.NIGHT_DEFS}'
                       + TD.plate(inline(line[2:]), "Production plan"))
        elif line.startswith("## "):
            out.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.strip():
            out.append(f"<p>{inline(line)}</p>")
    return (f'<!doctype html><html lang="en" data-theme="day"><head><meta charset="utf-8"><meta name="viewport" '
            f'content="width=device-width,initial-scale=1"><title>{e(title)}</title><style>{CSS}'
            '@media print{table{break-inside:auto}tr{break-inside:avoid}}</style></head><body><div class="wrap">'
            + "\n".join(out) + f"</div><script>{JS}</script></body></html>\n")


# ---------------------------------------------------------------- the RFQ
RFQ_LINES = [
    ("A", "Complete pack, assembler buys the cells",
     "4 × Molicel INR21700-P50B bought by you; ST-602 boards and the shell kit consigned by us; cell sort and match, "
     "welding, board soldering, gauge golden image + calibration + seal, closing, end-of-line test, charge to 7.70 V, label"),
    ("B", "Build to print, cells consigned",
     "As A, with the cells supplied by us (Molicel P50B, one lot per call-off)"),
    ("C", "Option: ST-602 board made by you",
     "Board from our fab files (2-layer PCB, BOM, placement file) instead of consigned boards; add its price to A or B"),
    ("S", "Samples", "10 packs to option A before the first call-off, with their test records"),
    ("T", "Transport test (UN 38.3) and test summary", "For the pack as built; state cost, number of packs needed and lead time"),
]


def build_rfq_html(c):
    e = html.escape
    lines = "".join(f"<tr><td><b>{i}</b></td><td><b>{e(t)}</b><br><span class=small>{e(d)}</span></td></tr>"
                    for i, t, d in RFQ_LINES)
    return f"""<!doctype html>
<html lang="en" data-theme="day"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Canopus — Request for quotation {RFQ_NO}: 2S2P 21700 battery pack</title><style>{CSS}@media print{{table{{break-inside:auto}}tr{{break-inside:avoid}}}}</style></head>
<body><div class="wrap">
{rfq_top("Request for quotation — 2S2P 21700 battery pack",
         f"<b>Canopus</b> motorised astro head · RFQ <b>{RFQ_NO}</b> · issued <b>{DATE}</b> · please reply by <b>{REPLY_BY}</b> · Lisbon, Portugal",
         f"Request for quotation {RFQ_NO}")}

<div class="box"><b>In short.</b> Canopus is a battery-powered 3-axis camera head made in Portugal. Its swappable pack is a
2S2P of Molicel P50B cells with our own gauge board (TI BQ40Z50-R2) in our own sealed shell. We build the first packs
ourselves and are looking for an assembler from <b>500 packs a year</b> (then 1,000). Please quote the lines below; the
reply form is attached (<i>canopus-pack-quote-form.xlsx</i>), drawings and STEP files are in <i>canopus-pack-drawings.zip</i>.</div>

<h2>1. The pack (ST-050)</h2>
<table>
<tr><th>Cells</th><td>4 × Molicel INR21700-P50B (5,000 mAh), 2 in series × 2 in parallel</td></tr>
<tr><th>Pack</th><td>7.2 V nominal, 10 Ah, 72 Wh; continuous discharge under 6 A</td></tr>
<tr><th>Board (ST-602)</th><td>2-layer, 5 solder tabs to the cell strips; BQ40Z50-R2 gauge and protector, BQ294700 second-level
protector with a 15 A three-terminal fuse, 4 LEDs and a button; SMBus on the 5-way blade connector</td></tr>
<tr><th>Interconnect</th><td>0.15 × 8 mm pure nickel (Ni200/201), resistance spot welded, 16 welds per pack</td></tr>
<tr><th>Mechanics</th><td>two cell end holders (ST-606), shell halves ST-605 / ST-612 with a die-cut foam seal (ST-610), light pipe
(ST-611) behind a window overlay (ST-613), blade connector bonded with RTV silicone (ST-614), four screws; outside 50 × 50 × 103 mm. Shell parts are MJF PA12 now and injection-moulded from 500 heads</td></tr>
<tr><th>Gauge set-up</th><td>one golden image (data memory file) from us, pack serial written per pack, voltage / current /
temperature calibration, then sealed</td></tr>
</table>

<h2>2. What to quote</h2>
<table><tr><th>Line</th><th>Scope</th></tr>{lines}</table>
<p>Quantities: <b>500 and 1,000 packs a year</b>, called off in lots of 100. Prices per pack excl. VAT, delivered DAP Lisbon,
Portugal, packed for transport as lithium-ion batteries.</p>

<h2>3. Process and test we need</h2>
<ul>
<li><b>Cell sorting:</b> every cell measured (open-circuit voltage, 1 kHz AC resistance); the four cells of a pack within
10 mV and 10 % resistance. Please state your own limits if tighter.</li>
<li><b>Welding:</b> please state resistance or laser welding and your weld check (peel or pull test, how often).</li>
<li><b>Gauge:</b> golden image loaded, serial written, calibrated and sealed with TI tools (EV2400 / BQ-PRODUCTION-SW or
your own). Can you work from our golden image file?</li>
<li><b>End-of-line test, one record per pack serial:</b> pack voltage, cell voltages (≤ 30 mV apart after charge), gauge read
(sealed, cycle count 0, state of health 100 %, no safety flags), charge and discharge path working. One pack in 50: full
capacity (≥ 9,700 mAh).</li>
<li><b>Shipping state:</b> charged to 7.70 V (storage voltage), label with our serial format.</li>
<li><b>Transport test:</b> UN 38.3 on the pack as built and the test summary; please quote it (line T).</li>
</ul>

<h2>4. Questions</h2>
<ol>
<li>Do you accept consigned boards (ST-602, made at JLCPCB) and consigned shell kits? Incoming inspection you would do?</li>
<li>Your price for Molicel P50B at 2,000 and 4,000 cells a year, and the cell MOQ (option A).</li>
<li>Welding method, cell-sorting equipment and limits, and your test equipment for the gauge.</li>
<li>NRE: welding fixture, test fixture, gauge programming set-up. One-off or per lot?</li>
<li>Lead time for the samples (line S) and for a lot of 100; stock you would hold for us.</li>
<li>Can you take over the shell closing (foam seal, four screws, connector bonding) or should packs come back open?</li>
</ol>

<h2>5. Commercial</h2>
<ul><li>Unit price per pack at 500 and 1,000 a year, options A and B; option C as an adder.</li>
<li>NRE and fixtures, samples, UN 38.3 test; payment terms, quote validity, warranty on workmanship.</li>
<li>We buy as a business with an EU VAT number.</li></ul>

<h2>6. Attached</h2>
<p><i>canopus-pack-drawings.zip</i>: production drawings rev D (PDF) and STEP of the shell halves ST-605 / ST-612, holders ST-606,
foam seal ST-610 and light pipe ST-611, and the window overlay ST-613 rev A (DXF for the two die-cut parts); the ST-602 board as STEP and its schematic. Gerbers, BOM and placement on request (option C).</p>
<p class="small">Canopus · {RFQ_NO} · {DATE}.</p>
</div><script>{JS}</script></body></html>
"""


def build_rfq_xlsx(path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    y = PatternFill("solid", fgColor="FFF2CC")
    wb = Workbook()
    ws = wb.active
    ws.title = "Quote"
    ws["A1"] = f"Canopus — quote form, RFQ {RFQ_NO} (2S2P 21700 battery pack ST-050)"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f"Issued {DATE}; please reply by {REPLY_BY}. Fill in the yellow cells. EUR excl. VAT, DAP Lisbon, Portugal."
    ws["A3"] = "Supplier:"
    ws["B3"].fill = y
    ws["D3"] = "Quote date / validity:"
    ws["E3"].fill = y
    hdr = ["Line", "Scope", "Price per pack at 500 / year", "Price per pack at 1,000 / year", "One-off (NRE, fixtures, test)",
           "Lead time (weeks)", "Remarks"]
    ws.append([])
    ws.append(hdr)
    for c in ws[5]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="E8DCC2")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    r = 6
    for i, t, d in RFQ_LINES:
        ws.append([i, f"{t}: {d}"])
        ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        for col in "CDEFG":
            ws[f"{col}{r}"].fill = y
            if col in "CDE":
                ws[f"{col}{r}"].number_format = "#,##0.00"
        r += 1
    r += 1
    qs = ["Consigned boards and shell kits accepted? Incoming inspection:", "Molicel P50B price at 2,000 / 4,000 cells a year; MOQ:",
          "Welding method and weld check:", "Cell sorting limits and equipment:", "Gauge programming tools; can you use our golden image?",
          "Shell closing by you (gasket, 4 screws)?", "Payment terms:", "Warranty:"]
    for k, q in enumerate(qs):
        ws.cell(row=r + k, column=1, value=q).font = Font(bold=True)
        ws.cell(row=r + k, column=4).fill = y
    for col, w in zip("ABCDEFG", (6, 70, 16, 16, 18, 12, 30)):
        ws.column_dimensions[col].width = w
    wb.save(path)


MESSAGE = f"""Subject: RFQ {RFQ_NO} - 2S2P 21700 battery pack (Molicel P50B, own BMS board and shell), 500-1,000 a year (Canopus)

Hello,

We make Canopus, a battery-powered camera head, in Portugal. Its swappable battery is a 2S2P pack of four Molicel
INR21700-P50B cells with our own gauge board (TI BQ40Z50-R2) in our own sealed shell, 72 Wh.

We are looking for an assembler from 500 packs a year (then 1,000), called off in lots of 100: cell sorting, spot
welding, soldering our board, loading our gauge image and calibrating, closing, end-of-line test and charge to
storage voltage. We would like a price with your cells (option A) and with our cells (option B), 10 samples, and the
UN 38.3 test for the pack.

The attached PDF gives the details and questions, the Excel form is for your prices and the zip holds the drawings
and STEP files. We buy as a business with an EU VAT number.

Reply by {REPLY_BY} if possible. Thank you.

Canopus
"""


def write_zip(path):
    # production revisions of deliverable 2 (8 Dec 2026): rev D, overlay rev A
    D = "hardware/production/drawings/"
    files = [(D + f"{pid}-rev-{rv}.{ext}", f"{pid}-{nm}-rev-{rv}.{ext}")
             for pid, rv, nm in (("ST-605", "D", "pack-shell-lower"), ("ST-612", "D", "pack-shell-upper"),
                                 ("ST-606", "D", "cell-holder"), ("ST-610", "D", "pack-seal"), ("ST-611", "D", "light-pipe"),
                                 ("ST-613", "A", "window-overlay"))
             for ext in ("pdf", "step")]
    files += [(D + "ST-610-rev-D.dxf", "ST-610-pack-seal-rev-D.dxf"), (D + "ST-613-rev-A.dxf", "ST-613-window-overlay-rev-A.dxf"),
              ("hardware/electronics/fab/st-602/st-602.step", "ST-602-board.step"),
              ("hardware/electronics/fab/st-602/st-602-schematic.pdf", "ST-602-schematic.pdf")]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for src, name in files:
            p = os.path.join(ROOT, src)
            if os.path.exists(p):
                z.write(p, name)
            else:
                print("missing for the zip:", src)
        names = z.namelist()
    return names


def print_pdf(html_path, pdf_path):
    TD.print_pdf(html_path, pdf_path)


def selftest(c):
    pv = c["per_volume"]
    assert 7.0 < c["operator_min_raw"] < 10.0, c["operator_min_raw"]
    for n in VOLS:
        assert abs(pv[n]["own_total"] - (pv[n]["cells"] + pv[n]["nickel"] + pv[n]["kit"] + pv[n]["consumables"] + pv[n]["labour"])) < 0.02
        assert pv[n]["breakeven_option_b"] < pv[n]["breakeven_option_a"] < pv[n]["own_total"]
    assert pv[100]["own_total"] > pv[1000]["own_total"]
    assert abs(c["equipment_total"] - 1168.66) < 0.01, c["equipment_total"]


def main():
    c = costs()
    selftest(c)
    os.makedirs(OUT, exist_ok=True)
    md = build_md(c)
    open(os.path.join(OUT, "pack-build-plan.md"), "w", encoding="utf-8").write(md)
    open(os.path.join(OUT, "pack-build-plan.html"), "w", encoding="utf-8").write(md_to_html(md, "Canopus — battery pack build plan"))
    json.dump(c, open(os.path.join(OUT, "pack-cost.json"), "w"), indent=1)
    with open(os.path.join(OUT, "pack-record-template.csv"), "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(RECORD_FIELDS)
    os.makedirs(RFQ, exist_ok=True)
    hp = os.path.join(RFQ, "canopus-pack-rfq.html")
    open(hp, "w", encoding="utf-8").write(build_rfq_html(c))
    print_pdf(hp, os.path.join(RFQ, "canopus-pack-rfq.pdf"))
    build_rfq_xlsx(os.path.join(RFQ, "canopus-pack-quote-form.xlsx"))
    open(os.path.join(RFQ, "message.txt"), "w", encoding="utf-8").write(MESSAGE)
    names = write_zip(os.path.join(RFQ, "canopus-pack-drawings.zip"))
    pv = c["per_volume"]
    print(f"self-test ok; own pack EUR {pv[100]['own_total']:.2f} / {pv[500]['own_total']:.2f} / {pv[1000]['own_total']:.2f}; "
          f"break-even A {pv[500]['breakeven_option_a']:.2f} / {pv[1000]['breakeven_option_a']:.2f}, "
          f"B {pv[500]['breakeven_option_b']:.2f} / {pv[1000]['breakeven_option_b']:.2f}; {c['operator_min_raw']} op min; zip {len(names)} files")


if __name__ == "__main__":
    main()
