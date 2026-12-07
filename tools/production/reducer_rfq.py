"""Canopus - Phase 8: reducer RFQ package (D87), supplier-facing.

Writes into hardware/production/rfq/reducers/:
  canopus-reducer-rfq.html        the RFQ (Day/Night toggle on screen; prints light)
  canopus-reducer-rfq.pdf         the same, printed by headless Chrome (attach this one)
  canopus-reducer-quote-form.xlsx reply form the supplier fills in (one row per line and quantity)
  message.txt                     short text to paste into Alibaba / DirectIndustry / e-mail

Numbers come from docs/02-engineering-spec.md rev C (sections 3.3-3.5, 4), the reducer envelope in
hardware/cad/stcad/params.py (Harmonic Drive SHF-2UH outline, which Laifual states LHT matches) and D87/D95.

Run:  python3 tools/production/reducer_rfq.py          (needs openpyxl; Chrome at /usr/bin/google-chrome for the PDF)
"""
import html
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))
from stcad import params as P  # noqa: E402

OUT = os.path.join(ROOT, "hardware", "production", "rfq", "reducers")
RFQ_NO = "CAN-RFQ-001"
DATE = "6 December 2026"
REPLY_BY = "8 January 2027"
QTY = (100, 500, 1000)

LINES = [  # id, description, units per head
    ("A1", "Size 17, ratio 100, hollow shaft, housed unit with crossed-roller output bearing", 2),
    ("A2", "Size 14, ratio 100, hollow shaft, housed unit with crossed-roller output bearing", 1),
    ("B1", "Size 17, ratio 100, hollow component set (circular spline, flexspline, wave generator)", 2),
    ("B2", "Size 14, ratio 100, hollow component set (circular spline, flexspline, wave generator)", 1),
    ("B3", "Crossed-roller output bearing for B1 (if you supply it, or name the bearing you recommend)", 2),
    ("B4", "Crossed-roller output bearing for B2 (if you supply it, or name the bearing you recommend)", 1),
]

REQ = [  # item, size 17, size 14, note
    ("Ratio", "100:1", "100:1", "Other ratios: please do not substitute"),
    ("Type", "Hollow shaft (cup or hat type)", "Hollow shaft", "A sensor tube and cables pass through the bore"),
    ("Hollow bore", "≥ 19 mm, as SHF-17-2UH", "≥ 14 mm, as SHF-14-2UH", "Tell us your bore if smaller"),
    ("Rated torque at 2,000 rpm input", "≥ 24 N·m", "≥ 7.8 N·m", ""),
    ("Limit for average torque", "≥ 39 N·m", "≥ 11 N·m", "Our worst case: 17.6 N·m (size 17), 9.7 N·m (size 14)"),
    ("Limit for repeated peak torque", "≥ 54 N·m", "≥ 28 N·m", ""),
    ("Limit for momentary peak torque", "≥ 108 N·m", "≥ 54 N·m", ""),
    ("Torsional stiffness K1", "≥ 1.0 × 10⁴ N·m/rad", "≥ 0.47 × 10⁴ N·m/rad", "Please give K1, K2, K3"),
    ("Backlash / lost motion at the output", "≤ 20″", "≤ 30″", "Measured value per unit wanted"),
    ("Transmission (periodic) error, raw", "≤ ±20″ over one output turn", "≤ ±20″", "Catalogue figure and your measured spread"),
    ("Repeatability, turn to turn", "≤ 3″", "≤ 3″", ""),
    ("Output bearing moment stiffness", "≥ 6.4 × 10⁴ N·m/rad", "≥ 3.6 × 10⁴ N·m/rad", "Housed units, or the bearing you recommend for the sets"),
    ("Output bearing allowable moment", "≥ 52.5 N·m", "≥ 33.6 N·m", "Our worst case: 22.3 N·m (size 17), 10.3 N·m (size 14)"),
    ("Input drive", "GT2 belt, 60T pulley on the wave-generator stub", "Same", "Radial load on the input up to 60 N, about 12 mm from the input face"),
    ("Input speed", "Tracking 0.07 rpm to slewing 135 rpm", "Same", "Very low duty: slow tracking, short slews"),
    ("Operating temperature", "−20 to +40 °C", "−20 to +40 °C", "Low-temperature grease wanted; please give no-load running torque at −20 °C and +20 °C"),
    ("Backdriving torque", "please state", "please state", "We hold the load unpowered on gear friction"),
    ("Output-side face (housed units)", "Flat, Ra ≤ 1.6 µm, Ø62–Ø84", "", "A V-ring seal (VA-65) runs on the fixed front face of the size-17 unit, from about Ø65 to Ø80: please state flatness, Ra and material of that face"),
    ("Mass", "≈ 1.0 kg or less", "≈ 0.71 kg or less", "Please state"),
]

DOCS = [
    "Datasheet with the figures in section 3 (torque, stiffness, backlash, transmission error, starting and running torque, bearing data, mass).",
    "2D drawing (PDF) and 3D model (STEP) of each item, with tolerances of the mounting diameters, bolt circles and faces.",
    "For the component sets: recommended housing and bearing fits, assembly instructions, lubricant name and quantity.",
    "A sample of the per-unit test report: transmission-error curve over one output turn and backlash, with the serial number.",
    "Lubricant name and its lowest working temperature.",
]

COMMERCIAL = [
    "Unit price per line at 100, 500 and 1,000 heads (units = heads × units per head), in USD or EUR.",
    "Sample price and lead time for one head's worth (2 × size 17 + 1 × size 14) of each variant.",
    "MOQ, tooling or set-up charges (if any), and production lead time.",
    "Shipping DAP Lisbon, Portugal (and EXW price), packaging, HS code, quote validity.",
    "Payment terms and warranty.",
    "Whether each unit can ship with its own measured transmission-error curve, and the extra cost if any.",
]


def env_rows():
    rows = []
    for s in (17, 14):
        r = P.RED[s]
        rows.append((f"Size {s}", f"Ø{r['D']:.0f}", f"Ø{r['D_out']:.0f}", f"Ø{r['D_pilot']:.0f} × {r['L_pilot']:.0f}",
                     f"{r['L_flange']:.1f}", f"{r['L_house']:.1f}", f"Ø{r['D_stub']:.0f} × {r['L_stub']:.1f}", f"Ø{r['bore']:.0f}",
                     f"{r['n_hole']} × Ø{r['d_hole']} on PCD {r['pcd_hole']:.0f}", f"{r['n_tap']} × M3 on PCD {r['pcd_tap']:.0f}",
                     f"{r['L_total']:.1f}"))
    return rows


def svg_section(size=17):
    """Full section of the housed-unit envelope we designed around (not the supplier's detail), with leader labels."""
    r = P.RED[size]
    k = 3.2                                     # px per mm
    ox = 250                                    # output face x (px); +mm toward the input side
    ay = 30 + (r["D"] / 2 + 6) * k             # axis y (px)
    X = lambda mm: ox + mm * k                 # noqa: E731
    parts = []

    def ring(x0, x1, r0, r1, cls):
        for sg in (1, -1):
            y0, y1 = ay - sg * r1 * k, ay - sg * r0 * k
            parts.append(f'<rect x="{X(x0):.1f}" y="{min(y0, y1):.1f}" width="{(x1 - x0) * k:.1f}" '
                         f'height="{abs(y1 - y0):.1f}" class="{cls}"/>')
    ring(-r["L_pilot"], 0, r["bore"] / 2, r["D_pilot"] / 2, "rot")
    ring(0, r["L_flange"], r["bore"] / 2, r["D_out"] / 2, "rot")
    ring(r["L_flange"], r["L_body"], r["D_out"] / 2 - 4, r["D"] / 2, "fix")
    ring(r["L_flange"], r["L_body"], r["bore"] / 2, r["D_out"] / 2 - 4, "rot")
    ring(r["L_body"], r["L_body"] + r["L_stub"], r["bore"] / 2, r["D_stub"] / 2, "rot")
    if size == 17:
        sr0, sr1 = P.ALT_SEAL["seat_d"] / 2, (P.ALT_SEAL["seat_d"] + P.ALT_SEAL["d3_add"]) / 2
        for yy in (ay - sr1 * k, ay + sr0 * k):
            parts.append(f'<rect x="{X(r["L_flange"]) - 3:.1f}" y="{yy:.1f}" width="5" height="{(sr1 - sr0) * k:.1f}" class="seal"/>')
    xe = r["L_total"] - r["L_pilot"]
    parts.append(f'<line x1="{X(-r["L_pilot"] - 8):.1f}" y1="{ay:.1f}" x2="{X(xe + 8):.1f}" y2="{ay:.1f}" class="axis"/>')

    def lead(xmm, rmm, text, side):
        px, py = X(xmm), ay - rmm * k
        tx = X(-r["L_pilot"] - 10) if side == "L" else X(xe + 10)
        parts.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{tx:.1f}" y2="{py:.1f}" class="lead"/>')
        anchor = "end" if side == "L" else "start"
        parts.append(f'<text x="{tx + (-4 if side == "L" else 4):.1f}" y="{py + 4:.1f}" text-anchor="{anchor}">{html.escape(text)}</text>')
    lead(r["L_flange"] + 10, r["D"] / 2 - 1, f"housing Ø{r['D']:.0f} (fixed)", "R")
    lead(r["L_body"] + r["L_stub"] / 2, r["D_stub"] / 2 - 1, f"input stub Ø{r['D_stub']:.0f} (60T pulley)", "R")
    lead(r["L_body"] - 3, -(r["bore"] / 2 + 1), f"hollow bore Ø{r['bore']:.0f}", "R")
    lead(r["L_flange"] / 2, r["D_out"] / 2 - 1, f"output flange Ø{r['D_out']:.0f} (turns)", "L")
    lead(-r["L_pilot"] / 2, -(r["D_pilot"] / 2 - 1), f"output pilot Ø{r['D_pilot']:.0f}", "L")
    if size == 17:
        lead(r["L_flange"] - 1, -(sr0 + sr1) / 2, "V-ring lip zone Ø65–Ø80", "L")
    parts.append(f'<text x="{X(r["L_flange"] / 2):.1f}" y="{ay + (r["D"] / 2 + 5) * k:.1f}" text-anchor="middle">output face →|</text>')
    w = X(xe + 10) + 170
    h = 2 * ay + 10
    return f'<svg viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="Size {size} envelope, section">' + "".join(parts) + "</svg>"


sys.path.insert(0, os.path.join(ROOT, "tools", "style"))
import turned_doc as TD  # noqa: E402  (Canopus "Turned" look, D118: fonts embedded, Day/Night, print light)

RFQ_CSS = """
.wrap{max-width:880px;margin:0 auto;padding:16px 28px 48px}
.tn-top{display:flex;justify-content:flex-end;margin:0 0 12px}
.plate{margin:0 0 22px}
h2{font-size:21px;margin:34px 0 12px;padding-bottom:8px;border-bottom:1px solid var(--line)}
h3{font-size:17px;margin:22px 0 8px}
p{margin:.5em 0 .8em}
.meta{font-size:13.5px;margin:12px 0 0}
table{width:100%;border-collapse:separate;border-spacing:0;margin:10px 0 8px;font-size:13px;background:var(--raised);
  border:1px solid var(--line);border-radius:8px}
th,td{border-bottom:1px solid var(--line);border-right:1px solid var(--line);padding:6px 9px;text-align:left;vertical-align:top}
th:last-child,td:last-child{border-right:0}
tr:last-child>td,tr:last-child>th{border-bottom:0}
th{background:var(--panel);color:var(--muted);font-weight:600;font-size:12.5px}
tr:first-child>th:first-child{border-top-left-radius:8px}
tr:first-child>th:last-child{border-top-right-radius:8px}
.small{font-size:12.5px;color:var(--muted)}
.box{border:1px solid var(--line);background:var(--raised);padding:14px 18px;border-radius:12px}
.box>b:first-child{color:var(--accent)}
code{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:0 4px}
svg{width:100%;max-width:640px;height:auto;display:block;margin:8px 0;background:var(--raised);border:1px solid var(--line);border-radius:8px}
svg.plate-rings{max-width:none;margin:0;background:none;border:0;border-radius:0}
svg text{font:500 11px var(--font);fill:var(--ink)}
svg .rot{fill:var(--accent-soft);stroke:var(--ink);stroke-width:1}
svg .fix{fill:var(--titanium);fill-opacity:.3;stroke:var(--ink);stroke-width:1}
svg .seal{fill:var(--accent)}
svg .axis{stroke:var(--ink);stroke-dasharray:6 3 1 3;stroke-width:.8}
svg .lead{stroke:var(--muted);stroke-width:.7}
ol,ul{padding-left:1.4em}
ol li,ul li{margin:4px 0}
ol li::marker{color:var(--muted)}
@media (max-width:640px){.wrap{padding:12px 14px 40px}table{display:block;overflow-x:auto;font-size:12.5px}th,td{min-width:88px}th:first-child,td:first-child{min-width:44px}h2{font-size:19px}}
@media print{.wrap{padding:0;max-width:none}.plate{margin-top:0}h2{break-after:avoid}table,svg,.box,.plate{break-inside:avoid}
  @page{size:A4;margin:16mm 15mm}}
"""
CSS = TD.font_faces(mono=True) + TD.VARS_CSS + TD.BASE_CSS + RFQ_CSS
JS = TD.theme_js("canopus-theme")


def rfq_top(title, meta_html, kicker):
    """Day/Night switch (top right, not printed) and the gunmetal title plate with the lathe rings (D118)."""
    return (f'<div class="tn-top">{TD.theme_button()}</div>' + TD.NIGHT_DEFS
            + TD.plate(html.escape(title), html.escape(kicker), meta_html))


def build_html():
    e = html.escape
    qhead = "".join(f"<th>{q:,} heads</th>" for q in QTY)
    lines = "".join(f"<tr><td><b>{i}</b></td><td>{e(d)}</td><td>{n}</td>" + "".join(f"<td>{n * q:,}</td>" for q in QTY) + "</tr>"
                    for i, d, n in LINES)
    req = "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td><td>{e(c)}</td><td>{e(d)}</td></tr>" for a, b, c, d in REQ)
    envh = ["", "Housing", "Output flange", "Output pilot", "Output flange length", "Housing length", "Input stub",
            "Bore", "Housing holes", "Output taps", "Total length"]
    env = "".join("<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in row) + "</tr>" for row in env_rows())
    li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)  # noqa: E731
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="day"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Canopus — Request for quotation {RFQ_NO}: hollow strain-wave reducers</title><style>{CSS}</style></head>
<body><div class="wrap">
{rfq_top("Request for quotation — hollow strain-wave reducers",
         f"<b>Canopus</b> motorised astro head · RFQ <b>{RFQ_NO}</b> · issued <b>{DATE}</b> · please reply by <b>{REPLY_BY}</b> · Lisbon, Portugal",
         f"Request for quotation {RFQ_NO}")}

<div class="box"><b>In short.</b> We need quotes for hollow-shaft strain-wave reducers, ratio 100, in sizes 17 and 14, for a 3-axis motorised
camera and telescope head (azimuth, altitude, roll; 7 kg payload). Each head uses <b>two size-17 units and one size-14 unit</b>. Please quote
<b>both</b> housed units with a crossed-roller output bearing (variant A) <b>and</b> hollow component sets for our own housing (variant B),
at <b>100, 500 and 1,000 heads</b>. The reply form is attached (<i>canopus-reducer-quote-form.xlsx</i>); a reply in your own format with
the same lines is also fine.</div>

<h2>1. The product</h2>
<p>Canopus is a battery-powered 3-axis head for astrophotography and long-lens photography: azimuth → altitude → roll, each axis driven
by a NEMA 17 stepper through a 3:1 GT2 belt into a ratio-100 strain-wave reducer (about 300:1 in total), with an absolute magnetic encoder
on each output read through the hollow bore. It tracks the sky at very low speed for hours and slews at up to 8°/s. Prototypes are being
built now with Laifual LHT-17-100-U-III and LHT-14-100-U-III units; production starts after a pilot batch.</p>

<h2>2. What to quote</h2>
<table><tr><th>Line</th><th>Item</th><th>Per head</th>{qhead}</tr>{lines}</table>
<p class="small">Quantities in the last three columns are units. Please also quote <b>samples</b>: one head's worth (2 × size 17 + 1 × size 14)
of variant A and of variant B. If you make only one variant, quote that one.</p>

<h2>3. Technical requirements</h2>
<table><tr><th>Item</th><th>Size 17</th><th>Size 14</th><th>Note</th></tr>{req}</table>
<p class="small">Where your standard figure misses a limit, please quote anyway and give your figure; we will compare.</p>

<h2>4. Mounting envelope we designed around</h2>
<p>Our housings are drawn around the Harmonic Drive SHF-2UH outline below, which we understand the Laifual LHT-III series matches.
Please send your own drawing and list any dimension that differs. For the component sets, our CNC housing will be drawn from your drawing.</p>
<table><tr>{''.join(f'<th>{e(h)}</th>' for h in envh)}</tr>{env}</table>
<p class="small">Dimensions in mm. Output flange and input stub turn; the housing is fixed. Housing holes clamp the unit into our cartridge;
output taps carry the arm or shelf.</p>
{svg_section(17)}
<p class="small">Size 17, half section, as modelled (not your detail). Violet: zone where our V-ring seal (VA-65, fitted width 7.0 mm) runs
on the fixed front face of the housing, about Ø65 to Ø80. Please confirm this face is flat and finished (Ra ≤ 1.6 µm, flatness ≤ 0.05 mm
wanted) or tell us what it is.</p>

<h2>5. Documents we would like with the quote</h2>
<ol>{li(DOCS)}</ol>

<h2>6. Commercial</h2>
<ul>{li(COMMERCIAL)}</ul>

<h2>7. Test and acceptance</h2>
<p>Every pilot unit is measured on our bench: transmission error over one output turn, backlash and lost motion, and running torque at
−20 °C. Units outside the limits in section 3 are returned. A measured curve per unit, marked with its serial number, lets us put the best unit
on the azimuth axis and is preferred.</p>

<h2>8. How to reply</h2>
<p>Fill in the attached form (one row per line and quantity; add rows for samples) or reply to the message this file came with, using the
line numbers above (A1–B4). Questions are welcome in the same thread. Thank you.</p>
<p class="small">Canopus · {RFQ_NO} · {DATE}. Figures from the Canopus engineering specification rev C, sections 3.3–3.5 and 4.</p>
</div><script>{JS}</script></body></html>
"""


def build_xlsx(path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook()
    ws = wb.active
    ws.title = "Quote"
    ws["A1"] = f"Canopus — quote form, RFQ {RFQ_NO} (hollow strain-wave reducers)"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f"Issued {DATE}; please reply by {REPLY_BY}. Fill in the yellow cells. Currency:"
    ws["F2"] = "USD"
    ws["F2"].fill = PatternFill("solid", fgColor="FFF2CC")
    ws["A3"] = "Supplier:"
    ws["B3"].fill = PatternFill("solid", fgColor="FFF2CC")
    ws["D3"] = "Quote date / validity:"
    ws["F3"].fill = PatternFill("solid", fgColor="FFF2CC")
    hdr = ["Line", "Item", "Heads", "Units", "Your model / part number", "Unit price", "Line total", "MOQ",
           "Lead time (weeks)", "Tooling / NRE", "Per-unit TE curve (yes/no, cost)", "Remarks"]
    ws.append([])
    ws.append(hdr)
    for c in ws[5]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="E8DCC2")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    row = 6
    for i, d, n in LINES:
        for q in QTY + ("sample",):
            units = n if q == "sample" else n * q
            ws.append([i, d, q if q != "sample" else "sample (1 head)", units, None, None, f"=D{row}*F{row}", None, None, None, None, None])
            for col in "EFHIJKL":
                ws[f"{col}{row}"].fill = PatternFill("solid", fgColor="FFF2CC")
            row += 1
    ws.append([])
    row += 1
    for k, text in enumerate(["Shipping DAP Lisbon, Portugal (per shipment at each quantity):", "EXW location:", "HS code:",
                              "Payment terms:", "Warranty:", "Lubricant and lowest working temperature:",
                              "No-load running torque at −20 °C / +20 °C (size 17 / size 14):", "Backdriving torque (size 17 / size 14):",
                              "Front face of the size-17 housing: flatness, Ra, material:"]):
        ws.cell(row=row + k, column=1, value=text).font = Font(bold=True)
        ws.cell(row=row + k, column=5).fill = PatternFill("solid", fgColor="FFF2CC")
    for col, w in zip("ABCDEFGHIJKL", (6, 62, 14, 8, 24, 11, 12, 8, 10, 12, 18, 30)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A6"
    req = wb.create_sheet("Requirements")
    req.append(["Item", "Size 17", "Size 14", "Note", "Your figure, size 17", "Your figure, size 14"])
    for c in req[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="E8DCC2")
    for r_ in REQ:
        req.append(list(r_) + [None, None])
        for col in "EF":
            req[f"{col}{req.max_row}"].fill = PatternFill("solid", fgColor="FFF2CC")
    for col, w in zip("ABCDEF", (34, 30, 24, 60, 20, 20)):
        req.column_dimensions[col].width = w
    wb.save(path)


MESSAGE = f"""Subject: RFQ {RFQ_NO} - hollow strain-wave reducers, size 17 and 14, ratio 100 (Canopus)

Hello,

Please quote hollow-shaft strain-wave reducers, ratio 100, for our 3-axis motorised camera head Canopus:
size 17 (2 per head) and size 14 (1 per head), both as housed units with crossed-roller output bearing and as
hollow component sets (circular spline, flexspline, wave generator) for our own housing.
Quantities: 100, 500 and 1,000 heads, plus samples for one head.

The attached PDF gives the requirements (torque, stiffness, backlash <= 20 arcsec, transmission error <= +/-20 arcsec,
-20 to +40 C), the mounting envelope and the documents we need; the attached Excel form is for your prices.
Please include drawings and STEP models, lead times, MOQ, shipping DAP Lisbon (Portugal), and whether each unit
can ship with its measured transmission-error curve.

Reply by {REPLY_BY} if possible. Thank you.

Canopus
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, "canopus-reducer-rfq.html")
    with open(hp, "w", encoding="utf-8") as f:
        f.write(build_html())
    build_xlsx(os.path.join(OUT, "canopus-reducer-quote-form.xlsx"))
    with open(os.path.join(OUT, "message.txt"), "w", encoding="utf-8") as f:
        f.write(MESSAGE)
    pdf = os.path.join(OUT, "canopus-reducer-rfq.pdf")
    TD.print_pdf(hp, pdf)
    print("wrote", hp, pdf)


if __name__ == "__main__":
    main()
