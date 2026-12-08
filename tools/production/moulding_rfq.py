"""Canopus - Phase 8: RFQ CAN-RFQ-006 for the injection-moulded parts (deliverable 2 drawings; D88, D107, D131).

One line per tool (a family tool is one line), the parts it makes, the material, the side actions and lifters from each
drawing's mould record (tools/production/dfm_parts.py, PartDef "mould"), and the masses from the STEP files
(hardware/production/drawings/dfm-parts.json). Writes
  hardware/production/rfq/moulded-parts/canopus-moulding-rfq.html / .pdf    the request (Day/Night toggle on screen)
  hardware/production/rfq/moulded-parts/canopus-moulding-quote-form.xlsx     reply form: one yellow row per tool, one per part
  hardware/production/rfq/moulded-parts/canopus-moulding-drawings.zip        A4 drawing (PDF) and STEP of each part
  hardware/production/rfq/moulded-parts/message.txt, message-pt.txt          text to paste (English; Portuguese)
  hardware/production/rfq/moulded-parts/rfq.json                             what the RFQ asks, for the cost model and the self-test
The README in that folder (who, why, how to send) is written by hand.

Run:  python3 tools/production/moulding_rfq.py            (needs openpyxl and build123d; Chromium for the PDF)
      python3 tools/production/moulding_rfq.py --check    self-test only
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
RFQ = os.path.join(ROOT, "hardware", "production", "rfq", "moulded-parts")
RFQ_NO = "CAN-RFQ-006"
DATE = "8 December 2026"
REPLY_BY = "22 January 2027"
VOLS = (500, 1000)            # heads a year; tools are paid from 500 heads (D107); MJF PA12 below that (D88)
LIFE_SHOTS = 10000            # asked guarantee per cavity: 5 years at 1,000 heads plus spare packs and rework, rounded up
T1_PER_CAVITY = 10

# Materials, as asked (no grade named: the moulder proposes; datasheet with the quote)
MAT = {
    "PC/ABS": "PC/ABS, black, UV-stabilised; or ASA (please quote both; we choose with your advice)",
    "PA66-GF30": "PA66-GF30, black, heat-stabilised; dried to < 0.2 % before moulding",
    "PC/ABS-FR": "PC/ABS flame-retardant, UL 94 V-0 at 2.4 mm or thinner, black (Li-ion pack)",
    "PA66-GF30-FR": "PA66-GF30 flame-retardant, UL 94 V-0, black (holds Li-ion cells)",
    "PC": "Clear polycarbonate, optical grade, dried to < 0.02 %",
}

# Tools: line, name, parts (id, per head), material key, cavities, side actions, lifters, finish, note.
# Side actions and lifters must match the PartDef mould records (checked in selftest()).
TOOLS = [
    ("M1", "Top cover", [("ST-319", 1)], "PC/ABS", "1", 0, 0,
     "top face and sides textured MT-11010 or similar; groove and rim face polished SPI B-2",
     "O-ring groove 4.2 x 2.27 +-0.08: steel-safe, cut 2.20 and raised after T1 (drawing sheet 2)"),
    ("M2", "Front bezel", [("ST-315", 1)], "PC/ABS", "1", 0, 0,
     "outer face and edge textured MT-11010 or similar; seal lands and rim face polished",
     "openings are shut-offs; USB seal lands steel-safe (0.10, raised to 0.10-0.30 after our pilot squeeze test)"),
    ("M3", "Battery tray + battery door (family)", [("ST-317", 1), ("ST-318", 1)], "PA66-GF30", "1 + 1", 0, 4,
     "door outer face and edges textured MT-11010 or similar; door rim face plain",
     "four lifters on the door (two top-hook lips, two tongue lips); the tray needs no side action"),
    ("M4", "Battery pack shells, lower + upper (family)", [("ST-605", 1), ("ST-612", 1)], "PC/ABS-FR", "1 + 1", 2, 0,
     "outside textured (0.5 deg draft: fine texture only, e.g. MT-11000 or VDI 3400 Ref 21); foam land SPI B-2",
     "one slide per shell: ST-605 connector window from -Y, ST-612 light window and overlay recess from +Y"),
    ("M5", "Cell holder", [("ST-606", 2)], "PA66-GF30-FR", "2", 0, 0, "plain",
     "two per pack. Cavities for the cartridge carriers ST-212/216 (drawings to follow) may be added later: price the frame for it"),
    ("M6", "Pack light pipe", [("ST-611", 1)], "PC", "1", 0, 0,
     "light faces (front, end, long faces) polished SPI A-2; flange plain",
     "gate and ejectors on the flange only: no mark on a light face. Separate tool: clear PC cannot share a family tool "
     "with the PA66 holders. A quick-change insert in your master frame is welcome"),
]
# What we ask the tool to be made of, per line. Glass-filled PA66 wears aluminium (Fictiv, steel vs aluminium, read 8 Dec 2026),
# so M3 and M5 ask for soft steel or steel inserts; the clear light pipe asks for polished steel inserts.
TOOL_ASK = {
    "M1": "aluminium (7075 / QC-10)",
    "M2": "aluminium (7075 / QC-10)",
    "M3": "pre-hardened steel (P20, NAK80) or steel cavity inserts: PA66-GF30 wears aluminium",
    "M4": "aluminium (7075 / QC-10); slides in steel if you advise it",
    "M5": "pre-hardened steel or steel inserts in a master frame: PA66-GF30 wears aluminium",
    "M6": "polished steel inserts (SPI A-2) in a master frame",
}
# Our estimate per tool (USD) until the quotes: aluminium mould EUR 500-5,000 (Imprimakers, vendor table), Protolabs from
# EUR 1,100; up to USD 10,000 for small-part tooling (Xometry cost guide). Read 8 Dec 2026. Family tools, lifters, slides and
# steel add to the base USD 4,000 of doc section 3.
TOOL_EST_USD = {"M1": 4000, "M2": 4000, "M3": 6000, "M4": 6000, "M5": 3000, "M6": 3000}
LATER = [("M7", "Roll cartridge enclosure ST-217", "with the cartridge parts (reducer drawings, D85, D87): a closed shell that needs "
          "a split", 4000)]
EST_SRC = ["https://imprimakers.com/en/3d-printing-molds-casting/",
           "https://www.protolabs.com/es-es/servicios/moldeo-por-inyeccion/",
           "https://www.xometry.com/resources/injection-molding/injection-molding-cost/",
           "https://www.fictiv.com/articles/steel-vs-aluminum-for-injection-molds"]

EXTRA_LINES = [
    ("T1", f"T1 samples: {T1_PER_CAVITY} parts per cavity of every tool, with a dimension report against the tolerance frames "
           "on sheet 2 of each drawing", "In the series material and colour; we test them on our pilot heads"),
    ("D", "DFM review of the eight parts", "Before cutting steel or aluminium: your comments on drafts, walls, gates and shrink; "
          "we change the drawings, not the tools"),
    ("I", "Option: press the four M3 inserts into ST-612 ultrasonically", "Price per shell; we supply or you buy the inserts "
          "(brass, for plastics, M3, 4.0 mm hole)"),
    ("A", "Option: ASA instead of PC/ABS for M1 and M2", "Piece price difference; your advice for outdoor use (UV, -20 to +60 C)"),
]


def masses():
    j = json.load(open(os.path.join(DRW, "dfm-parts.json")))
    return {k: v["mass_g"] for k, v in j.items() if isinstance(v, dict) and "mass_g" in v}, j


def part_rev(pid):
    j = masses()[1]
    return j[pid]["rev"]


def part_name(pid):
    return masses()[1][pid]["name"].replace(", production", "")


def size(pid):
    return masses()[1][pid]["size_mm"]


def build_rfq_html():
    e = html.escape
    m, _ = masses()
    trows = ""
    for ln, name, parts, mat, cav, sl, li, fin, note in TOOLS:
        pl = "<br>".join(f"<b>{p} rev {part_rev(p)}</b> {e(part_name(p))} ({m[p]:.1f} g, {e(size(p))} mm), {q} per head"
                         for p, q in parts)
        sa = "none" if sl == 0 and li == 0 else ", ".join(x for x in (f"{sl} slide{'s' if sl > 1 else ''}" if sl else "",
                                                                     f"{li} lifters" if li else "") if x)
        trows += (f"<tr><td><b>{ln}</b></td><td><b>{e(name)}</b><br>{pl}</td><td>{e(MAT[mat])}</td><td>{cav}</td>"
                  f"<td>{e(TOOL_ASK[ln])}</td><td>{e(sa)}</td><td>{e(fin)}<br><span class=small>{e(note)}</span></td></tr>")
    lines = "".join(f"<tr><td><b>{i}</b></td><td><b>{e(t)}</b><br><span class=small>{e(d)}</span></td></tr>" for i, t, d in EXTRA_LINES)
    return f"""<!doctype html>
<html lang="en" data-theme="day"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Canopus — Request for quotation {RFQ_NO}: injection-moulded parts and aluminium tools</title><style>{CSS}
@media print{{table{{break-inside:auto}}tr{{break-inside:avoid}}}}</style></head>
<body><div class="wrap">
{rfq_top("Request for quotation — injection-moulded parts and aluminium tools",
         f"<b>Canopus</b> motorised astro head · RFQ <b>{RFQ_NO}</b> · issued <b>{DATE}</b> · please reply by <b>{REPLY_BY}</b> · Lisbon, Portugal",
         f"Request for quotation {RFQ_NO}")}

<div class="box"><b>In short.</b> Canopus is a 6 kg outdoor camera head made in Portugal. Its covers, battery door and tray and the
battery-pack plastics are 3D-printed today. From <b>500 heads a year</b> we want them injection-moulded in <b>aluminium tools</b>
(or soft steel, if you advise it): <b>six tools, eight parts</b>, at <b>500 and 1,000 sets a year</b>, called off in lots.
Each part has a two-sheet A4 drawing with the tolerance frames (ISO 1101) and the tool we expect: parting line, gates, ejectors and
side actions (sheet 2), and a STEP file. All in <i>canopus-moulding-drawings.zip</i>; the reply form is
<i>canopus-moulding-quote-form.xlsx</i>.</div>

<h2>1. The tools</h2>
<table><tr><th>Line</th><th>Tool and parts</th><th>Material</th><th>Cavities</th><th>Tool</th><th>Side actions</th><th>Finish and notes</th></tr>{trows}</table>
<table>
<tr><th>Tool</th><td>Aluminium (7075-T6, QC-10 or similar) where the table says so; pre-hardened steel or steel inserts for the
glass-filled PA66 tools (M3, M5) and the clear light pipe (M6). Your better choice is welcome, with the reason. Cold runner. We own
the tools; you store and maintain them</td></tr>
<tr><th>Tool life</th><td>At least <b>{LIFE_SHOTS:,} shots per cavity</b> without a rework (five years at 1,000 heads, with spares). Tell us what you
guarantee and what a refurbishment costs</td></tr>
<tr><th>Tolerances</th><td>ISO 20457 general tolerances, the tolerance group to be agreed with you; every functional size is in a frame on
sheet 2 (ISO 8015). Steel-safe sizes are marked on the drawings</td></tr>
<tr><th>Gates, ejectors</th><td>As drawn on sheet 2, or your better proposal; never on a seal face, a light face or the outer textured face</td></tr>
<tr><th>Colour</th><td>Black for all but M6 (clear). Masterbatch or pre-coloured compound, your choice</td></tr>
<tr><th>Use</th><td>Outdoor, −20 to +60 °C, rain and dew; IPX4 tested on our pilot heads. The seals are flat foam gaskets on hard-stop rims
and one O-ring groove, so flatness of the rim faces matters (frames on sheet 2)</td></tr>
</table>

<h2>2. What to quote</h2>
<ul>
<li><b>Per tool (M1–M6):</b> tool price, lead time to T1 samples, guaranteed life, cost of one modification round after T1.</li>
<li><b>Per part:</b> piece price at <b>500</b> and <b>1,000</b> a year, with the lot size you assume and the set-up cost per lot if it is charged apart.
Prices excl. VAT, delivered to Lisbon (DAP), degated, packed flat in bags of 50.</li>
</ul>
<table><tr><th>Line</th><th>Also</th></tr>{lines}</table>

<h2>3. Questions</h2>
<ol>
<li>Material grades you propose, with datasheets (UL yellow card for the V-0 grades).</li>
<li>Aluminium or steel for each tool, and why; a quick-change insert in your master frame where it saves money (M5, M6).</li>
<li>Cycle time per tool and the press size.</li>
<li>Texture: which standard you use (Mold-Tech, VDI 3400) and the minimum draft for it at our 0.5–2° drafts.</li>
<li>Can the family tools M3 and M4 run both cavities balanced, or would you rather cut two single tools?</li>
<li>Minimum lot size and how long you keep a tool ready between lots.</li>
</ol>

<h2>4. Commercial</h2>
<ul><li>Payment terms for tools (we expect a split: order / T1 approval) and for parts.</li>
<li>Quote validity; delivery cost to Lisbon if not included.</li>
<li>We buy as a business with an EU VAT number. The first tools are ordered when sales pass 500 heads a year; we want the quote now
to plan.</li></ul>

<h2>5. Attached</h2>
<p><i>canopus-moulding-drawings.zip</i>: for each of the eight parts the A4 drawing (PDF, two sheets) and the STEP model in millimetres.</p>
<p class="small">Canopus · {RFQ_NO} · {DATE}.</p>
</div><script>{JS}</script></body></html>
"""


def part_lines():
    m, _ = masses()
    out = []
    for ln, name, parts, mat, *_ in TOOLS:
        for p, q in parts:
            out.append((f"{ln}-{p}", f"{p} rev {part_rev(p)} {part_name(p)}, {q} per head, {m[p]:.1f} g, {mat}"))
    return out


def build_rfq_xlsx(path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    y = PatternFill("solid", fgColor="FFF2CC")
    head = PatternFill("solid", fgColor="E8DCC2")
    wb = Workbook()
    ws = wb.active
    ws.title = "Tools"
    ws["A1"] = f"Canopus — quote form, RFQ {RFQ_NO} (injection-moulded parts): tools"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f"Issued {DATE}; please reply by {REPLY_BY}. Fill in the yellow cells. EUR excl. VAT, DAP Lisbon, Portugal."
    ws["A3"] = "Supplier:"
    ws["B3"].fill = y
    ws["D3"] = "Quote date / validity:"
    ws["E3"].fill = y
    ws.append([])
    ws.append(["Line", "Tool (parts)", "Cavities", "Aluminium or steel", "Tool price", "Weeks to T1", "Guaranteed shots",
               "Modification round", "Cycle time (s)", "Remarks"])
    for c in ws[5]:
        c.font, c.fill, c.alignment = Font(bold=True), head, Alignment(wrap_text=True, vertical="top")
    r = 6
    for ln, name, parts, mat, cav, *_ in TOOLS:
        ws.append([ln, f"{name}: " + ", ".join(p for p, _ in parts), cav])
        ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        for col in "DEFGHIJ":
            ws[f"{col}{r}"].fill = y
        for col in "EH":
            ws[f"{col}{r}"].number_format = "#,##0"
        r += 1
    for i, t, _ in EXTRA_LINES:
        ws.append([i, t])
        ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        for col in "EFJ":
            ws[f"{col}{r}"].fill = y
        r += 1
    for col, w in zip("ABCDEFGHIJ", (6, 60, 9, 14, 12, 10, 12, 14, 10, 30)):
        ws.column_dimensions[col].width = w

    wp = wb.create_sheet("Parts")
    wp["A1"] = f"Canopus — quote form, RFQ {RFQ_NO}: piece prices"
    wp["A1"].font = Font(bold=True, size=14)
    wp.append(["Line", "Part", "Material grade you propose", "Per piece at 500 / year", "Per piece at 1,000 / year",
               "Lot size assumed", "Set-up per lot (if apart)", "Remarks"])
    for c in wp[2]:
        c.font, c.fill, c.alignment = Font(bold=True), head, Alignment(wrap_text=True, vertical="top")
    r = 3
    for i, t in part_lines():
        wp.append([i, t])
        wp[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        for col in "CDEFGH":
            wp[f"{col}{r}"].fill = y
        for col in "DEG":
            wp[f"{col}{r}"].number_format = "#,##0.00"
        r += 1
    r += 1
    qs = ["Texture standard and minimum draft:", "Family tools balanced, or two single tools?", "Minimum lot; tool kept ready for:",
          "Payment terms (tools / parts):"]
    for k, q in enumerate(qs):
        wp.cell(row=r + k, column=1, value=q).font = Font(bold=True)
        wp.cell(row=r + k, column=4).fill = y
    for col, w in zip("ABCDEFGH", (12, 60, 24, 14, 14, 12, 14, 30)):
        wp.column_dimensions[col].width = w
    wb.save(path)


def message():
    return f"""Subject: RFQ {RFQ_NO} - six aluminium injection moulds and eight parts, 500-1,000 sets a year (Canopus)

Hello,

We make Canopus, an outdoor motorised camera head, in Portugal. Its covers, battery door and tray and the battery-pack
plastics are 3D-printed today; from 500 heads a year we want them injection-moulded in aluminium tools.

Could you quote six tools (two of them family tools) and the eight parts at 500 and 1,000 sets a year, with T1 samples
and a DFM review? Materials are PC/ABS (or ASA), PA66-GF30, PC/ABS V-0 and clear PC. Each part has a two-sheet drawing
with tolerance frames and the tool we expect (parting line, gates, ejectors, side actions), and a STEP file.

The attached PDF gives the details and questions, the Excel form is for your prices, and the zip holds the drawings and
STEP files. We buy as a business with an EU VAT number; the first tools are ordered when sales pass 500 heads a year.

Reply by {REPLY_BY} if possible. Thank you.

Canopus
"""


def message_pt():
    return f"""Assunto: Pedido de cotação {RFQ_NO} - seis moldes de alumínio e oito peças injetadas, 500-1.000 conjuntos por ano (Canopus)

Bom dia,

Fabricamos em Portugal a Canopus, uma cabeça motorizada para câmaras, de uso exterior. As tampas, a porta e o tabuleiro
da bateria e os plásticos da bateria são hoje impressos em 3D; a partir de 500 cabeças por ano queremos injetá-los em
moldes de alumínio.

Podem cotar seis moldes (dois deles moldes de família) e as oito peças para 500 e 1.000 conjuntos por ano, com amostras
T1 e uma revisão DFM? Os materiais são PC/ABS (ou ASA), PA66-GF30, PC/ABS V-0 e PC transparente. Cada peça tem um
desenho de duas folhas com as tolerâncias geométricas e o molde que prevemos (linha de junta, ataques, extratores,
movimentos laterais), e um ficheiro STEP.

O PDF em anexo (em inglês) tem os detalhes e as perguntas, o Excel é para os preços e o zip tem os desenhos e os STEP.
Compramos como empresa, com número de contribuinte; os primeiros moldes são encomendados quando as vendas passarem as
500 cabeças por ano.

Resposta até 22 de janeiro de 2027 se possível. Obrigado.

Canopus
"""


def files():
    out = []
    for _, _, parts, *_ in TOOLS:
        for p, _ in parts:
            for ext in (".pdf", ".step"):
                n = f"{p}-rev-{part_rev(p)}{ext}"
                out.append((os.path.join(DRW, n), n))
    return out


def write_zip(path):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for src, name in files():
            z.write(src, name)
        return z.namelist()


def selftest():
    for src, _ in files():
        assert os.path.exists(src), src
    import dfm_parts as DP
    mould = {e["id"]: e.get("mould", {}) for e in DP.PARTS}
    moulded = {e["id"] for e in DP.PARTS if e.get("kind") == "moulded"}
    listed = [p for _, _, parts, *_ in TOOLS for p, _ in parts]
    assert sorted(listed) == sorted(moulded), (listed, moulded)       # every moulded drawing is in a tool, once
    for ln, _, parts, mat, _, sl, li, *_ in TOOLS:
        assert sl == sum(mould[p].get("slides", 0) for p, _ in parts), ln
        assert li == sum(mould[p].get("lifters", 0) for p, _ in parts), ln
        for p, q in parts:
            e = next(x for x in DP.PARTS if x["id"] == p)
            assert e["material"] == mat, (p, e["material"], mat)
            assert e.get("qty", 1) == q, (p, q)
    assert {i for i, _ in part_lines()} >= {"M1-ST-319", "M6-ST-611"}
    assert set(TOOL_ASK) == set(TOOL_EST_USD) == {t[0] for t in TOOLS}


def main():
    selftest()
    if "--check" in sys.argv:
        print("moulding RFQ self-test passed")
        return
    os.makedirs(os.path.join(RFQ, "quotes"), exist_ok=True)
    hp = os.path.join(RFQ, "canopus-moulding-rfq.html")
    open(hp, "w", encoding="utf-8").write(build_rfq_html())
    print_pdf(hp, os.path.join(RFQ, "canopus-moulding-rfq.pdf"))
    build_rfq_xlsx(os.path.join(RFQ, "canopus-moulding-quote-form.xlsx"))
    names = write_zip(os.path.join(RFQ, "canopus-moulding-drawings.zip"))
    open(os.path.join(RFQ, "message.txt"), "w", encoding="utf-8").write(message())
    open(os.path.join(RFQ, "message-pt.txt"), "w", encoding="utf-8").write(message_pt())
    m, _ = masses()
    out = dict(rfq=RFQ_NO, date=DATE, reply_by=REPLY_BY, volumes=VOLS, life_shots=LIFE_SHOTS, zip=names,
               tools=[dict(line=ln, name=n, parts=[dict(part=p, per_head=q, mass_g=m[p]) for p, q in parts], material=MAT[mat],
                           cavities=cav, slides=sl, lifters=li, finish=fin, note=note, tool=TOOL_ASK[ln], est_usd=TOOL_EST_USD[ln])
                      for ln, n, parts, mat, cav, sl, li, fin, note in TOOLS],
               later=[dict(line=a, name=b, when=c, est_usd=d) for a, b, c, d in LATER],
               est_total_usd=sum(TOOL_EST_USD.values()) + sum(x[3] for x in LATER), est_sources=EST_SRC,
               lines=[dict(line=i, scope=t) for i, t, _ in EXTRA_LINES])
    json.dump(out, open(os.path.join(RFQ, "rfq.json"), "w", encoding="utf-8"), indent=1)
    print("moulding RFQ written:", RFQ, "zip", len(names), "files")


if __name__ == "__main__":
    main()
