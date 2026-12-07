"""Canopus - Phase 8: RFQ CAN-RFQ-004 for the eight-layer PE foam insert of the shipping box (deliverable 10, D114).

Reads the insert from hardware/production/packaging/ (made by box_and_foam.py) and writes
  hardware/production/rfq/foam/canopus-foam-rfq.html / .pdf   the request (Day/Night toggle on screen)
  hardware/production/rfq/foam/canopus-foam-quote-form.xlsx    reply form, one yellow row per line
  hardware/production/rfq/foam/canopus-foam-drawings.zip       DXF per layer, STEP of the insert, layer sheets PDF, picture
  hardware/production/rfq/foam/message.txt, message-pt.txt     text to paste (English; Portuguese for Epoli)
  hardware/production/rfq/foam/rfq.json                        what the RFQ asks, for the cost model and the self-test
The README in that folder (who, why, how to send) is written by hand.

Run:  python3 tools/production/foam_rfq.py            (needs openpyxl; Chrome or /opt/pw-browsers/chromium for the PDF)
      python3 tools/production/foam_rfq.py --check    self-test only
"""
import html
import json
import os
import sys
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
from reducer_rfq import CSS, JS  # noqa: E402
from pack_plan import print_pdf  # noqa: E402

PK = os.path.join(ROOT, "hardware", "production", "packaging")
RFQ = os.path.join(ROOT, "hardware", "production", "rfq", "foam")
RFQ_NO = "CAN-RFQ-004"
DATE = "7 December 2026"
REPLY_BY = "15 January 2027"
VOLS = (100, 500, 1000)
P2_SETS = 8          # D115: six P2 heads, 8 boxes (two to re-pack head 0002 after the drop and transit tests)


def packaging():
    return json.load(open(os.path.join(PK, "packaging.json"), encoding="utf-8"))


def layer_rows(pk):
    cut = {"L0": "outline only", "L1": "base-plate pocket", "L2": "head, wedge and accessory pockets", "L3": "head, wedge and accessory pockets",
           "L4": "head and wedge pockets", "L5": "head (top half)", "L6": "head (top)", "L7": "outline only"}
    tray = {"solid": "", "bottom": "bottom tray", "lid": "lid tray"}
    rows = []
    for L in pk["layers"]:
        t = "bottom tray" if L["name"] == "L0" else "lid tray" if L["name"] == "L7" else tray[L["kind"]]
        rows.append(dict(name=L["name"], t=L["t"], tray=t, foam_cm2=L["foam_cm2"], cut=cut[L["name"]], die=L["name"] not in ("L0", "L7")))
    return rows


RFQ_LINES = [
    ("A", "Insert set, CNC-cut (or water-jet / knife), 100 sets a year",
     "Eight layers cut from our DXF files, laminated into two trays (bottom L0-L4, lid L5-L7), flat-packed in pairs; no tooling"),
    ("B", "Insert set, die-cut, 500 and 1,000 sets a year",
     "As A, layers L1-L6 die-cut (L0 and L7 are plain sheets cut to size); please also quote A at these volumes for comparison"),
    ("D", "Cutting dies for L1-L6", "Steel-rule dies (or your tooling) for line B, one-off price, life in cuts, who owns them"),
    ("S", f"Samples: {P2_SETS} sets for our pilot batch", f"{P2_SETS} complete sets to line A, for drop and transit tests in Q1-Q2 2027"),
    ("G", "Option: your equivalent foam grade", "If you would rather use your own PE grade (e.g. 33-37 kg/m³ non-crosslinked or crosslinked), "
     "quote it as an option with its datasheet"),
]


def build_rfq_html(pk, rows):
    e = html.escape
    inner = pk["box"]["inner"]
    lines = "".join(f"<tr><td><b>{i}</b></td><td><b>{e(t)}</b><br><span class=small>{e(d)}</span></td></tr>" for i, t, d in RFQ_LINES)
    lay = "".join(f"<tr><td><b>{r['name']}</b></td><td>{r['t']:.0f} mm</td><td>{e(r['tray'])}</td><td>{r['foam_cm2']:,.0f} cm²</td>"
                  f"<td>{e(r['cut'])}</td><td>{'yes' if r['die'] else 'no'}</td></tr>" for r in rows)
    vol, block = pk["foam"]["volume_m3"] * 1000, pk["foam"]["block_m3"] * 1000
    img = os.path.join(PK, "img", "packaging-open.png")
    return f"""<!doctype html>
<html lang="en" data-theme="day"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Canopus — Request for quotation {RFQ_NO}: PE foam packaging insert</title><style>{CSS}
@media print{{table{{break-inside:auto}}tr{{break-inside:avoid}}}} img.fig{{display:block;max-width:60%;max-height:85mm;margin:8px auto;border-radius:8px}}</style></head>
<body><div class="wrap">
<div class="top"><div>
<h1>Request for quotation — PE foam packaging insert</h1>
<p class="meta"><b>Canopus</b> motorised astro head · RFQ <b>{RFQ_NO}</b> · issued <b>{DATE}</b> · please reply by <b>{REPLY_BY}</b> · Lisbon, Portugal</p>
</div><button class="theme" id="theme" type="button" aria-label="Switch between day and night display">Night</button></div>

<div class="box"><b>In short.</b> Canopus is a 6 kg camera head made in Portugal. It ships in a double-wall carton
{inner[0]:.0f} × {inner[1]:.0f} × {inner[2]:.0f} mm (inside) with an insert of eight flat polyethylene foam layers, through-cuts
only, laminated into a bottom tray and a lid tray. We need <b>{P2_SETS} sets in Q1 2027</b>, then about <b>100 sets a year</b>, rising to
<b>500 and 1,000</b>. Please quote the lines below; the reply form is attached (<i>canopus-foam-quote-form.xlsx</i>), the DXF of every
layer and a STEP of the insert are in <i>canopus-foam-drawings.zip</i>.</div>

<img class="fig" src="file://{img}" alt="The box open: the head stands in the bottom tray; the lid tray lifts off">

<h2>1. The insert</h2>
<table>
<tr><th>Foam</th><td>Polyethylene, closed cell, <b>Ethafoam 220 class: about 37 kg/m³, about 65 kPa at 25 % compression</b>; black or
natural, any recycled content welcome if the compression strength holds</td></tr>
<tr><th>Layers</th><td>Eight sheets, each <b>449 × 349 mm</b> (1 mm under the carton's inside), thicknesses below; through-cuts only, no
routing to depth</td></tr>
<tr><th>Trays</th><td><b>Bottom tray</b> L0-L4 (205 mm) and <b>lid tray</b> L5-L7 (145 mm), each laminated (heat / flame bonded or hot-melt)
so the layers stay registered; the two trays are not joined</td></tr>
<tr><th>Foam volume</th><td>{vol:.1f} L of foam per set after the cuts ({block:.1f} L of sheet before cutting); about {pk['foam']['mass_kg']:.2f} kg</td></tr>
<tr><th>Tolerances</th><td>Outline 449 × 349 mm +0 / −2 mm; cavities ±1.5 mm (the cavities are 2 mm larger than the parts);
layer thickness as the plank's own tolerance</td></tr>
<tr><th>What it carries</th><td>A 5.9 kg head standing in its pockets, a 0.55 kg wedge and a small accessory bag; gross box about
{pk['gross_kg']:.1f} kg. The cushion was sized for a 1 m drop on every face at 50 g or less</td></tr>
</table>
<table><tr><th>Layer</th><th>Thickness</th><th>Tray</th><th>Foam left</th><th>Cut</th><th>Die from 500</th></tr>{lay}</table>

<h2>2. What to quote</h2>
<table><tr><th>Line</th><th>Scope</th></tr>{lines}</table>
<p>Quantities: <b>100, 500 and 1,000 sets a year</b>, called off in lots of 50 (100) or 100 (500 and 1,000). Prices per set
excl. VAT, delivered DAP Lisbon, Portugal, trays flat-packed in cartons of a stated count.</p>

<h2>3. Questions</h2>
<ol>
<li>Which PE grade would you use, with its datasheet: density, compression strength at 25 % and 50 %, compression set.</li>
<li><b>Its cushion curve</b> (peak deceleration against static load) for 50 mm at 1 m drop height, if you have it. We will
check our design with it.</li>
<li>Cutting method at each volume (CNC knife, water-jet, die) and the lamination method.</li>
<li>Die price, life and lead time (line D); do the dies stay ours?</li>
<li>Minimum order per call-off, lead time for the samples (line S) and for a lot, and whether you hold stock for us.</li>
<li>Can you also supply the carton (double-wall, 450 × 350 × 350 mm inside, one-colour print later), and at what price?</li>
</ol>

<h2>4. Commercial</h2>
<ul><li>Price per set at 100, 500 and 1,000 a year (lines A and B), dies (D), samples (S), option G.</li>
<li>Payment terms, quote validity, delivery cost to Lisbon if not included.</li>
<li>We buy as a business with an EU VAT number.</li></ul>

<h2>5. Attached</h2>
<p><i>canopus-foam-drawings.zip</i>: <i>L0.dxf</i> … <i>L7.dxf</i> (layer CUT = through-cut, layer OUTLINE = sheet edge, millimetres,
origin at the carton's inside front-left corner), <i>foam-insert.step</i> (all eight layers in place), <i>foam-layers.pdf</i> (one A4 sheet
per layer with its sizes) and <i>packaging-open.png</i>.</p>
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
    ws["A1"] = f"Canopus — quote form, RFQ {RFQ_NO} (PE foam packaging insert, 8 layers, 2 trays)"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f"Issued {DATE}; please reply by {REPLY_BY}. Fill in the yellow cells. EUR excl. VAT, DAP Lisbon, Portugal."
    ws["A3"] = "Supplier:"
    ws["B3"].fill = y
    ws["D3"] = "Quote date / validity:"
    ws["E3"].fill = y
    hdr = ["Line", "Scope", "Per set at 100 / year", "Per set at 500 / year", "Per set at 1,000 / year", "One-off (dies, set-up)",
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
        for col in "CDEFGH":
            ws[f"{col}{r}"].fill = y
            if col in "CDEF":
                ws[f"{col}{r}"].number_format = "#,##0.00"
        r += 1
    r += 1
    qs = ["Foam grade and datasheet (density, kPa at 25 % / 50 %):", "Cushion curve for 50 mm, 1 m drop (attach):",
          "Cutting method at 100 / 500 / 1,000:", "Lamination method:", "Die life (cuts) and ownership:", "Minimum order per call-off:",
          "Sets per carton when flat-packed:", "Carton supply possible? Price:", "Payment terms:"]
    for k, q in enumerate(qs):
        ws.cell(row=r + k, column=1, value=q).font = Font(bold=True)
        ws.cell(row=r + k, column=4).fill = y
    for col, w in zip("ABCDEFGH", (6, 70, 14, 14, 14, 16, 12, 30)):
        ws.column_dimensions[col].width = w
    wb.save(path)


def message(pk):
    inner = pk["box"]["inner"]
    return f"""Subject: RFQ {RFQ_NO} - PE foam packaging insert, 8 layers / 2 trays, 100-1,000 sets a year (Canopus)

Hello,

We make Canopus, a 6 kg motorised camera head, in Portugal. It ships in a double-wall carton {inner[0]:.0f} x {inner[1]:.0f} x {inner[2]:.0f} mm
(inside) with an insert of eight flat polyethylene foam layers (Ethafoam 220 class, about 37 kg/m3), through-cuts only,
laminated into a bottom tray and a lid tray.

Could you quote the insert at 100, 500 and 1,000 sets a year: CNC-cut at 100, die-cut from 500 with the dies as a
separate line, and {P2_SETS} sample sets for our pilot batch in Q1 2027? We would also like the cushion curve of the foam
you would use.

The attached PDF gives the details and questions, the Excel form is for your prices, and the zip holds a DXF of every
layer and a STEP of the insert. We buy as a business with an EU VAT number.

Reply by {REPLY_BY} if possible. Thank you.

Canopus
"""


def message_pt(pk):
    inner = pk["box"]["inner"]
    return f"""Assunto: Pedido de cotação {RFQ_NO} - interior de espuma de polietileno, 8 camadas / 2 tabuleiros, 100-1.000 conjuntos por ano (Canopus)

Bom dia,

Fabricamos em Portugal a Canopus, uma cabeça motorizada para câmaras com 6 kg. Segue numa caixa de cartão canelado
duplo com {inner[0]:.0f} x {inner[1]:.0f} x {inner[2]:.0f} mm (interior) e um interior de oito placas planas de espuma de polietileno
(classe Ethafoam 220, cerca de 37 kg/m3), só com cortes passantes, laminadas num tabuleiro de base e num tabuleiro de tampa.

Podem cotar o interior para 100, 500 e 1.000 conjuntos por ano: corte CNC a 100, cortante a partir de 500 com os
cortantes numa linha à parte, e {P2_SETS} conjuntos de amostra para o nosso lote piloto no 1.º trimestre de 2027? Gostaríamos
também da curva de amortecimento da espuma que propõem. Se a Epoli fornece a espuma mas não faz o corte, agradecemos a
indicação de um transformador que trabalhe a vossa espuma.

O PDF em anexo (em inglês) tem os detalhes e as perguntas, o Excel é para os preços e o zip tem um DXF de cada camada e
um STEP do interior. Compramos como empresa, com número de contribuinte.

Resposta até {REPLY_BY.replace('January', 'de janeiro de')} se possível. Obrigado.

Canopus
"""


def write_zip(path):
    files = [(os.path.join(PK, "foam", f"L{i}.dxf"), f"L{i}.dxf") for i in range(8)]
    files += [(os.path.join(PK, "foam-insert.step"), "foam-insert.step"), (os.path.join(PK, "foam-layers.pdf"), "foam-layers.pdf"),
              (os.path.join(PK, "img", "packaging-open.png"), "packaging-open.png")]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for src, name in files:
            if not os.path.exists(src):
                raise FileNotFoundError(src)
            z.write(src, name)
        return z.namelist()


def selftest(pk, rows):
    assert len(rows) == 8 and [r["name"] for r in rows] == [f"L{i}" for i in range(8)]
    assert abs(sum(r["t"] for r in rows) - pk["box"]["inner"][2]) < 0.01, "layers fill the box height"
    assert sum(r["die"] for r in rows) == 6, "six dies, L1-L6, as the cost model"
    assert abs(sum(r["t"] for r in rows[:5]) - 205) < 0.01 and abs(sum(r["t"] for r in rows[5:]) - 145) < 0.01
    for i in range(8):
        assert os.path.exists(os.path.join(PK, "foam", f"L{i}.dxf"))
    assert {i for i, *_ in RFQ_LINES} == {"A", "B", "D", "S", "G"}


def main():
    pk = packaging()
    rows = layer_rows(pk)
    selftest(pk, rows)
    if "--check" in sys.argv:
        print("foam RFQ self-test passed")
        return
    os.makedirs(os.path.join(RFQ, "quotes"), exist_ok=True)
    hp = os.path.join(RFQ, "canopus-foam-rfq.html")
    open(hp, "w", encoding="utf-8").write(build_rfq_html(pk, rows))
    print_pdf(hp, os.path.join(RFQ, "canopus-foam-rfq.pdf"))
    # the screen copy uses a relative picture path (the PDF needed the absolute one)
    s = open(hp, encoding="utf-8").read().replace("file://" + os.path.join(PK, "img", "packaging-open.png"), "../../packaging/img/packaging-open.png")
    open(hp, "w", encoding="utf-8").write(s)
    build_rfq_xlsx(os.path.join(RFQ, "canopus-foam-quote-form.xlsx"))
    names = write_zip(os.path.join(RFQ, "canopus-foam-drawings.zip"))
    open(os.path.join(RFQ, "message.txt"), "w", encoding="utf-8").write(message(pk))
    open(os.path.join(RFQ, "message-pt.txt"), "w", encoding="utf-8").write(message_pt(pk))
    out = dict(rfq=RFQ_NO, date=DATE, reply_by=REPLY_BY, volumes=VOLS, p2_sets=P2_SETS, layers=rows, zip=names,
               foam_l=round(pk["foam"]["volume_m3"] * 1000, 1), lines=[dict(line=i, title=t, scope=d) for i, t, d in RFQ_LINES])
    json.dump(out, open(os.path.join(RFQ, "rfq.json"), "w", encoding="utf-8"), indent=1)
    print("foam RFQ written:", RFQ, "zip", len(names), "files")


if __name__ == "__main__":
    main()
