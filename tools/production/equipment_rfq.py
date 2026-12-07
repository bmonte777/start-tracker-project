"""Canopus - Phase 8: line equipment RFQ CAN-RFQ-002 (D108), supplier-facing, with the researched list prices.

Writes into hardware/production/rfq/equipment/:
  equipment-list.csv               every line: spec, recommended model, list price excl. VAT, source URL, how it was read
  canopus-equipment-rfq.html       the request (Day/Night toggle on screen; prints light)
  canopus-equipment-rfq.pdf        the same, printed by headless Chrome (attach this one)
  canopus-equipment-quote-form.xlsx  reply form: one yellow row per line
  message.txt                      text to paste into a distributor's contact form or e-mail

The list is the station equipment of hardware/production/assembly/assembly-line-plan.md section 2 (approved 7 Dec 2026,
D108: price it now, buy at the P2 gate). Prices read on the web on 7 Dec 2026; "search result" and "estimate" lines are
not verified. EUR excl. VAT (German shop prices / 1.19, Portuguese / 1.23, Spanish / 1.21, Belgian / 1.21).

Run:  python3 tools/production/equipment_rfq.py      (needs openpyxl; Chrome or /opt/pw-browsers/chromium for the PDF)
"""
import csv
import html
import os
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
from reducer_rfq import CSS, JS  # noqa: E402  (same supplier-facing look as CAN-RFQ-001)

OUT = os.path.join(ROOT, "hardware", "production", "rfq", "equipment")
RFQ_NO = "CAN-RFQ-002"
DATE = "7 December 2026"
REPLY_BY = "15 January 2027"
READ = "7 Dec 2026"

# id, item, qty, station, specification, recommended (maker model), supplier, unit EUR excl. VAT, URL, basis, alternative
LINES = [
    ("E01", "Heat-set insert press with depth stop", 1, "S1",
     "Bench press for brass heat-set inserts in MJF PA12; adjustable positive depth stop (insert flush to 0.1 mm); takes a 90 W iron",
     "INUX3D VLMP heat-set insert press", "INUX3D shop (EU)", 79.99,
     "https://shop.inux3d.com/en/3d-printing/178-vlmp-heat-set-insert-press.html", "search result",
     "Mintion Nutopress Pro, EUR 41.05 (3DJake PT; no depth stop stated)"),
    ("E02", "Soldering iron for the insert press", 1, "S1", "90 W, T18 tips, with stand",
     "ruthex 900M", "3DJake Portugal", 39.42, "https://www.3djake.pt/ruthex/900m-loetkolben", "page read", ""),
    ("E03", "Insert tips M3, M4, M5", 1, "S1", "Tip set for heat-set inserts, 900M/T18 adapter, M2 to M8",
     "ruthex tip set", "3DJake Portugal", 14.22, "https://www.3djake.pt/ruthex/loetspitzen-einschmelzhilfe-set", "page read",
     "back in stock 15 Dec 2026"),
    ("E04", "Battery spot welder", 1, "S1",
     "Capacitive or ultracapacitor welder for 0.15 mm pure nickel on 21700 cells; pulse energy set per weld; mains or supply powered",
     "keenlab kWeld kit + kCap + kSupply + housings", "keenlab (Germany)", 419.00,
     "https://www.keenlab.de/index.php/product-category/kspot-welder-kit/", "page read",
     "Glitter 801H, about EUR 304 (eBay.de, not verified)"),
    ("E05", "DC supply for the spot welder charger", 1, "S1", "24 V, 5 A", "any 24 V / 5 A bench adapter", "—", 30.00, "",
     "estimate", ""),
    ("E06", "Cell tester", 1, "S1", "4-wire, 1 kHz AC internal resistance and voltage, 21700 cells (match within 10 mV, 10 %)",
     "Vapcell YR-1035+", "akkuteile.de (Germany)", 50.34,
     "https://www.akkuteile.de/en/charger/accessories-and-spare-parts/yr-1035-professional-internal-resistance-tester-for-batteries-up-to-100-volts_400012_3540",
     "search result", "RC3563, about EUR 42 + shipping (Fruugo)"),
    ("E07", "Pack charger rack: lab supplies", 2, "S1",
     "2-channel CC/CV supply, 0-32 V / 0-5 A per channel; two units = four packs to storage voltage (7.70 V, 1 A) through blade adapters",
     "UNI-T P3305-II", "reichelt (Germany)", 217.48,
     "https://www.reichelt.de/de/en/shop/search/labornetzger%C3%A4t%202%20kan%C3%A4le%2030%20V", "page read",
     "Korad KA3305P (programmable), EUR 217.65 (welectron)"),
    ("E08", "Gauge interface (SMBus)", 1, "S1", "USB to SMBus interface for the BQ40Z50 gauge (Battery Management Studio)",
     "Texas Instruments EV2400", "Digi-Key Portugal", 234.36,
     "https://www.digikey.pt/en/products/detail/texas-instruments/EV2400/2749408", "page read", ""),
    ("E09", "Torque screwdriver, low range", 1, "S2-S4", "Adjustable, 0.3-1.2 N·m, 1/4\" hex bits (reducer screws at 0.6 N·m)",
     "Wera 7440 Kraftform (05074700001)", "voelkner (Germany)", 83.08,
     "https://www.voelkner.de/products/229445/Wera-7440-Werkstatt-Drehmoment-Schraubendreher-0.3-1.2-Nm.html", "page read", ""),
    ("E10", "Torque screwdriver, high range", 1, "S2-S4", "Adjustable, about 1.0-5.0 N·m, 1/4\" hex bits",
     "Wiha TorqueVario-S 26626, 0.8-5.0 N·m", "Alternate (Germany)", 114.20,
     "https://www.alternate.de/Wiha/Drehmoment-Schraubendreher-TorqueVario-S-electric/html/product/1738239", "page read", ""),
    ("E11", "Torque checker for the daily audit", 1, "S2-S4",
     "Electronic torque tester, 0.25-10 N·m, peak hold; accuracy ±1 % or better at 0.6 N·m (please confirm)",
     "Gedore CL 10 S Capture Lite (3297896)", "RS Germany", 1057.59, "https://de.rs-online.com/web/p/drehmomentprufgerate/2522775",
     "search result", "Wiha QuickCheck 42086, EUR 177.85 (fixed 2.8 N·m only)"),
    ("E12", "Arbor press", 1, "S2, S3", "1 t, at least 120 mm opening (bushings, dowels, component sets)",
     "Holzmann DOP 1000", "voelkner via testberichte.de", 53.82, "https://www.testberichte.de/heimwerkerbedarf/werkstattpressen.html",
     "page read", ""),
    ("E13", "Belt tension meter", 1, "S2", "Sonic tension reading of GT2 belts at 290 Hz ±15 Hz",
     "Gates phone app (free); Gates Sonic 550C only if the app proves unreliable", "app store", 0.00,
     "https://www.gates.com/us/en/knowledge-center/mobile-apps/gates-belt-drive-mobile-app.html", "search result",
     "Gates Sonic 550C, EUR 1,555.97 (Hilger u. Kern)"),
    ("E14", "Test stand: USB-C load", 2, "S5", "USB electronic load, 4-25 V, up to 5 A, 35 W (15 W on port B)",
     "Joy-IT JT-HD35", "reichelt (Germany)", 18.91, "https://www.reichelt.com/de/en/shop/product/electronic_load_usb_tester_35_w-243375",
     "page read", ""),
    ("E15", "Test stand: USB-PD trigger", 2, "S5", "USB-C PD trigger to terminal block (9 V request on port B)",
     "DEBO USB-PD 1", "reichelt (Germany)", 8.82, "https://www.reichelt.de/de/en/shop/search/usb-pd%20trigger", "page read", ""),
    ("E16", "Test stand: shutter tester", 2, "S5", "2.5 mm stereo cable to two LEDs (focus, release) in a small box",
     "Goobay 50457 cable + LEDs, resistors, coin cell, box", "reichelt (cable)", 9.34,
     "https://www.reichelt.de/de/en/shop/search/klinkenstecker%202,5%20mm%20stereo", "estimate", "cable read on the page; parts estimated"),
    ("E17", "Test stand: USB-C PD charger", 2, "S5", "65 W USB-C PD", "Anker 715 Nano II 65 W (A2663)", "Anker store Spain", 21.48,
     "https://www.anker.com/es/products/a2663", "page read", "UGREEN Nexode 65 W"),
    ("E18", "Test stand: stud base", 2, "S5", "Aluminium plate 200 × 200 × 10 mm with a 3/8\"-16 stud (ST-903, made at JLCCNC)",
     "ST-903 plate (JLCCNC) + SmallRig 1065 stud", "JLCCNC / Photospecialist", 48.09,
     "https://www.photospecialist.ie/smallrig-1065-double-head-stud-2pcs-pack-with-3-8-to-3-8-thread", "estimate", ""),
    ("E19", "Station laptop", 1, "S4, S5", "Windows 11, 16 GB RAM, 512 GB SSD, Wi-Fi, 2 × USB",
     "Lenovo V15 G5 IRL, i5-13420H, 16 GB, 512 GB", "PcComponentes Portugal", 603.78,
     "https://www.pccomponentes.pt/portateis/lenovo/16gb-ram", "page read", "ThinkPad T14 G1 refurbished, EUR 308.13"),
    ("E20", "Label printer", 1, "S5", "Laminated tape up to 36 mm, 360 dpi, Wi-Fi/USB, Windows driver (serial and QR labels, 62 × 36 mm)",
     "Brother PT-P900Wc", "reichelt (Germany)", 247.90, "https://www.reichelt.de/de/en/shop/search/brother%20pt-p", "page read",
     "Zebra ZD421t (media not priced)"),
    ("E21", "Label tape", 5, "S5", "Laminated 36 mm × 8 m, black on white (about 120 serial labels per cassette)",
     "Brother TZe-261", "Bechtle (Belgium)", 28.99,
     "https://www.bechtle.com/be/shop/brother-tze-261-36mmx8m-label-tape-white--696152--p", "search result", ""),
    ("E22", "ESD mat and wrist strap", 1, "S4", "Bench mat about 900 × 600 mm with earth cord and wrist strap",
     "Weller T0051403699 mat set", "reichelt (Germany)", 70.92, "https://www.reichelt.de/de/en/shop/search/esd%20matte", "page read",
     "Bernstein 9-354-B set"),
    ("E23", "Barcode / QR scanner", 1, "S1", "2D USB scanner with hands-free stand (kit check, serial labels)",
     "Zebra DS2208-SR USB + stand kit", "Bechtle Portugal", 93.99,
     "https://www.bechtle.com/pt-en/shop/zebra-ds2208-sr-scanner-usb-plus-stand-kit--4148403--p", "page read", "Delock 90557"),
]

# what is added at the 1,000-head pace (assembly line plan: electric torque driver)
LATER = [
    ("E24", "Electric torque screwdriver (1,000 heads)", 1, "S2", "Clutch driver 0.29-1.86 N·m, lever start, ESD",
     "Kilews SKD-BN519L-ESD", "DPV Elektronik (Germany)", 514.00,
     "https://www.dpv-elektronik.de/Products/Electric-screwdrivers/Electric-screwdrivers-2/Kilews-series-BN-500/ESD-electric-screwdriver-BN512L.html?language=en",
     "page read", "HIOS BLG-5000-OPC"),
    ("E25", "Power supply for E24", 1, "S2", "Kilews 32 V supply", "Kilews SKP-32BC-60W", "DPV Elektronik (Germany)", 147.00,
     "https://www.dpv-elektronik.de/Products/Electric-screwdrivers/Electric-screwdrivers-2/Kilews-series-BN-500/ESD-electric-screwdriver-BN512L.html?language=en",
     "page read", ""),
]

COST_MODEL_LINE = 6481.0      # EUR, "fixtures, board jigs and test station" in tools/production/cost_model.py


def total(lines):
    return sum(q * p for _, _, q, _, _, _, _, p, _, _, _ in lines)


def eur(v):
    return f"{v:,.2f}"


def write_csv(path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["line", "item", "qty", "station", "specification", "recommended", "supplier", "unit_eur_excl_vat",
                    "line_eur_excl_vat", "source_url", "read_on", "basis", "alternative", "stage"])
        for stage, lines in (("P2", LINES), ("1000 heads", LATER)):
            for i, it, q, st, spec, rec, sup, p, url, basis, alt in lines:
                w.writerow([i, it, q, st, spec, rec, sup, f"{p:.2f}", f"{q * p:.2f}", url, READ, basis, alt, stage])


def build_html():
    e = html.escape

    def rows(lines):
        out = []
        for i, it, q, st, spec, rec, sup, p, url, basis, alt in lines:
            src = f'<a href="{e(url)}">{e(sup)}</a>' if url else e(sup)
            flag = "" if basis == "page read" else f' <span class="small">({e(basis)})</span>'
            out.append(f"<tr><td>{i}</td><td><b>{e(it)}</b><br><span class=\"small\">{e(spec)}</span></td><td>{q}</td>"
                       f"<td>{e(rec)}{('<br><span class=small>or ' + e(alt) + '</span>') if alt else ''}</td>"
                       f"<td>{src}{flag}</td><td style=\"text-align:right\">{eur(p)}</td><td style=\"text-align:right\">{eur(q * p)}</td></tr>")
        return "".join(out)
    t1, t2 = total(LINES), total(LATER)
    unver = sum(q * p for _, _, q, _, _, _, _, p, _, b, _ in LINES if b != "page read")
    head = "<tr><th>Line</th><th>Item and specification</th><th>Qty</th><th>Our reference model</th><th>List price seen at</th><th>Unit EUR</th><th>Line EUR</th></tr>"
    return f"""<!doctype html>
<html lang="en" data-theme="day"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Canopus — Request for quotation {RFQ_NO}: assembly and test equipment</title><style>{CSS}@media print{{table.long{{break-inside:auto}}table.long tr{{break-inside:avoid}}}}</style></head>
<body><div class="wrap">
<div class="top"><div>
<h1>Request for quotation — assembly and test equipment</h1>
<p class="meta"><b>Canopus</b> motorised astro head · RFQ <b>{RFQ_NO}</b> · issued <b>{DATE}</b> · please reply by <b>{REPLY_BY}</b> · Lisbon, Portugal</p>
</div><button class="theme" id="theme" type="button" aria-label="Switch between day and night display">Night</button></div>

<div class="box"><b>In short.</b> We are setting up a small assembly line in Portugal (two people, six stations) for a battery-powered
3-axis camera head and ask for a quote on the bench equipment below: one set, delivered to Lisbon, ordered in 2027 for the pilot batch.
Quote the whole list or any part of it. Equal or better models are welcome; please name them. Prices in the table are the list prices we found
(EUR excl. VAT, {READ}) and are only a reference. The reply form is attached (<i>canopus-equipment-quote-form.xlsx</i>).</div>

<h2>1. What to quote (one set, pilot line)</h2>
<table class="long">{head}{rows(LINES)}
<tr><th colspan="6" style="text-align:right">Total at the list prices we found, excl. VAT</th><th style="text-align:right">{eur(t1)}</th></tr></table>
<p class="small">Stations: S1 kit check, inserts and battery packs; S2 cartridges; S3 head mechanics; S4 electronics; S5 end-of-line test.
Lines marked "search result" or "estimate" are prices we could not read on the shop page (EUR {eur(unver)} of the total).</p>

<h2>2. Optional, for the 1,000-head pace</h2>
<table>{head}{rows(LATER)}
<tr><th colspan="6" style="text-align:right">Added, excl. VAT</th><th style="text-align:right">{eur(t2)}</th></tr></table>

<h2>3. Requirements that matter to us</h2>
<ul>
<li><b>E01:</b> the press must have a positive, adjustable depth stop; inserts are M3, M4 and M5 brass into PA12 (MJF).</li>
<li><b>E04:</b> repeatable welds on 0.15 mm pure nickel to Molicel P50B 21700 cells, 16 welds per pack, about 100 packs a year at first.</li>
<li><b>E09–E11:</b> most screws are set at 0.6 N·m. Please state the checker's accuracy at 0.6 N·m and include a calibration certificate.</li>
<li><b>E20–E21:</b> labels must survive outdoor use (dew, sun, cold); the printer must print from Windows (we send PDF or images).</li>
<li>Everything runs on 230 V / 50 Hz with EU plugs.</li></ul>

<h2>4. Commercial</h2>
<ul><li>Unit price per line, excl. VAT, and the total; delivery DAP Lisbon, Portugal; lead time per line.</li>
<li>Stock today, quote validity, payment terms and warranty; calibration certificate prices (E09, E10, E11).</li>
<li>We buy as a business with an EU VAT number.</li></ul>

<h2>5. How to reply</h2>
<p>Fill in the attached form (one row per line; leave lines you do not sell empty) or reply to the message this file came with, using the
line numbers (E01–E25). Thank you.</p>
<p class="small">Canopus · {RFQ_NO} · {DATE}. Equipment list from the Canopus assembly line plan, section 2.</p>
</div><script>{JS}</script></body></html>
"""


def build_xlsx(path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    y = PatternFill("solid", fgColor="FFF2CC")
    wb = Workbook()
    ws = wb.active
    ws.title = "Quote"
    ws["A1"] = f"Canopus — quote form, RFQ {RFQ_NO} (assembly and test equipment)"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f"Issued {DATE}; please reply by {REPLY_BY}. Fill in the yellow cells. Prices in EUR excl. VAT."
    ws["A3"] = "Supplier:"
    ws["B3"].fill = y
    ws["D3"] = "Quote date / validity:"
    ws["F3"].fill = y
    hdr = ["Line", "Item", "Qty", "Our reference model", "Reference price (EUR, list)", "Your model / part number", "Unit price",
           "Line total", "In stock (yes/no)", "Lead time (days)", "Remarks"]
    ws.append([])
    ws.append(hdr)
    for c in ws[5]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="E8DCC2")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    row = 6
    for lines in (LINES, LATER):
        for i, it, q, st, spec, rec, sup, p, url, basis, alt in lines:
            ws.append([i, it, q, rec, p, None, None, f"=IF(G{row}=\"\",\"\",C{row}*G{row})", None, None, None])
            for col in "FGIJK":
                ws[f"{col}{row}"].fill = y
            ws[f"E{row}"].number_format = "#,##0.00"
            ws[f"G{row}"].number_format = "#,##0.00"
            ws[f"H{row}"].number_format = "#,##0.00"
            row += 1
    ws.cell(row=row, column=7, value="Total").font = Font(bold=True)
    ws.cell(row=row, column=8, value=f"=SUM(H6:H{row - 1})").number_format = "#,##0.00"
    row += 2
    for k, text in enumerate(["Delivery DAP Lisbon, Portugal (EUR):", "Payment terms:", "Warranty:",
                              "Torque checker accuracy at 0.6 N·m and calibration certificate price:"]):
        ws.cell(row=row + k, column=1, value=text).font = Font(bold=True)
        ws.cell(row=row + k, column=6).fill = y
    for col, w in zip("ABCDEFGHIJK", (6, 40, 5, 42, 14, 26, 11, 12, 10, 10, 30)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A6"
    wb.save(path)


MESSAGE = f"""Subject: RFQ {RFQ_NO} - assembly and test bench equipment, one set, delivery Lisbon (Canopus)

Hello,

We are setting up a small assembly line in Lisbon for our camera head Canopus and would like a quote for the bench
equipment in the attached list (23 lines, one set, plus 2 optional lines): heat-set insert press, battery spot
welder, cell tester, two lab power supplies, TI EV2400, torque screwdrivers and a torque checker, arbor press,
USB test loads, a label printer with laminated tape, ESD mat, barcode scanner and a Windows laptop.

Please quote the lines you sell (equal or better models welcome), with delivery DAP Lisbon, lead times and stock.
The attached PDF gives the requirements; the Excel form is for your prices. We buy as a business with an EU VAT number.

Reply by {REPLY_BY} if possible. Thank you.

Canopus
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    write_csv(os.path.join(OUT, "equipment-list.csv"))
    hp = os.path.join(OUT, "canopus-equipment-rfq.html")
    with open(hp, "w", encoding="utf-8") as f:
        f.write(build_html())
    build_xlsx(os.path.join(OUT, "canopus-equipment-quote-form.xlsx"))
    with open(os.path.join(OUT, "message.txt"), "w", encoding="utf-8") as f:
        f.write(MESSAGE)
    chrome = shutil.which("google-chrome") or "/opt/pw-browsers/chromium"
    pdf = os.path.join(OUT, "canopus-equipment-rfq.pdf")
    subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", "file://" + hp], check=True, capture_output=True)
    t1, t2 = total(LINES), total(LATER)
    print(f"P2 set EUR {t1:,.2f} excl. VAT ({t1 * 1.23:,.2f} incl. 23 %); +{t2:,.2f} at 1,000 heads; "
          f"cost model line EUR {COST_MODEL_LINE:,.0f} leaves {COST_MODEL_LINE - t1:,.0f} for fixtures and jigs")


if __name__ == "__main__":
    main()
