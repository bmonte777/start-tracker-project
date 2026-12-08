"""Canopus - Phase 8: RFQ CAN-RFQ-005 for the three die-cut silicone foam gaskets (deliverable 2: D126, D128, Q106).

The packaging converters of CAN-RFQ-004 cut PE foam; these seals are Rogers BISCO HT-800 class silicone foam, which a
gasket die-cutter converts. Reads the drawings made by dfm_parts.py (hardware/production/drawings/) and writes
  hardware/production/rfq/gaskets/canopus-gasket-rfq.html / .pdf   the request (Day/Night toggle on screen)
  hardware/production/rfq/gaskets/canopus-gasket-quote-form.xlsx    reply form, one yellow row per line
  hardware/production/rfq/gaskets/canopus-gasket-drawings.zip       DXF, STEP and A4 drawing of each gasket
  hardware/production/rfq/gaskets/message.txt, message-pt.txt       text to paste (English; Portuguese for Stokvis Celix)
  hardware/production/rfq/gaskets/rfq.json                          what the RFQ asks, for the cost model and the self-test
The README in that folder (who, why, how to send) is written by hand.

Run:  python3 tools/production/gasket_rfq.py            (needs openpyxl; Chromium for the PDF)
      python3 tools/production/gasket_rfq.py --check    self-test only
"""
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
RFQ = os.path.join(ROOT, "hardware", "production", "rfq", "gaskets")
RFQ_NO = "CAN-RFQ-005"
DATE = "8 December 2026"
REPLY_BY = "15 January 2027"
VOLS = (100, 500, 1000)
P2_SETS = 10         # six P2 heads (D115) + a spare pack + rework: 10 sets of the three gaskets

GASKETS = [  # line, part, name, outline, where it goes, per head
    ("G1", "ST-327", "Bezel seal", "116 x 70 R5, opening 102 x 65 R1, six holes 3.4", "front bezel, inside a 1.0 x 1.0 hard-stop rim", 1),
    ("G2", "ST-325", "Battery door seal", "64 x 64 R3, opening 57 x 57 R2", "battery door, inside a 1.0 x 1.0 hard-stop rim", 1),
    ("G3", "ST-610", "Battery pack seal", "48.4 x 101.4, band 1.6 wide, four pads 7 with holes 3.6, opening 45.2 x 98.2 R1",
     "battery pack shell joint, inside a 0.8 x 1.0 hard-stop rim", 1),
]
EXTRA_LINES = [
    ("S", f"Samples: {P2_SETS} sets (G1 + G2 + G3) for our pilot batch", "Cut without a die if you can (plotter, laser or water-jet), "
     "from the same material as the series parts, in Q1 2027"),
    ("D", "Dies or tooling for G1-G3", "One-off price per die, life in cuts, ownership; or say if you cut without dies at these volumes"),
    ("O", "Option: your equivalent material", "If you would rather offer another closed-cell silicone foam 1.6 mm (e.g. BISCO HT-870 soft, "
     "or your own grade), quote it as an option with its datasheet"),
]


def rev(pid):
    return "D"


def build_rfq_html():
    e = html.escape
    rows = "".join(f"<tr><td><b>{ln}</b></td><td><b>{pid} rev {rev(pid)}</b> {e(n)}</td><td>{e(o)}</td><td>{e(w)}</td><td>{q}</td></tr>"
                   for ln, pid, n, o, w, q in GASKETS)
    lines = "".join(f"<tr><td><b>{ln}</b></td><td><b>{pid} {e(n)}</b>, 1 per head</td></tr>" for ln, pid, n, *_ in GASKETS)
    lines += "".join(f"<tr><td><b>{i}</b></td><td><b>{e(t)}</b><br><span class=small>{e(d)}</span></td></tr>" for i, t, d in EXTRA_LINES)
    return f"""<!doctype html>
<html lang="en" data-theme="day"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Canopus — Request for quotation {RFQ_NO}: die-cut silicone foam gaskets</title><style>{CSS}
@media print{{table{{break-inside:auto}}tr{{break-inside:avoid}}}}</style></head>
<body><div class="wrap">
{rfq_top("Request for quotation — die-cut silicone foam gaskets",
         f"<b>Canopus</b> motorised astro head · RFQ <b>{RFQ_NO}</b> · issued <b>{DATE}</b> · please reply by <b>{REPLY_BY}</b> · Lisbon, Portugal",
         f"Request for quotation {RFQ_NO}")}

<div class="box"><b>In short.</b> Canopus is a 6 kg outdoor camera head made in Portugal. Three of its joints are sealed by flat
gaskets die-cut from <b>1.6 mm closed-cell silicone foam (Rogers BISCO HT-800 or equal)</b>, squeezed to 1.0 mm by a hard-stop rim
on the moulded part. We need <b>{P2_SETS} sample sets in Q1 2027</b>, then about <b>100 sets a year</b>, rising to <b>500 and 1,000</b>.
The reply form is attached (<i>canopus-gasket-quote-form.xlsx</i>); a DXF, STEP and A4 drawing of each gasket are in
<i>canopus-gasket-drawings.zip</i>.</div>

<h2>1. The gaskets</h2>
<table><tr><th>Line</th><th>Part</th><th>Outline (mm)</th><th>Where it goes</th><th>Per head</th></tr>{rows}</table>
<table>
<tr><th>Material</th><td>Closed-cell silicone foam, <b>1.6 mm</b>, medium firmness: Rogers BISCO HT-800 or equal; black or grey; UL 94 V-0
welcome (the pack gasket sits on a Li-ion pack)</td></tr>
<tr><th>Thickness</th><td><b>1.6 ± 0.25 mm</b>. Rogers lists 1.6 mm HT-800 at ± 0.51 mm; the rim stops the squeeze at 1.0 mm, so please
tell us how you hold ± 0.25 (sheet selection, measurement or skiving) or what you can hold</td></tr>
<tr><th>Adhesive</th><td>Pressure-sensitive adhesive on <b>one</b> side, for silicone foam (e.g. a silicone PSA); the other face is the seal
face. Kiss-cut on the liner, supplied on sheets or a roll so an operator peels and places them</td></tr>
<tr><th>Tolerances</th><td>Outline and holes ± 0.3 mm; no splice or joint: each gasket one piece</td></tr>
<tr><th>Use</th><td>Outdoor, −20 to +60 °C, rain and dew (IPX4 tested on the pilot, IPX6 later); squeezed 37.5 % for years; opened now and
then by the owner (bezel) or every night (battery door: the gasket stays on the door)</td></tr>
</table>

<h2>2. What to quote</h2>
<table><tr><th>Line</th><th>Scope</th></tr>{lines}</table>
<p>Quantities per line: <b>100, 500 and 1,000 a year</b>, called off in lots of 100 or more. Prices per piece excl. VAT, DAP Lisbon,
Portugal.</p>

<h2>3. Questions</h2>
<ol>
<li>Which material and adhesive you would use, with datasheets: compression-force curve (kPa at 25 % and 40 %), compression set,
temperature range, flammability.</li>
<li>Thickness: what you can hold, and how (see section 1).</li>
<li>Cutting method at each volume (plotter / laser / water-jet without a die, or steel-rule / rotary die), and the die price and life.</li>
<li>Pieces per sheet or roll, minimum order per call-off, lead time for the samples and for a lot.</li>
<li>Can you also supply a small printed polyester overlay (about 38 × 16 mm, 0.15 mm hardcoated PET with 3M 467MP adhesive), or name a
partner who does?</li>
</ol>

<h2>4. Commercial</h2>
<ul><li>Price per piece at 100, 500 and 1,000 a year (lines G1-G3), samples (S), dies (D), option O.</li>
<li>Payment terms, quote validity, delivery cost to Lisbon if not included.</li>
<li>We buy as a business with an EU VAT number.</li></ul>

<h2>5. Attached</h2>
<p><i>canopus-gasket-drawings.zip</i>: for each gasket a DXF of the outline (millimetres, cut lines only), the STEP (1.6 mm thick) and
the A4 drawing (PDF).</p>
<p class="small">Canopus · {RFQ_NO} · {DATE}.</p>
</div><script>{JS}</script></body></html>
"""


def all_lines():
    return [(ln, f"{pid} {n} (1 per head): {o}") for ln, pid, n, o, *_ in GASKETS] + [(i, f"{t}: {d}") for i, t, d in EXTRA_LINES]


def build_rfq_xlsx(path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    y = PatternFill("solid", fgColor="FFF2CC")
    wb = Workbook()
    ws = wb.active
    ws.title = "Quote"
    ws["A1"] = f"Canopus — quote form, RFQ {RFQ_NO} (die-cut silicone foam gaskets 1.6 mm)"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f"Issued {DATE}; please reply by {REPLY_BY}. Fill in the yellow cells. EUR excl. VAT, DAP Lisbon, Portugal."
    ws["A3"] = "Supplier:"
    ws["B3"].fill = y
    ws["D3"] = "Quote date / validity:"
    ws["E3"].fill = y
    ws.append([])
    ws.append(["Line", "Scope", "Per piece at 100 / year", "Per piece at 500 / year", "Per piece at 1,000 / year",
               "One-off (dies, set-up)", "Lead time (weeks)", "Remarks"])
    for c in ws[5]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="E8DCC2")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    r = 6
    for i, t in all_lines():
        ws.append([i, t])
        ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        for col in "CDEFGH":
            ws[f"{col}{r}"].fill = y
            if col in "CDEF":
                ws[f"{col}{r}"].number_format = "#,##0.00"
        r += 1
    r += 1
    qs = ["Material and adhesive (attach datasheets):", "Thickness you hold, and how:", "Cutting method at 100 / 500 / 1,000:",
          "Die price and life:", "Pieces per sheet or roll:", "Minimum order per call-off:", "Overlay (38 x 16 PET) possible? Price:",
          "Payment terms:"]
    for k, q in enumerate(qs):
        ws.cell(row=r + k, column=1, value=q).font = Font(bold=True)
        ws.cell(row=r + k, column=4).fill = y
    for col, w in zip("ABCDEFGH", (6, 70, 14, 14, 14, 16, 12, 30)):
        ws.column_dimensions[col].width = w
    wb.save(path)


def message():
    return f"""Subject: RFQ {RFQ_NO} - three die-cut silicone foam gaskets (BISCO HT-800 1.6 mm), 100-1,000 sets a year (Canopus)

Hello,

We make Canopus, an outdoor motorised camera head, in Portugal. Three of its joints are sealed by flat gaskets die-cut
from 1.6 mm closed-cell silicone foam (Rogers BISCO HT-800 or equal), PSA on one side, kiss-cut on a liner.

Could you quote the three gaskets at 100, 500 and 1,000 sets a year, with {P2_SETS} sample sets for our pilot batch in
Q1 2027? We hold the thickness to 1.6 +-0.25 mm, so please tell us how you would meet that.

The attached PDF gives the details and questions, the Excel form is for your prices, and the zip holds a DXF, STEP and
drawing of each gasket. We buy as a business with an EU VAT number.

Reply by {REPLY_BY} if possible. Thank you.

Canopus
"""


def message_pt():
    return f"""Assunto: Pedido de cotação {RFQ_NO} - três juntas cortadas em espuma de silicone (BISCO HT-800 1,6 mm), 100-1.000 conjuntos por ano (Canopus)

Bom dia,

Fabricamos em Portugal a Canopus, uma cabeça motorizada para câmaras, de uso exterior. Três das suas juntas são vedadas
por juntas planas cortadas em espuma de silicone de célula fechada com 1,6 mm (Rogers BISCO HT-800 ou equivalente), com
adesivo numa face, em meio-corte sobre o liner.

Podem cotar as três juntas para 100, 500 e 1.000 conjuntos por ano, e {P2_SETS} conjuntos de amostra para o nosso lote
piloto no 1.º trimestre de 2027? A espessura tem de ficar em 1,6 +-0,25 mm; agradecemos que indiquem como o garantem.

O PDF em anexo (em inglês) tem os detalhes e as perguntas, o Excel é para os preços e o zip tem um DXF, um STEP e o
desenho de cada junta. Compramos como empresa, com número de contribuinte.

Resposta até 15 de janeiro de 2027 se possível. Obrigado.

Canopus
"""


def files():
    out = []
    for _, pid, *_ in GASKETS:
        for ext in (".dxf", ".step", ".pdf"):
            out.append((os.path.join(DRW, f"{pid}-rev-{rev(pid)}{ext}"), f"{pid}-rev-{rev(pid)}{ext}"))
    return out


def write_zip(path):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for src, name in files():
            z.write(src, name)
        return z.namelist()


def selftest():
    for src, _ in files():
        assert os.path.exists(src), src
    assert len(GASKETS) == 3 and {g[1] for g in GASKETS} == {"ST-325", "ST-327", "ST-610"}
    assert {i for i, _ in all_lines()} == {"G1", "G2", "G3", "S", "D", "O"}


def main():
    selftest()
    if "--check" in sys.argv:
        print("gasket RFQ self-test passed")
        return
    os.makedirs(os.path.join(RFQ, "quotes"), exist_ok=True)
    hp = os.path.join(RFQ, "canopus-gasket-rfq.html")
    open(hp, "w", encoding="utf-8").write(build_rfq_html())
    print_pdf(hp, os.path.join(RFQ, "canopus-gasket-rfq.pdf"))
    build_rfq_xlsx(os.path.join(RFQ, "canopus-gasket-quote-form.xlsx"))
    names = write_zip(os.path.join(RFQ, "canopus-gasket-drawings.zip"))
    open(os.path.join(RFQ, "message.txt"), "w", encoding="utf-8").write(message())
    open(os.path.join(RFQ, "message-pt.txt"), "w", encoding="utf-8").write(message_pt())
    out = dict(rfq=RFQ_NO, date=DATE, reply_by=REPLY_BY, volumes=VOLS, p2_sets=P2_SETS, zip=names,
               gaskets=[dict(line=ln, part=pid, name=n, outline=o, where=w, per_head=q) for ln, pid, n, o, w, q in GASKETS],
               lines=[dict(line=i, scope=t) for i, t in all_lines()])
    json.dump(out, open(os.path.join(RFQ, "rfq.json"), "w", encoding="utf-8"), indent=1)
    print("gasket RFQ written:", RFQ, "zip", len(names), "files")


if __name__ == "__main__":
    main()
