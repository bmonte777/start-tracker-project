"""Canopus - Phase 8: RFQ CAN-RFQ-007 for the drive parts and the Arca clamp (D131): stepper motors, GT2 pulleys, belts.

Bought catalogue parts, asked as OEM / volume prices. One request, one line per part; each supplier quotes its lines.
Quantities per head and specifications come from the production parts list (hardware/bom/production-parts-list.csv)
and the CAD parameters (hardware/cad/stcad/params.py). The 60T pulley ST-205 waits for Laifual's reducer drawing (D85):
it is listed "drawing to follow". Writes
  hardware/production/rfq/motors-pulleys-belts-clamp/canopus-drive-rfq.html / .pdf   the request (Day/Night toggle)
  hardware/production/rfq/motors-pulleys-belts-clamp/canopus-drive-quote-form.xlsx    reply form, one yellow row per line
  hardware/production/rfq/motors-pulleys-belts-clamp/message-*.txt                    texts to paste, one per supplier kind
  hardware/production/rfq/motors-pulleys-belts-clamp/rfq.json                         what the RFQ asks (cost model, self-test)
The README in that folder (who, why, how to send) is written by hand.

Run:  python3 tools/production/drive_rfq.py            (needs openpyxl; Chromium for the PDF)
      python3 tools/production/drive_rfq.py --check    self-test only
"""
import csv
import html
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))
from reducer_rfq import CSS, JS, rfq_top  # noqa: E402
from pack_plan import print_pdf  # noqa: E402

RFQ = os.path.join(ROOT, "hardware", "production", "rfq", "motors-pulleys-belts-clamp")
PARTS_CSV = os.path.join(ROOT, "hardware", "bom", "production-parts-list.csv")
RFQ_NO = "CAN-RFQ-007"
DATE = "8 December 2026"
REPLY_BY = "15 January 2027"
VOLS = (100, 500, 1000)       # heads a year

# line, part, who quotes it (kind), name, specification, per head
LINES = [
    ("R1", "ST-203", "motor", "Stepper motor NEMA 17, 38 mm (altitude, roll)",
     "StepperOnline 17HE15-1504S or equal: 1.8 deg, 42 N.cm holding, 1.5 A, 42 x 42 x 38 mm, 5 mm shaft with D-flat, 4 wires. "
     "OEM option: leads cut to 80 mm and crimped into a JST PHR-4 housing (SPH-002T-P0.5S contacts) in the order "
     "1 A+ black, 2 A- blue, 3 B+ green, 4 B- red", 2),
    ("R2", "ST-214", "motor", "Stepper motor NEMA 17, 48 mm (azimuth)",
     "StepperOnline 17HS19-2004S1 or equal: 1.8 deg, 59 N.cm holding, 2.0 A, 42 x 42 x 48 mm, 5 mm shaft with D-flat, 4 wires. "
     "OEM option: leads cut to 80 mm, JST PHR-4 in the order 1 A+ black, 2 A- green, 3 B+ red, 4 B- blue", 1),
    ("R3", "ST-203/214", "motor", "Option: 10 k B3950 NTC bead glued to each motor body",
     "Bead next to the lead exit with thermal epoxy, two 100 mm leads, ends stripped and tinned (we solder them to our board)", 3),
    ("P1", "ST-204", "pulley", "GT2 pulley 20 teeth for 9 mm belt, bore 5 mm",
     "Aluminium 6061, anodised; 2 mm GT2 profile (Gates 2MGT compatible); 10 mm tooth width, flanges 18 mm, hub 13 mm x 6 mm; "
     "two M4 set screws at 90 deg (2 mm hex key); bore 5 H7; radial run-out (TIR) of the teeth to the bore 0.03 mm or less", 3),
    ("P2", "ST-205", "pulley", "GT2 pulley 60 teeth for 9 mm belt, hollow bore (drawing to follow)",
     "Aluminium 6061, anodised; 10 mm tooth width, flange 42 mm, hub 32 mm x 4 mm; four M3 holes bolt it to the reducer input; "
     "bore and bolt pattern from the reducer maker's drawing, which we are waiting for: quote a budget price now, firm price "
     "on the drawing", 3),
    ("B1", "ST-206", "belt", "Timing belt 2 mm GT, 9 mm wide, closed loop: 200 mm (100 teeth) or 202 mm (101 teeth)",
     "Gates PowerGrip GT3 2MGT, 9 mm: 200-2MGT-09 (North American list, Gates 9400-2100) or 202-2MGT3-9 (European list); "
     "quote the one you stock, we can use either. Or a proven equal with glass or aramid cord (state which); one batch per lot", 3),
    ("C1", "ST-314", "clamp", "Arca-Swiss clamp, 60 mm, screw knob",
     "60 mm jaw, screw knob, safety stop; at most 13 mm high from base to jaw top and at most 75 g (it sets our clamp height); "
     "3/8\"-16 centre thread in the base for one screw from below, two anti-twist holes or pins welcome; black anodised. "
     "Reference: Sunwayfoto DDC-60i (71 g, 13 mm high). OEM option: our logo laser-marked on the side", 1),
]
KINDS = {
    "motor": "stepper-motor maker",
    "pulley": "pulley maker or machining shop",
    "belt": "Gates distributor",
    "clamp": "camera-support maker",
}
EXTRA = [
    ("S", "Samples", "Motors: 6 of each type (R1/R2 with the OEM leads if offered); pulleys: 10 of P1; belts: 10; clamps: 3"),
    ("L", "Lead time and minimum order", "Per line: weeks from order, minimum per call-off, and the stock you hold for us if any"),
]


def parts_list():
    with open(PARTS_CSV, newline="", encoding="utf-8") as f:
        return {r["ID"]: r for r in csv.DictReader(f)}


def current_price(pid):
    """Price the cost model uses now, in EUR per piece at 100 / 500 / 1,000 heads: the price to beat."""
    r = parts_list()[pid]
    return tuple(float(r[f"Unit EUR @{v}"]) for v in VOLS)


def all_lines():
    return [(ln, f"{pid} {n}", q) for ln, pid, _, n, _, q in LINES] + [(i, f"{t}: {d}", None) for i, t, d in EXTRA]


def build_rfq_html():
    e = html.escape
    rows = ""
    for ln, pid, kind, n, spec, q in LINES:
        rows += (f"<tr><td><b>{ln}</b></td><td><b>{pid}</b> {e(n)}<br><span class=small>{e(spec)}</span></td><td>{q}</td>"
                 + "".join(f"<td>{q * v:,}</td>" for v in VOLS) + "</tr>")
    extra = "".join(f"<tr><td><b>{i}</b></td><td><b>{e(t)}</b><br><span class=small>{e(d)}</span></td></tr>" for i, t, d in EXTRA)
    vh = "".join(f"<th>at {v:,} heads</th>" for v in VOLS)
    return f"""<!doctype html>
<html lang="en" data-theme="day"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Canopus — Request for quotation {RFQ_NO}: motors, pulleys, belts and Arca clamp</title><style>{CSS}
@media print{{table{{break-inside:auto}}tr{{break-inside:avoid}}}}</style></head>
<body><div class="wrap">
{rfq_top("Request for quotation — stepper motors, GT2 pulleys, belts and Arca clamp",
         f"<b>Canopus</b> motorised astro head · RFQ <b>{RFQ_NO}</b> · issued <b>{DATE}</b> · please reply by <b>{REPLY_BY}</b> · Lisbon, Portugal",
         f"Request for quotation {RFQ_NO}")}

<div class="box"><b>In short.</b> Canopus is a 3-axis motorised camera head made in Portugal. Each axis has a NEMA 17 stepper, a GT2
20:60 belt stage and a strain-wave reducer; the camera sits in a 60 mm Arca-Swiss clamp. We build about <b>100 heads a year</b> now,
planning for <b>500 and 1,000</b>. This one request covers four kinds of part: <b>please quote only the lines you make or stock</b>
and leave the rest blank in the form (<i>canopus-drive-quote-form.xlsx</i>).</div>

<h2>1. What to quote</h2>
<table><tr><th>Line</th><th>Part and specification</th><th>Per head</th>{vh}</tr>{rows}</table>
<table><tr><th>Line</th><th>Also</th></tr>{extra}</table>
<p>Prices per piece excl. VAT, at each yearly quantity above, with your delivery terms (DAP Lisbon preferred; otherwise
EXW/FOB and the freight to Portugal). Call-offs of at least 100 heads' worth.</p>

<h2>2. What matters to us</h2>
<ul>
<li><b>Motors.</b> Same winding and lead colours lot to lot; holding torque at rated current and the phase resistance on each lot's
test sheet. The OEM lead option saves us a crimping step per motor: price it apart.</li>
<li><b>Pulleys.</b> Run-out: the 20T pulley drives a belt stage that tracks the stars, so 0.03 mm TIR of the teeth to the bore
matters more than the price. Tell us how you check it.</li>
<li><b>Belts.</b> Genuine Gates 2MGT (or a named equal with its datasheet). One production batch per delivery.</li>
<li><b>Clamp.</b> Height and mass are fixed by our head: at most 13 mm and 75 g. Show the drawing of what you offer.</li>
</ul>

<h2>3. Commercial</h2>
<ul><li>Price per piece at 100, 500 and 1,000 heads a year; samples (S); lead time and minimum order (L).</li>
<li>Payment terms, quote validity.</li>
<li>We buy as a business with an EU VAT number.</li></ul>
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
    ws["A1"] = f"Canopus — quote form, RFQ {RFQ_NO} (motors, pulleys, belts, Arca clamp)"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = (f"Issued {DATE}; please reply by {REPLY_BY}. Fill in the yellow cells of the lines you quote; leave the others "
                "blank. Currency of your choice, excl. VAT.")
    ws["A3"] = "Supplier:"
    ws["B3"].fill = y
    ws["D3"] = "Currency / Incoterm:"
    ws["E3"].fill = y
    ws.append([])
    ws.append(["Line", "Part", "Per head", "Per piece at 100 heads / year", "at 500", "at 1,000", "OEM option, extra per piece",
               "Lead time (weeks)", "Minimum order", "Remarks"])
    for c in ws[5]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="E8DCC2")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    r = 6
    for i, t, q in all_lines():
        ws.append([i, t, q])
        ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        for col in "DEFGHIJ":
            ws[f"{col}{r}"].fill = y
            if col in "DEFG":
                ws[f"{col}{r}"].number_format = "#,##0.00"
        r += 1
    for col, w in zip("ABCDEFGHIJ", (6, 60, 8, 14, 12, 12, 14, 10, 12, 30)):
        ws.column_dimensions[col].width = w
    wb.save(path)


def message(kind):
    lines = ", ".join(f"{ln} ({pid})" for ln, pid, k, *_ in LINES if k == kind)
    what = {"motor": "the NEMA 17 stepper motors (38 mm and 48 mm), with an OEM lead option",
            "pulley": "the GT2 20-tooth pulley now, and the 60-tooth pulley when its drawing follows",
            "belt": "the Gates 2MGT 9 mm timing belt, 200 or 202 mm",
            "clamp": "a 60 mm Arca-Swiss screw clamp, as OEM or volume supply"}[kind]
    return f"""Subject: RFQ {RFQ_NO} - {what.split(',')[0]}, 100-1,000 heads a year (Canopus)

Hello,

We make Canopus, a 3-axis motorised camera head, in Portugal: about 100 heads a year now, planning for 500 and 1,000.
Could you quote {what}? These are lines {lines} of the attached request.

The PDF gives the specification and quantities, and the Excel form is for your prices (please fill in only your lines).
We buy as a business with an EU VAT number.

Reply by {REPLY_BY} if possible. Thank you.

Canopus
"""


def selftest():
    pl = parts_list()
    from stcad import params as P
    for ln, pid, kind, n, spec, q in LINES:
        assert kind in KINDS, ln
        for p in pid.split("/"):
            p = p if p.startswith("ST-") else "ST-" + p
            assert p in pl, p
            if ln in ("R1", "R2", "P1", "P2", "B1", "C1"):
                assert int(float(pl[p]["Qty per head"])) == q, (p, q, pl[p]["Qty per head"])
    assert P.Z_SMALL == 20 and P.Z_LARGE == 60 and P.BELT_L == 200.0 and P.BELT_W == 9.0
    assert P.PULLEY20["flange_d"] == 18.0 and P.PULLEY60["flange_d"] == 42.0 and P.PULLEY60["bolt_n"] == 4
    # D23 / Q109: a 202 mm belt (European Gates list) moves the motor 1.0 mm; the ST-207 slots (9.4 long, M3 clear 3.4) give +-3.0
    assert P.belt_centre(202.0) - P.belt_centre(200.0) < (9.4 - 3.4) / 2 - 1.0
    assert P.CLAMP["L"] == 60.0 and P.CLAMP["H"] <= 13.0 and P.CLAMP["mass"] <= 0.075
    assert {x[2] for x in LINES} == set(KINDS)


def main():
    selftest()
    if "--check" in sys.argv:
        print("drive RFQ self-test passed")
        return
    os.makedirs(os.path.join(RFQ, "quotes"), exist_ok=True)
    hp = os.path.join(RFQ, "canopus-drive-rfq.html")
    open(hp, "w", encoding="utf-8").write(build_rfq_html())
    print_pdf(hp, os.path.join(RFQ, "canopus-drive-rfq.pdf"))
    build_rfq_xlsx(os.path.join(RFQ, "canopus-drive-quote-form.xlsx"))
    for k in KINDS:
        open(os.path.join(RFQ, f"message-{k}.txt"), "w", encoding="utf-8").write(message(k))
    out = dict(rfq=RFQ_NO, date=DATE, reply_by=REPLY_BY, volumes=VOLS,
               lines=[dict(line=ln, part=pid, kind=k, name=n, spec=s, per_head=q,
                           current_eur=current_price(pid.split("/")[0])) for ln, pid, k, n, s, q in LINES],
               extra=[dict(line=i, scope=f"{t}: {d}") for i, t, d in EXTRA])
    json.dump(out, open(os.path.join(RFQ, "rfq.json"), "w", encoding="utf-8"), indent=1)
    print("drive RFQ written:", RFQ)


if __name__ == "__main__":
    main()
