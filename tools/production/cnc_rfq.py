"""Canopus - Phase 8: RFQ CAN-RFQ-008 for the CNC metal parts (deliverable 2 drawings; D88, D133).

One line per part: the five drawn metal parts of the wedge and base (ST-331, ST-302, ST-305 x 2, ST-301, ST-304 rev D).
Material, process, finish, set-ups and the tolerance frames come from each drawing's record (tools/production/dfm_parts.py,
PARTS); masses and sizes from the STEP files (hardware/production/drawings/dfm-parts.json); the price to beat from the
production parts list. The cartridge housings ST-210/211 join it when the reducer drawings arrive (D85, D87). Writes
  hardware/production/rfq/cnc-parts/canopus-cnc-rfq.html / .pdf      the request (Day/Night toggle on screen)
  hardware/production/rfq/cnc-parts/canopus-cnc-quote-form.xlsx       reply form: one yellow row per part and volume
  hardware/production/rfq/cnc-parts/canopus-cnc-drawings.zip          A4 drawing (PDF, two sheets) and STEP of each part
  hardware/production/rfq/cnc-parts/message.txt, message-pt.txt       text to paste (English; Portuguese)
  hardware/production/rfq/cnc-parts/rfq.json                          what the RFQ asks, for the cost model and the self-test
The README in that folder (who, why, how to send) is written by hand.

Run:  python3 tools/production/cnc_rfq.py            (needs openpyxl and build123d; Chromium for the PDF)
      python3 tools/production/cnc_rfq.py --check    self-test only
"""
import csv
import html
import json
import os
import sys
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
from reducer_rfq import CSS, JS, rfq_top  # noqa: E402
from pack_plan import print_pdf  # noqa: E402

DRW = os.path.join(ROOT, "hardware", "production", "drawings")
RFQ = os.path.join(ROOT, "hardware", "production", "rfq", "cnc-parts")
PARTS_CSV = os.path.join(ROOT, "hardware", "bom", "production-parts-list.csv")
RFQ_NO = "CAN-RFQ-008"
DATE = "8 December 2026"
REPLY_BY = "22 January 2027"
VOLS = (100, 500, 1000)       # heads a year; metal parts stay CNC at every volume (D88)
FA_SETS = 5                   # first-article parts per line, with the report

MAT = {
    "6061": "Aluminium 6061-T6 (EN AW-6061 T6 / T651 plate), certificate EN 10204 3.1",
    "303": "Stainless steel 303 (1.4305) bar, certificate EN 10204 3.1",
}
# line, part, what the shop has to know beyond the drawing (marking, masking, pressing)
LINES = [
    ("C1", "ST-331", "Mask or ream the hinge bore 8 H7 and the two dowel holes 4 H7 after anodising."),
    ("C2", "ST-302", "Mask or ream the pivot bore 20 H7 and the hinge bore 8 H7 after anodising. Laser-mark the azimuth scale "
                     "after anodising (+-10 deg, every 1 deg, numbers every 5 deg; artwork on the drawing)."),
    ("C3", "ST-305", "Two per head, the same part. Several per plate (2D profile, both faces the plate's own). Laser-mark the "
                     "latitude scale after anodising (15-90 deg every 5 deg, numbers every 15 deg)."),
    ("C4", "ST-301", "Hard anodise type III, 25 um, natural colour; mask the 12 H7 bore. Spigot 20 h7 and bore 12 H7 in one set-up."),
    ("C5", "ST-304", "Turned from bar, centreless ground to 8 h6, Ra 0.4; tapped M3 both ends; passivated. A catalogue shaft "
                     "8 h6 x 80 with M3 tapped ends is welcome as an alternative: name it."),
]
LATER = [("C6", "ST-210", "Azimuth cartridge housing, CNC 6061 (D88)", "with the reducer drawings (D85, D87)"),
         ("C7", "ST-211", "Altitude / roll cartridge housing, CNC 6061, 2 per head (D88)", "with the reducer drawings (D85, D87)")]

EXTRA_LINES = [
    ("FA", f"First article: {FA_SETS} parts of each line, with a measured report",
     "Every tolerance frame on sheet 2 measured (CMM or gauges), anodise thickness, material certificate EN 10204 3.1; "
     "before the first series lot"),
    ("P", "Option: press the parts we supply into the plates after anodising",
     "Two dowels ST-333 (4 m6 x 10) into ST-331, 4.0 +-0.1 proud; the 3/8\"-16 bushing ST-307 into ST-301 from below, "
     "flush 0/-0.2; both with Loctite 641. Price per plate; we supply the dowels and bushings, or you buy them"),
    ("M", "Option: our logo laser-marked on ST-302 (one 20 x 8 mm mark)", "Price per piece; artwork with the order"),
]


def parts_list():
    with open(PARTS_CSV, newline="", encoding="utf-8") as f:
        return {r["ID"]: r for r in csv.DictReader(f)}


def current_price(pid):
    """Price the cost model uses now, EUR per piece at 100 / 500 / 1,000 heads: the price to beat."""
    r = parts_list()[pid]
    return tuple(float(r[f"Unit EUR @{v}"]) for v in VOLS)


def drawn():
    import dfm_parts as DP
    j = json.load(open(os.path.join(DRW, "dfm-parts.json")))
    by = {e["id"]: e for e in DP.PARTS}
    return by, j


def frames(e):
    sym = {"flatness": "flatness", "position": "position", "parallelism": "parallelism", "perpendicularity": "perpendicularity",
           "profile": "profile of a surface", "cylindricity": "cylindricity", "runout": "run-out"}
    out = []
    for g in e["gdt"]:
        d = "|".join(g["datums"])
        out.append(f"{sym.get(g['sym'], g['sym'])} {'dia ' if g.get('dia') else ''}{g['tol']}{(' | ' + d) if d else ''}: "
                   f"{g['feature']}")
    return out


def build_rfq_html():
    e = html.escape
    by, j = drawn()
    rows = ""
    for ln, pid, extra in LINES:
        d, r = by[pid], j[pid]
        q = d.get("qty", 1)
        rows += (f"<tr><td><b>{ln}</b></td><td><b>{pid} rev {r['rev']}</b> {e(d['name'].replace(', production', ''))}<br>"
                 f"<span class=small>{e(r['size_mm'])} mm, {r['mass_g']:.1f} g</span></td>"
                 f"<td>{q}<br><span class=small>" + " / ".join(f"{q * v:,}" for v in VOLS) + "</span></td>"
                 f"<td>{e(MAT[d['material']])}<br><span class=small>{e(d['process'])}</span></td>"
                 f"<td>{e(d['finish'])}<br><span class=small>{e(extra)}</span></td></tr>")
    detail = ""
    for ln, pid, _ in LINES:
        d = by[pid]
        mk = "".join(f"<li>{e(x)}</li>" for x in d.get("make", []))
        fr = "".join(f"<li>{e(x)}</li>" for x in frames(d))
        detail += (f"<h3>{ln} · {pid} rev {j[pid]['rev']} — {e(d['name'].replace(', production', ''))}</h3>"
                   f"<table><tr><th>Set-ups and work-holding (as drawn; yours may differ)</th><th>Tolerance frames (sheet 2, ISO 1101)</th></tr>"
                   f"<tr><td><ol>{mk}</ol></td><td><ul>{fr}</ul></td></tr></table>")
    later = "".join(f"<tr><td><b>{a}</b></td><td><b>{b}</b> {e(c)}</td><td>{e(w)}</td></tr>" for a, b, c, w in LATER)
    lines = "".join(f"<tr><td><b>{i}</b></td><td><b>{e(t)}</b><br><span class=small>{e(d)}</span></td></tr>" for i, t, d in EXTRA_LINES)
    vh = " / ".join(f"{v:,}" for v in VOLS) + " heads"
    return f"""<!doctype html>
<html lang="en" data-theme="day"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Canopus — Request for quotation {RFQ_NO}: CNC-machined metal parts</title><style>{CSS}
@media print{{table{{break-inside:auto}}tr{{break-inside:avoid}}h3{{break-after:avoid}}}}</style></head>
<body><div class="wrap">
{rfq_top("Request for quotation — CNC-machined aluminium and stainless parts",
         f"<b>Canopus</b> motorised astro head · RFQ <b>{RFQ_NO}</b> · issued <b>{DATE}</b> · please reply by <b>{REPLY_BY}</b> · Lisbon, Portugal",
         f"Request for quotation {RFQ_NO}")}

<div class="box"><b>In short.</b> Canopus is a 6 kg outdoor camera head made in Portugal. Its latitude wedge and base are
machined aluminium: <b>five parts, six pieces per head</b> (four milled 6061-T6 plates and profiles, anodised, two of them with a
laser-marked scale, and one turned and ground stainless pin). We build about <b>100 heads a year</b> now, planning for
<b>500 and 1,000</b>, called off in lots of 100. Each part has a two-sheet A4 drawing (sheet 2: tolerance frames to ISO 1101,
datums, set-ups) and a STEP file, all in <i>canopus-cnc-drawings.zip</i>; the reply form is <i>canopus-cnc-quote-form.xlsx</i>.</div>

<h2>1. The parts</h2>
<table><tr><th>Line</th><th style="width:20%">Part</th><th style="width:13%">Per head<br><span class=small>a year at {vh}</span></th><th style="width:27%">Material and process</th><th>Finish and notes</th></tr>{rows}</table>
<table>
<tr><th>Tolerances</th><td>ISO 2768-mK for everything not in a frame; every functional size is in a frame on sheet 2 (ISO 8015).
The tightest: flatness 0.03 on the seating faces, perpendicularity dia 0.02 of the 20 H7 pivot bore and the 20 h7 spigot,
8 h6 cylindricity 0.005 on the pin. Bores H7 and the pin h6 after the finish</td></tr>
<tr><th>Edges</th><td>Break all edges 0.3; no burr in bores, slots or threads. Bead-blast before anodising (fine glass bead, even matt)</td></tr>
<tr><th>Anodising</th><td>Clear (natural) sulphuric anodise, 10 µm, on C1–C3; hard anodise type III, 25 µm, natural, on C4. Masking as noted.
Colour and gloss even across a lot: we fit the parts side by side</td></tr>
<tr><th>Laser marking</th><td>After anodising, on C2 and C3 (scales). Artwork as drawn; we send vector files with the order</td></tr>
<tr><th>Use</th><td>Outdoor, −20 to +60 °C, rain and dew; the azimuth turns on the top face of C4, so that face matters most</td></tr>
<tr><th>Packing</th><td>Each piece protected (bag or foam), the anodised faces not touching; one label per lot with part, rev, quantity and date</td></tr>
</table>

<h2>2. What to quote</h2>
<ul>
<li><b>Per line (C1–C5):</b> piece price at <b>100</b>, <b>500</b> and <b>1,000 heads a year</b> (quantities in the table above), with the
lot size you assume and any set-up, programming or fixture cost charged apart (once, or per lot).</li>
<li>Prices excl. VAT, delivered to Lisbon (DAP), finish and marking included. If you send the anodising or marking out, say so and
include it.</li>
<li>Lead time for the first lot and for repeat lots.</li>
<li>If you make only some lines (for example the milled plates C1–C4 and not the ground pin C5), quote those and leave the rest blank.</li>
</ul>
<table><tr><th>Line</th><th>Also</th></tr>{lines}</table>
<p>Later, on the same terms, when the reducer drawings arrive (please say if you would take them):</p>
<table><tr><th>Line</th><th>Part</th><th>When</th></tr>{later}</table>

<h2>3. Questions</h2>
<ol>
<li>Your proposed set-ups and fixtures per part, if they differ from the drawing; any change to the drawing that would make a part
cheaper without touching a frame on sheet 2 (we change the drawing).</li>
<li>Anodising and hard anodising: in-house or by a partner; the thickness you hold and how you measure it.</li>
<li>How you measure the frames (CMM, gauges) and what goes in the first-article report.</li>
<li>Minimum lot, and whether you keep stock for call-offs (a blanket order for a year, delivered in lots).</li>
</ol>

<h2>4. Commercial</h2>
<ul><li>Payment terms; quote validity; delivery cost to Lisbon if not included.</li>
<li>We buy as a business with an EU VAT number. The first series lot is for 100 heads; the quote is wanted now to plan.</li></ul>

<h2>5. Details per part</h2>
{detail}

<h2>6. Attached</h2>
<p><i>canopus-cnc-drawings.zip</i>: for each of the five parts the A4 drawing (PDF, two sheets) and the STEP model in millimetres.</p>
<p class="small">Canopus · {RFQ_NO} · {DATE}.</p>
</div><script>{JS}</script></body></html>
"""


def build_rfq_xlsx(path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    y = PatternFill("solid", fgColor="FFF2CC")
    head = PatternFill("solid", fgColor="E8DCC2")
    by, j = drawn()
    wb = Workbook()
    ws = wb.active
    ws.title = "Parts"
    ws["A1"] = f"Canopus — quote form, RFQ {RFQ_NO} (CNC-machined metal parts)"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f"Issued {DATE}; please reply by {REPLY_BY}. Fill in the yellow cells. EUR excl. VAT, DAP Lisbon, Portugal."
    ws["A3"] = "Supplier:"
    ws["B3"].fill = y
    ws["D3"] = "Quote date / validity:"
    ws["E3"].fill = y
    ws.append([])
    ws.append(["Line", "Part", "Per head", "Per piece at 100 heads / year", "at 500", "at 1,000", "Lot size assumed",
               "Set-up / programming (once)", "Weeks, first lot", "Weeks, repeat lot", "Anodise / marking: in-house or partner",
               "Remarks"])
    for c in ws[5]:
        c.font, c.fill, c.alignment = Font(bold=True), head, Alignment(wrap_text=True, vertical="top")
    r = 6
    for ln, pid, _ in LINES:
        d = by[pid]
        ws.append([ln, f"{pid} rev {j[pid]['rev']} {d['name'].replace(', production', '')}, {d['finish']}", d.get("qty", 1)])
        ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        for col in "DEFGHIJKL":
            ws[f"{col}{r}"].fill = y
        for col in "DEFH":
            ws[f"{col}{r}"].number_format = "#,##0.00"
        r += 1
    for i, t, _ in EXTRA_LINES:
        ws.append([i, t])
        ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        for col in "DEFIL":
            ws[f"{col}{r}"].fill = y
        r += 1
    for a, b, c, _ in LATER:
        ws.append([a, f"{b} {c} (later: would you quote it? yes / no)"])
        ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        ws[f"L{r}"].fill = y
        r += 1
    r += 1
    for k, q in enumerate(["Payment terms:", "Minimum lot; stock for call-offs:", "How you measure the frames (CMM / gauges):"]):
        ws.cell(row=r + k, column=1, value=q).font = Font(bold=True)
        ws.cell(row=r + k, column=4).fill = y
    for col, w in zip("ABCDEFGHIJKL", (6, 60, 8, 14, 12, 12, 10, 14, 10, 10, 18, 30)):
        ws.column_dimensions[col].width = w
    wb.save(path)


def message():
    return f"""Subject: RFQ {RFQ_NO} - five CNC aluminium and stainless parts, anodised, 100-1,000 sets a year (Canopus)

Hello,

We make Canopus, an outdoor motorised camera head, in Portugal: about 100 heads a year now, planning for 500 and 1,000.
Its latitude wedge and base are machined: four 6061-T6 plates and profiles (clear or hard anodised, two with a
laser-marked scale) and one turned and ground 303 stainless pin, six pieces per head.

Could you quote them at 100, 500 and 1,000 heads a year, with a first-article report? Each part has a two-sheet drawing
with tolerance frames (ISO 1101) and set-ups, and a STEP file.

The attached PDF gives the details and questions, the Excel form is for your prices, and the zip holds the drawings and
STEP files. We buy as a business with an EU VAT number.

Reply by {REPLY_BY} if possible. Thank you.

Canopus
"""


def message_pt():
    return f"""Assunto: Pedido de cotação {RFQ_NO} - cinco peças maquinadas CNC em alumínio e inox, anodizadas, 100-1.000 conjuntos por ano (Canopus)

Bom dia,

Fabricamos em Portugal a Canopus, uma cabeça motorizada para câmaras, de uso exterior: cerca de 100 cabeças por ano
agora, a planear 500 e 1.000. A cunha de latitude e a base são maquinadas: quatro placas e perfis em alumínio 6061-T6
(anodizado natural ou anodizado duro, dois com uma escala marcada a laser) e um pino torneado e retificado em inox 303,
seis peças por cabeça.

Podem cotá-las para 100, 500 e 1.000 cabeças por ano, com relatório de primeira amostra? Cada peça tem um desenho de
duas folhas com as tolerâncias geométricas (ISO 1101) e as fixações, e um ficheiro STEP.

O PDF em anexo (em inglês) tem os detalhes e as perguntas, o Excel é para os preços e o zip tem os desenhos e os STEP.
Compramos como empresa, com número de contribuinte.

Resposta até 22 de janeiro de 2027 se possível. Obrigado.

Canopus
"""


def files():
    _, j = drawn()
    out = []
    for _, pid, _ in LINES:
        for ext in (".pdf", ".step"):
            n = f"{pid}-rev-{j[pid]['rev']}{ext}"
            out.append((os.path.join(DRW, n), n))
    return out


def write_zip(path):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for src, name in files():
            z.write(src, name)
        return z.namelist()


def selftest():
    by, j = drawn()
    for src, _ in files():
        assert os.path.exists(src), src
    metal = {e["id"] for e in by.values() if e["material"] in MAT}
    assert sorted(p for _, p, _ in LINES) == sorted(metal), (metal,)    # every drawn metal part is in the RFQ, once
    pl = parts_list()
    for ln, pid, _ in LINES:
        e = by[pid]
        assert e["gdt"] and e.get("make"), pid                            # frames and set-ups to quote from
        assert int(float(pl[pid]["Qty per head"])) == e.get("qty", 1), (pid, pl[pid]["Qty per head"])
        assert j[pid]["rev"] == e["rev"] and j[pid]["fit_ok"], pid
        assert all(x > 0 for x in current_price(pid)), pid
    assert "hard anodised" in by["ST-301"]["finish"] and "laser" in " ".join(by["ST-302"]["make"]).lower()
    assert {x[1] for x in LATER} == {"ST-210", "ST-211"}


def main():
    selftest()
    if "--check" in sys.argv:
        print("CNC RFQ self-test passed")
        return
    os.makedirs(os.path.join(RFQ, "quotes"), exist_ok=True)
    hp = os.path.join(RFQ, "canopus-cnc-rfq.html")
    open(hp, "w", encoding="utf-8").write(build_rfq_html())
    print_pdf(hp, os.path.join(RFQ, "canopus-cnc-rfq.pdf"))
    build_rfq_xlsx(os.path.join(RFQ, "canopus-cnc-quote-form.xlsx"))
    names = write_zip(os.path.join(RFQ, "canopus-cnc-drawings.zip"))
    open(os.path.join(RFQ, "message.txt"), "w", encoding="utf-8").write(message())
    open(os.path.join(RFQ, "message-pt.txt"), "w", encoding="utf-8").write(message_pt())
    by, j = drawn()
    out = dict(rfq=RFQ_NO, date=DATE, reply_by=REPLY_BY, volumes=VOLS, first_article=FA_SETS, zip=names,
               lines=[dict(line=ln, part=pid, rev=j[pid]["rev"], name=by[pid]["name"], per_head=by[pid].get("qty", 1),
                           material=MAT[by[pid]["material"]], process=by[pid]["process"], finish=by[pid]["finish"],
                           mass_g=j[pid]["mass_g"], size_mm=j[pid]["size_mm"], frames=len(by[pid]["gdt"]), note=x,
                           current_eur=current_price(pid))
                      for ln, pid, x in LINES],
               current_eur_per_head=[round(sum(by[p].get("qty", 1) * current_price(p)[k] for _, p, _ in LINES), 2)
                                     for k in range(len(VOLS))],
               later=[dict(line=a, part=b, name=c, when=w) for a, b, c, w in LATER],
               extra=[dict(line=i, scope=f"{t}: {d}") for i, t, d in EXTRA_LINES])
    json.dump(out, open(os.path.join(RFQ, "rfq.json"), "w", encoding="utf-8"), indent=1)
    print("CNC RFQ written:", RFQ, "zip", len(names), "files; per head now EUR", out["current_eur_per_head"])


if __name__ == "__main__":
    main()
