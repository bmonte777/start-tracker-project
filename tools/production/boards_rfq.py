"""Canopus - Phase 8: RFQ CAN-RFQ-009 for the assembled boards (D133; D90 scarce chips, D113 board tests, D119 serials).

Three boards, turnkey assembled: ST-501 rev B mainboard (production, sealed USB-C, D105), ST-520 rev A cartridge (encoder)
board, three per head, and ST-602 rev A battery board. Board size, layers and parts are read from the fab files in
hardware/electronics/fab/<board>/ (Gerber job file, BOM, placement file); the price to beat is the board line plus the
chips the production parts list prices apart (hardware/electronics/fab/costs.json "own_lines"). Writes
  hardware/production/rfq/boards/canopus-boards-rfq.html / .pdf     the request (Day/Night toggle on screen)
  hardware/production/rfq/boards/canopus-boards-quote-form.xlsx      reply form: one yellow row per board, options, buffer stock
  hardware/production/rfq/boards/canopus-boards-files.zip            Gerbers, BOM, placement, schematic PDF and STEP per board
  hardware/production/rfq/boards/message.txt, message-pt.txt          text to paste (English; Portuguese)
  hardware/production/rfq/boards/rfq.json                            what the RFQ asks, for the cost model and the self-test
The README in that folder (who, why, how to send) is written by hand.

Run:  python3 tools/production/boards_rfq.py            (needs openpyxl; Chromium for the PDF)
      python3 tools/production/boards_rfq.py --check    self-test only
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

FAB = os.path.join(ROOT, "hardware", "electronics", "fab")
RFQ = os.path.join(ROOT, "hardware", "production", "rfq", "boards")
PARTS_CSV = os.path.join(ROOT, "hardware", "bom", "production-parts-list.csv")
RFQ_NO = "CAN-RFQ-009"
DATE = "8 December 2026"
REPLY_BY = "15 January 2027"
VOLS = (100, 500, 1000)       # heads a year
FA_BOARDS = 5                 # first-article boards of each kind

# line, part, revision, fab folder, cost key, name, finish, sides, extra notes
BOARDS = [
    ("A1", "ST-501", "B", "st-501-prod", "st-501", "Mainboard (production)", "ENIG",
     "Six layers: front, power, two signal, ground, back. Via-in-pad: vias epoxy filled and capped (IPC-4761 type VII). "
     "Inner copper 1 oz. Parts on both faces. Full-speed USB only: no impedance control"),
    ("A2", "ST-520", "A", "st-520", "st-520", "Cartridge encoder board (round, 30 mm)", "ENIG or lead-free HASL",
     "Round 30 mm: panelised with tabs, broken out and the tab stubs sanded flush before delivery. Parts on both faces; the "
     "MT6835 encoder is on the underside"),
    ("A3", "ST-602", "A", "st-602", "st-602", "Battery board (inside the 2S2P Li-ion pack)", "ENIG or lead-free HASL",
     "Parts on the top face only. Carries the pack's fuel gauge and protection"),
]
# Scarce chips (D90): bought and held for us, franchised channels only; quantities for the first 100 heads + 10 %
BUFFER = [
    ("TPS25751DREFR", "Texas Instruments", "ST-501 U3", 110, "USB-C PD controller, LCSC C30169739. On 8 Dec 2026: 0 at LCSC, "
     "0 at DigiKey (next 3,000 expected 7 Oct 2027, 26 weeks), TI.com out of stock. Buffer of 110 as soon as a franchised source "
     "has stock (D90); for 1,000 heads a scheduled order at least 12 weeks ahead; no brokers"),
    ("TMC2209-LA-T", "Analog Devices (Trinamic)", "ST-501, 3 per board", 330, "stepper drivers; LCSC C2150710 (reel)"),
    ("MT6835GT-STD-R", "NOVOSENSE (formerly MagnTek)", "ST-520 U1", 330, "21-bit magnetic encoder, LCSC C2932578. On 8 Dec "
     "2026: 0 at LCSC, 0 at DigiKey (backorders refused)"),
    ("RV-3028-C7 32.768kHz 1ppm-TA-QC", "Micro Crystal", "ST-501 U23", 110, "real-time clock, LCSC C3019759 (D90). On 8 Dec "
     "2026: 0 at LCSC, 0 at DigiKey (1,000 expected 7 May 2027)"),
]
EXTRA_LINES = [
    ("S", f"First article: {FA_BOARDS} boards of each kind",
     "Assembled from the first lot's materials, with the AOI and X-ray records; we test them on our own jigs before the series"),
    ("X", "Buffer stock of the scarce chips (table 3)", "Bought by you from franchised channels, held for our orders and used "
          "first-in first-out; price and storage terms apart"),
    ("F", "Option, at 1,000 heads a year: functional test on our jigs", "We lend the test jigs (pogo-pin nests for each board, "
          "an interface board and a Windows station program; about 2 min per mainboard). Price per board, and what you need from us"),
    ("D", "Option: a serial 2D code (Data Matrix) on each board", "Printed or laser-marked in the free area marked on the silkscreen "
          "layer, readable by a phone; we key our test records to it"),
]


def parts_list():
    with open(PARTS_CSV, newline="", encoding="utf-8") as f:
        return {r["ID"]: r for r in csv.DictReader(f)}


def fab(folder):
    d = os.path.join(FAB, folder)
    job = json.load(open(os.path.join(d, "gerbers", f"{folder}-job.gbrjob")))["GeneralSpecs"]
    bom = list(csv.DictReader(open(os.path.join(d, f"{folder}-bom.csv"), newline="", encoding="utf-8")))
    cpl = list(csv.DictReader(open(os.path.join(d, f"{folder}-cpl.csv"), newline="", encoding="utf-8")))
    sides = sorted({r["Layer"] for r in cpl})
    no_lcsc = [(r["Comment"], r["MPN"] or r["Comment"], int(r["Qty"])) for r in bom if not r["LCSC Part #"].strip()]
    return dict(size=(round(job["Size"]["X"]), round(job["Size"]["Y"])), layers=job["LayerNumber"], thick=job["BoardThickness"],
                bom_lines=len(bom), placed=len(cpl), sides=sides, no_lcsc=no_lcsc)


def costs():
    return json.load(open(os.path.join(FAB, "costs.json")))


def current_price(pid, key):
    """EUR per board at 100 / 500 / 1,000 heads as the cost model has it now: the bare board and assembly line plus the
    chips priced on lines of their own, divided by the boards per head. The price to beat."""
    pl = parts_list()
    ids = [pid] + list(costs()[key]["own_lines"])
    per_head = [sum(float(pl[i][f"Line EUR @{v}"]) for i in ids) for v in VOLS]
    n = int(float(pl[pid]["Qty per head"]))
    return tuple(round(x / n, 2) for x in per_head), n


def build_rfq_html():
    e = html.escape
    rows = ""
    for ln, pid, rev, folder, key, name, fin, extra in BOARDS:
        f = fab(folder)
        _, n = current_price(pid, key)
        rows += (f"<tr><td><b>{ln}</b></td><td><b>{pid} rev {rev}</b> {e(name)}<br><span class=small>files: {folder}-*</span></td>"
                 f"<td>{n}<br><span class=small>" + " / ".join(f"{n * v:,}" for v in VOLS) + "</span></td>"
                 f"<td>{f['size'][0]} × {f['size'][1]} × {f['thick']} mm, {f['layers']} layers, FR-4 Tg 150 or better, {e(fin)}<br>"
                 f"<span class=small>{e(extra)}</span></td>"
                 f"<td>{f['bom_lines']} BOM lines, {f['placed']} parts placed, {' and '.join(f['sides']).lower()} side"
                 f"{'s' if len(f['sides']) > 1 else ''}, all SMT</td></tr>")
    nol = ""
    for ln, pid, rev, folder, *_ in BOARDS:
        for c, m, q in fab(folder)["no_lcsc"]:
            nol += f"<tr><td>{pid}</td><td>{e(c)}</td><td>{e(m)}</td><td>{q}</td></tr>"
    buf = "".join(f"<tr><td><b>{e(a)}</b></td><td>{e(b)}</td><td>{e(c)}</td><td>{q}</td><td>{e(d)}</td></tr>" for a, b, c, q, d in BUFFER)
    lines = "".join(f"<tr><td><b>{i}</b></td><td><b>{e(t)}</b><br><span class=small>{e(d)}</span></td></tr>" for i, t, d in EXTRA_LINES)
    vh = " / ".join(f"{v:,}" for v in VOLS) + " heads"
    return f"""<!doctype html>
<html lang="en" data-theme="day"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Canopus — Request for quotation {RFQ_NO}: assembled boards</title><style>{CSS}
@media print{{table{{break-inside:auto}}tr{{break-inside:avoid}}}}</style></head>
<body><div class="wrap">
{rfq_top("Request for quotation — assembled printed circuit boards",
         f"<b>Canopus</b> motorised astro head · RFQ <b>{RFQ_NO}</b> · issued <b>{DATE}</b> · please reply by <b>{REPLY_BY}</b> · Lisbon, Portugal",
         f"Request for quotation {RFQ_NO}")}

<div class="box"><b>In short.</b> Canopus is a 3-axis motorised camera head made in Portugal. Each head has <b>five boards of three
kinds</b>: one six-layer mainboard, three small round encoder boards and one battery board. We build about <b>100 heads a year</b>
now, planning for <b>500 and 1,000</b>. We want them <b>turnkey</b>: bare boards, all parts bought by you (except as agreed below),
assembled, inspected and delivered. Gerbers, bill of materials (with LCSC numbers where there is one), placement file, schematic and
STEP of each board are in <i>canopus-boards-files.zip</i>; the reply form is <i>canopus-boards-quote-form.xlsx</i>.</div>

<h2>1. The boards</h2>
<table><tr><th>Line</th><th style="width:22%">Board</th><th style="width:12%">Per head<br><span class=small>a year at {vh}</span></th>
<th style="width:36%">Bare board</th><th>Assembly</th></tr>{rows}</table>
<table>
<tr><th>Inspection</th><td>Bare boards 100 % electrically tested. Solder paste inspection and AOI on both faces; X-ray of the parts with
bottom pads (QFN, WQFN with two exposed pads, LGA modules) on the first article and by sample in series. IPC-A-610 class 2</td></tr>
<tr><th>Test points</th><td>Our test jigs (pogo pins, 1 mm round pads on the front face) touch the test points: no solder mask, label,
glue or coating on them, and no flux residue left on them (wash, or a no-clean paste whose residue does not block a crown probe)</td></tr>
<tr><th>Not needed</th><td>Programming (we load the firmware at our test station), conformal coating, hand-fitted connectors (all parts are SMT)</td></tr>
<tr><th>Panels</th><td>Your choice of panel, rails and fiducials; boards delivered single (depanelled), tab stubs sanded flush</td></tr>
<tr><th>Packing</th><td>ESD bags or trays, a moisture-barrier bag for long storage; one label per bag with board, revision, quantity, lot and date</td></tr>
</table>

<h2>2. Parts without an LCSC number</h2>
<p>Most lines carry an LCSC number. These do not: some are generic (any part meeting the value, tolerance, voltage and footprint;
please propose one, we approve it), the rest are named parts to be bought by you, or consigned by us if you cannot buy them.</p>
<table><tr><th>Board</th><th>Value</th><th>Part / specification</th><th>Per board</th></tr>{nol}</table>

<h2>3. Scarce chips: buffer stock</h2>
<p>Four chips have had short or uneven stock. Please quote buying and holding a buffer for the first 100 heads (+10 %), from the
maker or a franchised distributor only (no brokers), with the storage terms; for 1,000 heads a year, a scheduled order placed at least
12 weeks ahead. On 8 December 2026 three of them showed no stock at LCSC or DigiKey: please tell us the stock and lead time
your own channels give, and whether you would rather we consign them.</p>
<table><tr><th>Part</th><th>Maker</th><th>Where</th><th>Buffer</th><th>Notes</th></tr>{buf}</table>

<h2>4. What to quote</h2>
<ul>
<li><b>Per board (A1–A3):</b> price per assembled board at <b>100</b>, <b>500</b> and <b>1,000 heads a year</b> (quantities above),
with the lot size you assume; one-off costs (stencils, set-up, tooling) apart.</li>
<li>Prices excl. VAT; delivery to Lisbon (DAP preferred; otherwise your Incoterm and the freight).</li>
<li>Lead time for the first lot and for repeat lots, and how far ahead you need the forecast.</li>
</ul>
<table><tr><th>Line</th><th>Also</th></tr>{lines}</table>

<h2>5. Questions</h2>
<ol>
<li>Any DFM or DFA comment on the files (pad shapes, via-in-pad, panel, parts you would change for a second source).</li>
<li>The generic parts you propose for the lines in section 2, and any named part you cannot buy.</li>
<li>Your X-ray and AOI records: what we receive with each lot.</li>
<li>Payment terms; quote validity.</li>
</ol>
<p>We buy as a business with an EU VAT number. The first series lot is for 100 heads; the quote is wanted now to plan.</p>

<h2>6. Attached</h2>
<p><i>canopus-boards-files.zip</i>: per board, the Gerber and drill files (zip), the bill of materials and placement file (CSV, in
JLCPCB's column layout), the schematic (PDF) and the 3D model (STEP).</p>
<p class="small">Canopus · {RFQ_NO} · {DATE}.</p>
</div><script>{JS}</script></body></html>
"""


def build_rfq_xlsx(path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    y = PatternFill("solid", fgColor="FFF2CC")
    head = PatternFill("solid", fgColor="E8DCC2")
    wb = Workbook()
    ws = wb.active
    ws.title = "Boards"
    ws["A1"] = f"Canopus — quote form, RFQ {RFQ_NO} (assembled boards)"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f"Issued {DATE}; please reply by {REPLY_BY}. Fill in the yellow cells. Currency of your choice, excl. VAT."
    ws["A3"] = "Supplier:"
    ws["B3"].fill = y
    ws["D3"] = "Currency / Incoterm:"
    ws["E3"].fill = y
    ws.append([])
    ws.append(["Line", "Board", "Per head", "Per board at 100 heads / year", "at 500", "at 1,000", "Lot size assumed",
               "One-off costs (stencils, set-up)", "Weeks, first lot", "Weeks, repeat lot", "Remarks"])
    for c in ws[5]:
        c.font, c.fill, c.alignment = Font(bold=True), head, Alignment(wrap_text=True, vertical="top")
    r = 6
    for ln, pid, rev, folder, key, name, *_ in BOARDS:
        f = fab(folder)
        _, n = current_price(pid, key)
        ws.append([ln, f"{pid} rev {rev} {name}: {f['size'][0]} x {f['size'][1]} mm, {f['layers']} layers, {f['placed']} parts", n])
        ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        for col in "DEFGHIJK":
            ws[f"{col}{r}"].fill = y
        for col in "DEFH":
            ws[f"{col}{r}"].number_format = "#,##0.00"
        r += 1
    for i, t, _ in EXTRA_LINES:
        ws.append([i, t])
        ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        for col in "DEFK":
            ws[f"{col}{r}"].fill = y
        r += 1

    wb2 = wb.create_sheet("Scarce chips")
    wb2["A1"] = f"Canopus — RFQ {RFQ_NO}: buffer stock of the scarce chips"
    wb2["A1"].font = Font(bold=True, size=14)
    wb2.append(["Part", "Maker", "Buffer asked", "Price each", "Stock you see today", "Lead time (weeks)", "Source (franchised)",
                "Storage terms", "Remarks"])
    for c in wb2[2]:
        c.font, c.fill, c.alignment = Font(bold=True), head, Alignment(wrap_text=True, vertical="top")
    r = 3
    for a, b, _, q, _ in BUFFER:
        wb2.append([a, b, q])
        for col in "DEFGHI":
            wb2[f"{col}{r}"].fill = y
        r += 1
    for col, w in zip("ABCDEFGHI", (30, 22, 10, 10, 14, 10, 18, 18, 30)):
        wb2.column_dimensions[col].width = w

    wb3 = wb.create_sheet("Generic parts")
    wb3["A1"] = "Lines without an LCSC number: the part you propose (generic lines) or how you buy it (named parts)"
    wb3["A1"].font = Font(bold=True, size=12)
    wb3.append(["Board", "Value", "Part / specification", "Per board", "Your part number", "Remarks"])
    for c in wb3[2]:
        c.font, c.fill = Font(bold=True), head
    r = 3
    for _, pid, _, folder, *_ in BOARDS:
        for c, m, q in fab(folder)["no_lcsc"]:
            wb3.append([pid, c, m, q])
            wb3[f"E{r}"].fill = y
            wb3[f"F{r}"].fill = y
            r += 1
    for col, w in zip("ABCDEF", (8, 16, 36, 9, 24, 30)):
        wb3.column_dimensions[col].width = w
    for col, w in zip("ABCDEFGHIJK", (6, 58, 8, 14, 12, 12, 10, 14, 10, 10, 30)):
        ws.column_dimensions[col].width = w
    wb.save(path)


def message():
    return f"""Subject: RFQ {RFQ_NO} - three assembled boards (6-layer and 2-layer, all SMT), 100-1,000 sets a year (Canopus)

Hello,

We make Canopus, a 3-axis motorised camera head, in Portugal: about 100 heads a year now, planning for 500 and 1,000.
Each head has a six-layer mainboard (100 x 60 mm, via-in-pad, parts on both faces), three round 30 mm encoder boards
and one battery board, all SMT.

Could you quote them turnkey (bare boards, parts, assembly, AOI and X-ray) at 100, 500 and 1,000 sets a year, with a
buffer stock of four scarce chips? We test and program the boards ourselves on our own jigs.

The attached PDF gives the details and questions, the Excel form is for your prices, and the zip holds the Gerbers,
bills of materials, placement files, schematics and STEP files. We buy as a business with an EU VAT number.

Reply by {REPLY_BY} if possible. Thank you.

Canopus
"""


def message_pt():
    return f"""Assunto: Pedido de cotação {RFQ_NO} - três placas montadas (6 e 2 camadas, só SMT), 100-1.000 conjuntos por ano (Canopus)

Bom dia,

Fabricamos em Portugal a Canopus, uma cabeça motorizada para câmaras: cerca de 100 cabeças por ano agora, a planear
500 e 1.000. Cada cabeça tem uma placa principal de seis camadas (100 x 60 mm, vias no pad, componentes nas duas faces),
três placas redondas de 30 mm para os encoders e uma placa da bateria, tudo SMT.

Podem cotá-las chave na mão (placas, componentes, montagem, AOI e raio X) para 100, 500 e 1.000 conjuntos por ano, com
um stock de reserva de quatro circuitos escassos? Testamos e programamos as placas nós mesmos, nos nossos jigs.

O PDF em anexo (em inglês) tem os detalhes e as perguntas, o Excel é para os preços e o zip tem os Gerbers, as listas de
materiais, os ficheiros de colocação, os esquemas e os STEP. Compramos como empresa, com número de contribuinte.

Resposta até 15 de janeiro de 2027 se possível. Obrigado.

Canopus
"""


def files():
    out = []
    for _, _, _, folder, *_ in BOARDS:
        d = os.path.join(FAB, folder)
        for n in (f"{folder}-gerbers.zip", f"{folder}-bom.csv", f"{folder}-cpl.csv", f"{folder}-schematic.pdf", f"{folder}.step"):
            out.append((os.path.join(d, n), f"{folder}/{n}"))
    return out


def write_zip(path):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for src, name in files():
            z.write(src, name)
        return z.namelist()


def selftest():
    for src, _ in files():
        assert os.path.exists(src), src
    pl = parts_list()
    c = costs()
    per = {"ST-501": 1, "ST-520": 3, "ST-602": 1}
    for ln, pid, rev, folder, key, *_ in BOARDS:
        f = fab(folder)
        assert key in c and c[key]["bom_lines"] == f["bom_lines"], (pid, f["bom_lines"])
        assert int(float(pl[pid]["Qty per head"])) == per[pid], pid
        for k in c[key]["own_lines"]:
            assert k in pl, k
        p, _ = current_price(pid, key)
        assert p[0] >= p[1] >= p[2] > 0, (pid, p)
    m = fab("st-501-prod")
    assert m["layers"] == 6 and m["size"] == (100, 60) and m["sides"] == ["Bottom", "Top"]   # D51, rev B
    assert any(x[1] == "USB4725-03-C" for x in m["no_lcsc"])                                     # sealed USB-C (D105)
    assert fab("st-602")["sides"] == ["Top"]
    boms = {fl: open(os.path.join(FAB, fl, f"{fl}-bom.csv"), encoding="utf-8").read() for _, _, _, fl, *_ in BOARDS}
    for part, _, where, q, _ in BUFFER:
        assert any(part.split()[0] in b for b in boms.values()), part                           # every buffered chip is on a board
        assert q in (110, 330), part


def main():
    selftest()
    if "--check" in sys.argv:
        print("boards RFQ self-test passed")
        return
    os.makedirs(os.path.join(RFQ, "quotes"), exist_ok=True)
    hp = os.path.join(RFQ, "canopus-boards-rfq.html")
    open(hp, "w", encoding="utf-8").write(build_rfq_html())
    print_pdf(hp, os.path.join(RFQ, "canopus-boards-rfq.pdf"))
    build_rfq_xlsx(os.path.join(RFQ, "canopus-boards-quote-form.xlsx"))
    names = write_zip(os.path.join(RFQ, "canopus-boards-files.zip"))
    open(os.path.join(RFQ, "message.txt"), "w", encoding="utf-8").write(message())
    open(os.path.join(RFQ, "message-pt.txt"), "w", encoding="utf-8").write(message_pt())
    out = dict(rfq=RFQ_NO, date=DATE, reply_by=REPLY_BY, volumes=VOLS, first_article=FA_BOARDS, zip=names, boards=[], buffer=[
        dict(part=a, maker=b, where=c, qty=q, note=d) for a, b, c, q, d in BUFFER],
        extra=[dict(line=i, scope=f"{t}: {d}") for i, t, d in EXTRA_LINES])
    tot = [0.0, 0.0, 0.0]
    for ln, pid, rev, folder, key, name, fin, extra in BOARDS:
        f = fab(folder)
        p, n = current_price(pid, key)
        tot = [t + n * x for t, x in zip(tot, p)]
        out["boards"].append(dict(line=ln, part=pid, rev=rev, name=name, per_head=n, size_mm=f["size"], layers=f["layers"],
                                  bom_lines=f["bom_lines"], placed=f["placed"], sides=f["sides"], finish=fin,
                                  no_lcsc=[dict(value=a, part=b, qty=q) for a, b, q in f["no_lcsc"]], current_eur_per_board=p))
    out["current_eur_per_head"] = [round(t, 2) for t in tot]
    json.dump(out, open(os.path.join(RFQ, "rfq.json"), "w", encoding="utf-8"), indent=1)
    print("boards RFQ written:", RFQ, "zip", len(names), "files; per head now EUR", out["current_eur_per_head"])


if __name__ == "__main__":
    main()
