#!/usr/bin/env python3
"""Canopus working book: every technical design and document of the project in one print-ready A4 PDF.

    python3 tools/book/build_book.py            -> docs/book/canopus-working-book.pdf

What goes in is the BOOK list below (parts -> items). An item is
  md(path)            a Markdown document, set in the book style ("Turned", D118);
  pdf(path, ...)      an existing PDF (drawings, schematics, RFQs, ...), placed on the book's A4 pages: landscape
                      sheets turned a quarter turn (top of the sheet at the binding edge), everything scaled to fit
                      inside the running head and the folio;
  html(path, ...)     an existing HTML guide, printed by Chromium with the book's margins;
  gen(name)           a page made here (packaging prints, parts lists, index of part numbers).
The book adds a cover, an about page, the contents (parts, documents and their sections with page numbers), a
divider page per part, dot-grid notes pages at the end of each part (each part starts on a right-hand page),
running heads and page numbers on the outer edge, an index of part numbers and PDF bookmarks.

Printing: A4, both sides, flip on the long edge, at 100 % ("actual size"); 19 mm side margins leave room for any
binding. Needs Chromium via Playwright (node), pypdf, markdown, mdx_truly_sane_lists, pdftoppm.
"""
import csv
import datetime
import html as H
import json
import pathlib
import re
import shutil
import subprocess
import sys

import markdown
import pypdf
from pypdf import PageObject, Transformation
from pypdf.generic import Fit

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/style"))
import turned as T  # noqa: E402
import turned_doc as TD  # noqa: E402

WORK = ROOT / "tools/book/_work"
OUT = ROOT / "docs/book/canopus-working-book.pdf"
EDITION = "Edition 13"
DATE = datetime.date(2026, 12, 8)
D = T.DAY
MM = 72 / 25.4
A4W, A4H = 210 * MM, 297 * MM


# ---------------------------------------------------------------------------------------------------- the book
def md(path, title=None):
    return {"kind": "md", "src": path, "title": title}


def pdf(path, title, pages=None, parts=None, halves=False):
    """halves: a sheet too big for A4 (an A2 schematic) is printed as its left and right halves, 12 mm overlapping."""
    return {"kind": "pdf", "src": path, "title": title, "pages": pages, "parts": parts, "halves": halves}


def split_halves(src, out, overlap_mm=12):
    w = pypdf.PdfWriter()
    for k in range(len(pypdf.PdfReader(str(src)).pages)):
        mb = pypdf.PdfReader(str(src)).pages[k].mediabox
        x0, y0, x1, y1 = float(mb.left), float(mb.bottom), float(mb.right), float(mb.top)
        mid, ov = (x0 + x1) / 2, overlap_mm * MM / 2
        for a, b in ((x0, mid + ov), (mid - ov, x1)):
            # a reader per half: the same page added twice would be one object, and its box and folio would be shared
            new = w.add_page(pypdf.PdfReader(str(src)).pages[k])
            box = pypdf.generic.RectangleObject([a, y0, b, y1])
            new.mediabox = box
            new.cropbox = box
    with open(out, "wb") as f:
        w.write(f)


def html(path, title):
    return {"kind": "html", "src": path, "title": title}


def gen(name, title):
    return {"kind": "gen", "src": name, "title": title}


def drawings(folder, title):
    files = sorted((ROOT / folder).glob("ST-*.pdf"))
    return [pdf(str(f.relative_to(ROOT)), f"{title} {f.stem}") for f in files]


BOOK = [
    ("1", "Project", "Why Canopus exists, what the market offers, every decision taken so far and how the name was chosen.", [
        md("docs/01-research-report.md", "Research report (Phase 1)"),
        md("docs/02-decisions-log.md", "Decisions log"),
        md("docs/09a-name-shortlist.md", "Name shortlist (Phase 9a)"),
    ]),
    ("2", "Engineering specification", "The numbers every other part is checked against: loads, accuracy, power, interfaces, tests.", [
        md("docs/02-engineering-spec.md", "Engineering specification (Phase 2)"),
    ]),
    ("3", "Mechanical design", "The head, its cartridges and wedge, the payload checks, and the A4 drawing of every made part.", [
        md("docs/03-mechanical-design.md", "Mechanical design (Phase 3)"),
        pdf("hardware/drawings/ST-P1-drawing-set.pdf", "P1 part drawings (index and 34 sheets)"),
    ]),
    ("4", "Electronics", "Mainboard, cartridge board, battery board, harness, and the schematics.", [
        md("docs/04-electronics.md", "Electronics (Phase 4)"),
        md("hardware/electronics/harness/README.md", "Wiring harness"),
        md("hardware/electronics/mainboard/doc/st-501-open-connections.md", "ST-501 open connections"),
        pdf("hardware/electronics/fab/st-501/st-501-schematic.pdf", "Schematic ST-501 mainboard, rev A (P1)"),
        pdf("hardware/electronics/fab/st-501-prod/st-501-prod-schematic.pdf", "Schematic ST-501 mainboard, rev B (production)"),
        pdf("hardware/electronics/fab/st-520/st-520-schematic.pdf", "Schematic ST-520 cartridge board"),
        pdf("hardware/electronics/fab/st-602/st-602-schematic.pdf", "Schematic ST-602 battery board"),
        pdf("hardware/electronics/fab/st-934/st-934-schematic.pdf", "Schematic ST-934 jig interface board (board-test station)", halves=True),
    ]),
    ("5", "Firmware", "Motion processor, system processor, the link between them, the simulator and the tests.", [
        md("docs/05-firmware.md", "Firmware (Phase 5)"),
        md("firmware/jig/README.md", "ST-934 jig interface firmware"),
    ]),
    ("6", "Apps", "The Android and Windows apps, the shared interface and the station pages.", [
        md("docs/06-apps.md", "Apps (Phase 6)"),
    ]),
    ("7", "Prototype and bench", "P0 and P1: what to build first, how to measure it, the build guide and the bring-up companion.", [
        md("docs/07-prototype.md", "Prototype (Phase 7)"),
        md("hardware/bom/p1-scarce-chips.md", "Scarce chips for P0/P1: sourcing search"),
        md("docs/measurements/procedures.md", "Measurement procedures M1-M9"),
        html("docs/guides/p0-build-guide.html", "P0 build guide"),
        html("docs/guides/p0-bringup-companion.html", "P0 bring-up companion"),
    ]),
    ("8", "Production", "Design for mass production: tolerances, assembly line, packs, fixtures and jigs, packaging, the pilot run and the requests for quotation.", [
        md("docs/08-production.md", "Design for mass production (Phase 8)"),
        md("hardware/production/tolerances/stackups.md", "Tolerance stack-ups"),
        md("hardware/production/assembly/assembly-line-plan.md", "Assembly line plan"),
        pdf("hardware/production/assembly/station/sample-report-CAN-P2-0001.pdf", "End-of-line test report (sample)"),
        md("hardware/production/packs/pack-build-plan.md", "Battery pack build plan"),
        md("hardware/production/fixtures/README.md", "Assembly fixtures ST-901 to ST-922"),
        *drawings("hardware/production/fixtures/drawings", "Fixture"),
        md("hardware/production/board-jigs/README.md", "Board test and programming jigs ST-930 to ST-934"),
        *drawings("hardware/production/board-jigs/drawings", "Jig"),
        md("hardware/production/drawings/README.md", "Production drawings (deliverable 2)"),
        pdf("hardware/production/drawings/ST-331-rev-D.pdf", "ST-331 wedge top plate, rev D (production)"),
        pdf("hardware/production/drawings/ST-302-rev-D.pdf", "ST-302 wedge lower plate, rev D (production)"),
        pdf("hardware/production/drawings/ST-305-rev-D.pdf", "ST-305 latitude arc, rev D (production)"),
        pdf("hardware/production/drawings/ST-319-rev-D.pdf", "ST-319 top cover, rev D (production)"),
        pdf("hardware/production/drawings/ST-315-rev-E.pdf", "ST-315 front bezel, rev E (production)"),
        pdf("hardware/production/drawings/ST-317-rev-D.pdf", "ST-317 battery tray, rev D (production)"),
        pdf("hardware/production/drawings/ST-318-rev-D.pdf", "ST-318 battery door, rev D (production, D128)"),
        pdf("hardware/production/drawings/ST-327-rev-D.pdf", "ST-327 bezel seal, rev D (production)"),
        pdf("hardware/production/drawings/ST-325-rev-D.pdf", "ST-325 battery door seal, rev D (production)"),
        pdf("hardware/production/drawings/ST-301-rev-D.pdf", "ST-301 base plate, rev D (production)"),
        pdf("hardware/production/drawings/ST-304-rev-D.pdf", "ST-304 wedge hinge pin, rev D (production)"),
        pdf("hardware/production/drawings/ST-605-rev-D.pdf", "ST-605 pack shell, lower, rev D (production, D129)"),
        pdf("hardware/production/drawings/ST-612-rev-D.pdf", "ST-612 pack shell, upper, rev D (production, D129, D130)"),
        pdf("hardware/production/drawings/ST-610-rev-D.pdf", "ST-610 pack seal, rev D (production, D129)"),
        pdf("hardware/production/drawings/ST-606-rev-D.pdf", "ST-606 cell holder, rev D (production)"),
        pdf("hardware/production/drawings/ST-611-rev-D.pdf", "ST-611 pack light pipe, rev D (production, D130)"),
        pdf("hardware/production/drawings/ST-613-rev-A.pdf", "ST-613 pack window overlay, rev A (new, D130)"),
        md("hardware/production/weight/README.md", "Weight study: the wedge set against D91 (Q112)"),
        md("hardware/production/packaging/README.md", "Packaging"),
        pdf("hardware/production/packaging/foam-layers.pdf", "Foam insert layers"),
        gen("packaging", "Packaging prints: box, labels, quick-start card"),
        md("hardware/production/pilot/README.md", "P2 pilot run"),
        pdf("hardware/production/pilot/p2-order-guides.pdf", "P2 order plan and order guides"),
        md("hardware/production/rfq/README.md", "Requests for quotation"),
        pdf("hardware/production/rfq/reducers/canopus-reducer-rfq.pdf", "RFQ CAN-RFQ-001 strain-wave reducers"),
        pdf("hardware/production/rfq/equipment/canopus-equipment-rfq.pdf", "RFQ CAN-RFQ-002 test equipment"),
        pdf("hardware/production/rfq/battery-pack/canopus-pack-rfq.pdf", "RFQ CAN-RFQ-003 battery packs"),
        pdf("hardware/production/rfq/foam/canopus-foam-rfq.pdf", "RFQ CAN-RFQ-004 foam inserts"),
        pdf("hardware/production/rfq/gaskets/canopus-gasket-rfq.pdf", "RFQ CAN-RFQ-005 die-cut gaskets"),
        pdf("hardware/production/rfq/moulded-parts/canopus-moulding-rfq.pdf", "RFQ CAN-RFQ-006 moulded parts and tools"),
        pdf("hardware/production/rfq/motors-pulleys-belts-clamp/canopus-drive-rfq.pdf", "RFQ CAN-RFQ-007 motors, pulleys, belts, clamp"),
        pdf("hardware/production/rfq/cnc-parts/canopus-cnc-rfq.pdf", "RFQ CAN-RFQ-008 CNC metal parts"),
        pdf("hardware/production/rfq/boards/canopus-boards-rfq.pdf", "RFQ CAN-RFQ-009 assembled boards"),
    ]),
    ("9", "User guide", "How the head is used: the operating chapters of the manual.", [
        md("docs/09-user-guide.md", "User guide"),
    ]),
    ("A", "Appendices", "Parts lists, the order plan, the style guide and an index of part numbers.", [
        gen("parts", "Master parts list (P1)"),
        gen("production", "Production parts list"),
        gen("orderplan", "P0 and P1 order plan"),
        pdf("docs/style/canopus-style-guide.pdf", "Style guide, Edition 2 (Turned)"),
        gen("index", "Index of part numbers"),
    ]),
]


# ---------------------------------------------------------------------------------------------------- style
def css_base():
    return TD.font_faces(weights=(400, 500, 600), mono=True) + f"""
:root{{--ink:{D['ink']};--muted:{D['muted']};--faint:{D['faint']};--line:{D['line']};--panel:{D['panel']};
  --accent:{D['accent']};--soft:{D['accent_soft']};--gun:{D['gunmetal']};--ti:{D['titanium']};--bg:{D['bg']}}}
*{{box-sizing:border-box}}
html{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{margin:0;font-family:{T.FONT};color:var(--ink);font-size:9.4pt;line-height:1.45;
  font-variant-numeric:tabular-nums;font-feature-settings:"tnum";background:#fff}}
code,pre,.mono{{font-family:{T.MONO}}}
"""


CHAPTER_CSS = """
@page{size:A4;margin:21mm 19mm 21mm 19mm}
.kicker{font-size:8.5pt;font-weight:500;color:var(--accent);letter-spacing:.01em;margin:0 0 3mm}
h1{font-size:25pt;line-height:1.08;font-weight:600;letter-spacing:-.02em;margin:0 0 2.5mm}
.sub{color:var(--muted);font-size:9.5pt;margin:0 0 6mm;padding-bottom:5mm;border-bottom:1px solid var(--line)}
h2{font-size:15pt;line-height:1.15;font-weight:600;letter-spacing:-.015em;margin:8mm 0 3mm;padding-top:3mm;
  border-top:1px solid var(--line);break-after:avoid}
h3{font-size:11pt;font-weight:600;letter-spacing:-.01em;margin:5mm 0 2mm;break-after:avoid}
h4,h5{font-size:9.6pt;font-weight:600;margin:4mm 0 1.5mm;break-after:avoid}
p{margin:0 0 2.4mm;orphans:3;widows:3}
ul,ol{margin:0 0 2.6mm;padding-left:5.5mm}
li{margin:0 0 1mm}
li>ul,li>ol{margin-top:1mm}
strong,b{font-weight:600}
a{color:inherit;text-decoration:none;border-bottom:.5px solid var(--ti)}
hr{border:0;border-top:1px solid var(--line);margin:5mm 0}
code{font-size:.86em;background:var(--panel);padding:.2mm 1mm;border-radius:1.2mm;overflow-wrap:anywhere}
pre{font-size:7.4pt;line-height:1.4;background:var(--panel);border:1px solid var(--line);border-radius:2.5mm;
  padding:3mm 3.5mm;white-space:pre-wrap;overflow-wrap:anywhere;break-inside:avoid}
pre code{background:none;padding:0;font-size:1em}
blockquote{margin:0 0 3mm;padding:2mm 4mm;border-left:2pt solid var(--accent);background:var(--panel);
  border-radius:0 2mm 2mm 0}
blockquote p:last-child{margin:0}
table{width:100%;border-collapse:collapse;margin:1mm 0 4mm;font-size:7.9pt;line-height:1.35}
thead{display:table-header-group}
tr{break-inside:avoid}
th{text-align:left;font-weight:600;background:var(--panel);border-bottom:1px solid var(--ti);padding:1.4mm 1.8mm;
  vertical-align:bottom}
td{border-bottom:.5pt solid var(--line);padding:1.3mm 1.8mm;vertical-align:top;overflow-wrap:break-word}
td code,th code{font-size:.92em}
figure{margin:3mm 0 5mm;break-inside:avoid;text-align:center}
figure img{max-width:100%;max-height:185mm;display:inline-block}
figcaption{font-size:8pt;color:var(--muted);margin-top:1.8mm;text-align:left}
img{max-width:100%}
"""


# ---------------------------------------------------------------------------------------------------- Markdown
def md_to_html(path, kicker, title_override=None):
    src = (ROOT / path).read_text(encoding="utf-8")
    base = (ROOT / path).parent
    body = markdown.markdown(src, extensions=["tables", "fenced_code", "attr_list", "mdx_truly_sane_lists"],
                             extension_configs={"mdx_truly_sane_lists": {"nested_indent": 2}}, output_format="html5")

    def fix_src(m):
        s = m.group(2)
        if not re.match(r"^[a-z]+:", s):
            s = (base / s).resolve().as_uri()
        return f'{m.group(1)}"{s}"'
    body = re.sub(r'(<img[^>]*?\ssrc=)"([^"]+)"', fix_src, body)

    # a paragraph holding only images -> figure(s) with the alt text as the caption
    def figure(m):
        imgs = re.findall(r"<img[^>]*>", m.group(1))
        out = []
        for i in imgs:
            alt = re.search(r'alt="([^"]*)"', i)
            cap = H.unescape(alt.group(1)) if alt else ""
            out.append(f"<figure>{i}" + (f"<figcaption>{H.escape(cap)}</figcaption>" if len(cap) > 12 else "")
                       + "</figure>")
        return "".join(out)
    body = re.sub(r"<p>\s*((?:<img[^>]*>\s*)+)</p>", figure, body)

    # the title and the "Rev C · date" line under it
    m = re.search(r"<h1[^>]*>(.*?)</h1>\s*(<p>(.*?)</p>)?", body, re.S)
    title, sub = (title_override or "", "")
    if m:
        title = title_override or re.sub(r"<[^>]+>", "", m.group(1))
        first = m.group(3) or ""
        if first and len(re.sub(r"<[^>]+>", "", first)) < 160 and ("·" in first or re.search(r"\b20\d\d\b", first)):
            sub, body = first, body[:m.start()] + body[m.end():]
        else:
            body = body[:m.start()] + body[m.end(1) + 5:]
    head = (f'<div class="kicker">{H.escape(kicker)}</div><h1>{H.escape(title)}</h1>'
            + (f'<p class="sub">{sub}</p>' if sub else '<div class="sub" style="padding:0"></div>'))
    return title, page(head + body, CHAPTER_CSS)


def page(body, css):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{css_base()}{css}</style></head>'
            f"<body>{body}</body></html>")


# ---------------------------------------------------------------------------------------------------- generated
def esc(s):
    return H.escape(str(s or ""))


def csv_table(path, cols, widths=None, where=None):
    rows = list(csv.DictReader(open(ROOT / path, encoding="utf-8")))
    for r in rows:
        if "Wave" in r:
            r["Wave#"] = r["Wave"].split(" - ")[0]
    if where:
        rows = [r for r in rows if where(r)]
    cg = "".join(f'<col style="width:{w}">' for w in widths) if widths else ""
    th = "".join(f"<th>{esc(h)}</th>" for h, _ in cols)
    tr = "".join("<tr>" + "".join(f"<td>{esc(r.get(k, ''))}</td>" for _, k in cols) + "</tr>" for r in rows)
    return f"<table><colgroup>{cg}</colgroup><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>", len(rows)


def gen_page(name, kicker, title, index_rows=None):
    sub = ""
    if name == "parts":
        t, n = csv_table("hardware/bom/master-parts-list.csv",
                         [("ID", "ID"), ("Name", "Name"), ("Qty", "Qty per head"), ("Prototype material", "Material (prototype)"),
                          ("Production material", "Material (production)"), ("Make / buy", "Make/Buy"), ("Supplier", "Supplier")],
                         ["9%", "30%", "5%", "17%", "17%", "7%", "15%"])
        sub = f"From <code>hardware/bom/master-parts-list.csv</code>: {n} lines, the P1 head as designed. Prices are in the cost model."
    elif name == "production":
        t, n = csv_table("hardware/bom/production-parts-list.csv",
                         [("ID", "ID"), ("Name", "Name"), ("Group", "Group"), ("Qty", "Qty per head"),
                          ("Process / material", "Production process / material"), ("Make / buy", "Make/Buy"),
                          ("EUR each @1000", "Unit EUR @1000")],
                         ["8%", "27%", "15%", "5%", "29%", "7%", "9%"])
        sub = f"From <code>hardware/bom/production-parts-list.csv</code>: {n} lines. Working figures from the cost model, not quotes, unless the cost model says “quoted”."
    elif name == "orderplan":
        t, n = csv_table("hardware/bom/order-plan-p0-p1.csv",
                         [("Wave", "Wave#"), ("For", "Round"), ("Supplier", "Supplier"), ("ID", "ID"), ("Item", "Item"),
                          ("Qty", "Qty"), ("Supplier part no.", "Supplier part no."), ("EUR each", "Unit price EUR"),
                          ("Note", "Status / note")],
                         ["5%", "5%", "12%", "7%", "22%", "4%", "13%", "6%", "26%"])
        sub = f"From <code>hardware/bom/order-plan-p0-p1.csv</code>: {n} lines. Prices and stock were checked on the date in the file; check again before ordering."
    elif name == "packaging":
        figs = [("box-dieline.png", "Box dieline, flat (the PDF is 1 675 × 770 mm; scaled here)."),
                ("box-panel-label.png", "Box side-panel label, 150 × 100 mm."),
                ("box-label-template.png", "Box label template, 100 × 150 mm."),
                ("quick-start-card-1.png", "Quick-start card, front (111 × 154 mm)."),
                ("quick-start-card-2.png", "Quick-start card, back."),
                ("station-label.png", "Head label from the end-of-line station, 62 × 36 mm (sample CAN-P2-0001), at twice its size.")]
        cells = "".join(f'<figure class="pk"><img src="{(WORK / "raster" / f).as_uri()}"><figcaption>{esc(c)}</figcaption></figure>'
                        for f, c in figs)
        t = f'<div class="pkgrid">{cells}</div>'
        sub = "The print files in <code>hardware/production/packaging/</code>, shown here to check layout and wording. Print the originals at full size for real use."
    elif name == "index":
        rows = "".join(f'<tr><td class="mono">{esc(p)}</td><td>{esc(n)}</td><td>{esc(w)}</td><td class="pg">{pg}</td></tr>'
                       for p, n, w, pg in index_rows)
        t = ('<table class="ix"><colgroup><col style="width:13%"><col style="width:55%"><col style="width:22%"><col style="width:10%">'
             '</colgroup><thead><tr><th>Part</th><th>Name</th><th>Sheet</th><th class="pg">Page</th></tr></thead>'
             f"<tbody>{rows}</tbody></table>")
        sub = "Every drawing and schematic in this book by part number. Parts without a sheet are in the parts lists."
    extra = """.pkgrid{display:grid;grid-template-columns:1fr 1fr;gap:6mm 8mm}.pk{margin:0}.pk img{max-height:95mm;
      border:1px solid var(--line)}.pk:first-child{grid-column:1/3}.pk:first-child img{max-height:70mm}
      table.ix td.pg,table.ix th.pg{text-align:right}td.mono{font-family:""" + T.MONO + ";font-size:7.6pt;white-space:nowrap}"
    head = f'<div class="kicker">{esc(kicker)}</div><h1>{esc(title)}</h1><p class="sub">{sub}</p>'
    return page(head + t, CHAPTER_CSS + extra)


def raster_packaging():
    r = WORK / "raster"
    r.mkdir(parents=True, exist_ok=True)
    jobs = [("hardware/production/packaging/artwork/box-dieline.pdf", "box-dieline", 40),
            ("hardware/production/packaging/artwork/box-panel-label.pdf", "box-panel-label", 200),
            ("hardware/production/packaging/label/box-label-template.pdf", "box-label-template", 200),
            ("hardware/production/packaging/quick-start-card.pdf", "quick-start-card", 200),
            ("hardware/production/assembly/station/sample-label-CAN-P2-0001.pdf", "station-label", 300)]
    for src, stem, dpi in jobs:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-png", str(ROOT / src), str(r / stem)], check=True)
        outs = sorted(r.glob(stem + "-*.png"))
        if len(outs) == 1:
            outs[0].rename(r / f"{stem}.png")
        else:
            for i, o in enumerate(outs, 1):
                o.rename(r / f"{stem}-{i}.png")


# ---------------------------------------------------------------------------------------------------- book pages
BOOK_CSS = """
@page{size:A4;margin:0}
.pg{width:210mm;height:297mm;position:relative;overflow:hidden;break-after:page}
.pg:last-child{break-after:auto}
"""


def rings(cx, cy, r_max, step=6, stroke="#BEC2C6", boss=True, boss_r=16, width=.5):
    return T.rings_svg(cx, cy, r_max, step=step, stroke=stroke, boss=D["accent"] if boss else None, boss_r=boss_r,
                       width=width)


def cover_html(commit):
    g = D["gunmetal"]
    svg = (f'<svg viewBox="0 0 210 297" width="210mm" height="297mm" style="position:absolute;inset:0">'
           f'<rect width="210" height="297" fill="{g}"/>{rings(168, 92, 150, step=4.2, stroke="#C3C7CC", boss_r=13, width=.35)}</svg>')
    return f"""<div class="pg">{svg}
<div style="position:absolute;left:19mm;right:19mm;bottom:30mm;color:#F3F3F1">
 <div style="font-size:11pt;font-weight:500;color:#C3C7CC;margin-bottom:5mm">Technical designs and documents</div>
 <div style="font-size:54pt;font-weight:600;letter-spacing:-.03em;line-height:1">Canopus</div>
 <div style="font-size:26pt;font-weight:500;letter-spacing:-.02em;line-height:1.1;margin-top:2mm">Working book</div>
 <div style="margin-top:12mm;border-top:1px solid #4A4F56;padding-top:4mm;font-size:9pt;color:#C3C7CC;display:flex;
   justify-content:space-between"><span>{EDITION} · {DATE.day} December {DATE.year}</span>
   <span>Three-axis motorised head · P1 design · production plan</span></div>
</div></div>
<div class="pg"><div style="position:absolute;left:19mm;right:19mm;bottom:22mm;font-size:7.8pt;color:{D['muted']};line-height:1.5">
 Canopus working book, {EDITION}, {DATE.day} December {DATE.year}.<br>
 Built from github.com/bmonte777/start-tracker-project at commit {commit} by <span class="mono">tools/book/build_book.py</span>.
 The repository is the source of truth: when a page here and a file there differ, the file wins.<br>
 Print on A4, both sides, flip on the long edge, at actual size (100 %).</div></div>"""


def about_html(parts_list, total):
    lis = "".join(f'<tr><td class="pn">{esc(n)}</td><td><b>{esc(t)}</b><br><span class="mu">{esc(d)}</span></td></tr>'
                  for n, t, d in parts_list)
    return f"""<div class="pg"><div class="tx">
<div class="kicker">About this book</div>
<h1>What is in here and how to use it</h1>
<p class="lead">Every design and document of the Canopus project as of {DATE.day} December {DATE.year}, in one printed
book to read, mark up and take to the bench. {total} pages in nine parts and the appendices.</p>
<table class="parts">{lis}</table>
<div class="cols">
<div><h3>Where things stand</h3>
<p>Phases 1 to 6 are done on paper and in the simulator. Phase 7 (prototypes P0 and P1) is at the order stage and
Phase 8 (production) is planned in full but waits for P0 measurements and supplier quotes.
<b>Nothing has run on a real head yet</b>: every figure comes from calculation, CAD or the simulator until the
P0 and P1 measurements replace it. Items marked “pending P1” are open on purpose.</p>
<h3>How to read the numbers</h3>
<p><b>ST-xxx</b> is a part number (index at the back). <b>D</b>nn is a decision in the decisions log (Part 1),
<b>Q</b>nn a question that led to one. <b>P1–P5</b> are the five payload envelopes the design is checked against.
Units are metric; angles in °, ′ and ″.</p></div>
<div><h3>Drawings and sheets</h3>
<p>Drawings, schematics and requests for quotation are reproduced from their own PDFs, a little reduced so the page
head and number fit. Landscape sheets are turned a quarter turn: turn the book clockwise to read them. Dimensions
are read from the numbers, never measured off the paper.</p>
<h3>Working in it</h3>
<p>Each part ends with dot-grid notes pages. Write measurements, changes and questions there and next to the text;
they go back into the repository at the next session. Violet marks the one thing that matters on a page;
the contents list every section with its page.</p></div></div>
</div></div>"""


def short(t, n=58):
    """Section names for the contents: drop a trailing "(approved: ...)" and long tails."""
    t = re.sub(r"\s*\((approved|Bruno|answers)[^)]*\)?.*$", "", t, flags=re.I).strip(" —-:")
    if len(t) > n:
        t = t[:n].rsplit(" ", 1)[0].rstrip(" ,;:—-") + " …"
    return t


def contents_html(entries, n_pages_hint=None):
    rows = []
    for e in entries:
        if e["level"] == 0:
            rows.append(f'<div class="c0"><span class="pn">{esc(e["num"])}</span><span class="t">{esc(e["title"])}</span>'
                        f'<span class="p">{e["page"]}</span></div>')
        elif e["level"] == 1:
            rows.append(f'<div class="c1"><span class="t">{esc(e["title"])}</span><span class="dots"></span>'
                        f'<span class="p">{e["page"]}</span></div>')
        else:
            rows.append(f'<div class="c2"><span class="t">{esc(e["title"])}</span><span class="dots"></span>'
                        f'<span class="p">{e["page"]}</span></div>')
    return f"""<div class="flow"><div class="kicker">Contents</div><h1>Contents</h1><div class="toc">{''.join(rows)}</div></div>"""


def divider_html(num, title, desc, items):
    lis = "".join(f'<div class="c1"><span class="t">{esc(t)}</span><span class="dots"></span><span class="p">{p}</span></div>'
                  for t, p in items)
    svg = (f'<svg viewBox="0 0 210 297" width="210mm" height="297mm" style="position:absolute;inset:0">'
           f'{rings(210, 297, 120, step=5, stroke="#8D939A", boss=True, boss_r=10, width=.4)}</svg>')
    return f"""<div class="pg">{svg}<div class="tx">
<div class="partno">{'Part ' + esc(num) if num != 'A' else 'Appendices'}</div>
<div class="ptitle">{esc(title) if num != 'A' else ''}</div>
<p class="pdesc">{esc(desc)}</p>
<div class="dl"><div class="kicker" style="margin-bottom:2mm">In this part</div>{lis}</div></div></div>"""


def notes_html():
    dots = ""
    pitch = 5
    for y in range(32, 278, pitch):
        dots += "".join(f'<circle cx="{x}" cy="{y}" r=".28"/>' for x in range(19, 192, pitch))
    return (f'<div class="pg"><svg viewBox="0 0 210 297" width="210mm" height="297mm" style="position:absolute;inset:0">'
            f'<g fill="{D["line"]}">{dots}</g></svg><div style="position:absolute;left:19mm;top:21mm;font-size:8.5pt;'
            f'font-weight:600;color:{D["muted"]}">Notes</div></div>')


FRONT_CSS = """
.tx{position:absolute;left:19mm;right:19mm;top:21mm;bottom:21mm}
.kicker{font-size:8.5pt;font-weight:500;color:var(--accent);margin:0 0 3mm}
h1{font-size:25pt;line-height:1.08;font-weight:600;letter-spacing:-.02em;margin:0 0 4mm}
h3{font-size:10pt;font-weight:600;margin:4mm 0 1.5mm}
p{margin:0 0 2.4mm}
.lead{font-size:11pt;line-height:1.4;color:var(--ink);max-width:150mm;margin-bottom:6mm}
.mu{color:var(--muted)}
table.parts{border-collapse:collapse;width:100%;margin-bottom:6mm;font-size:8.6pt}
table.parts td{border-top:.5pt solid var(--line);padding:1.5mm 2mm;vertical-align:top}
table.parts td.pn{width:10mm;font-weight:600;color:var(--accent);font-size:11pt}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:9mm;font-size:8.8pt}
.flow{padding:0}
@page{size:A4;margin:21mm 19mm 21mm 19mm}
.toc{columns:2;column-gap:9mm;font-size:8.2pt}
.c0{display:flex;gap:2.5mm;align-items:baseline;font-weight:600;font-size:10.5pt;margin:4.5mm 0 1.6mm;
  break-after:avoid;break-inside:avoid;border-top:1px solid var(--ti);padding-top:1.6mm}
.c0 .pn{color:var(--accent);min-width:5mm}.c0 .t{flex:1}
.c1,.c2{display:flex;align-items:baseline;gap:1.5mm;break-inside:avoid}
.c1{font-weight:600;margin:1.4mm 0 .5mm}.c2{color:var(--muted);padding-left:3.5mm;margin:.2mm 0;font-size:7.8pt}
.dots{flex:1;border-bottom:.6pt dotted var(--line);transform:translateY(-1.2mm)}
.c0 .p,.c1 .p,.c2 .p{min-width:7mm;text-align:right}
.partno{font-size:13pt;font-weight:600;color:var(--accent);margin-top:58mm}
.ptitle{font-size:38pt;font-weight:600;letter-spacing:-.025em;line-height:1.04;margin:2mm 0 5mm;max-width:150mm}
.pdesc{font-size:11pt;line-height:1.4;color:var(--muted);max-width:125mm;margin-bottom:14mm}
.dl{max-width:118mm;font-size:9pt}
.dl .c1{font-weight:500;margin:1.2mm 0}
"""


def folio_html(folios):
    out = []
    for f in folios:
        if not f:
            out.append('<div class="pg"></div>')
            continue
        num, run, right = f["num"], f["run"], f["right"]
        side = "right:13mm;text-align:right" if right else "left:13mm;text-align:left"
        oside = "left:19mm" if right else "right:19mm"
        out.append(f"""<div class="pg">
<div style="position:absolute;top:9.5mm;{side};font-size:7.4pt;color:{D['muted']};white-space:nowrap">{esc(run)}</div>
<div style="position:absolute;top:9.5mm;{oside};font-size:7.4pt;font-weight:600;color:{D['ink']}">Canopus</div>
<div style="position:absolute;bottom:9mm;{side};font-size:9pt;font-weight:600;color:{D['ink']}">{num}</div>
<div style="position:absolute;bottom:9.4mm;{oside};font-size:6.8pt;color:{D['faint']}">Working book · {EDITION}</div>
</div>""")
    return page("".join(out), BOOK_CSS + "html,body{background:transparent!important}")


# ---------------------------------------------------------------------------------------------------- printing
def print_jobs(jobs):
    if not jobs:
        return
    jf = WORK / "jobs.json"
    jf.write_text(json.dumps(jobs))
    subprocess.run(["node", str(ROOT / "tools/book/print.mjs"), str(jf)], check=True, stdout=subprocess.DEVNULL)


def outline_of(pdf_path):
    r = pypdf.PdfReader(str(pdf_path))
    res = []

    def walk(o, d):
        for x in o:
            if isinstance(x, list):
                walk(x, d + 1)
            else:
                res.append((d, x.title, r.get_destination_page_number(x)))
    walk(r.outline, 0)
    return res


# ---------------------------------------------------------------------------------------------------- placing
def place(src, box_mm=(12, 16, 12, 16)):
    """Put a source page on a blank A4 page inside box (left, top, right, bottom in mm); landscape turned so its top
    is at the left edge (turn the book clockwise to read)."""
    src.transfer_rotation_to_content()
    mb = src.mediabox
    x0, y0, w, h = float(mb.left), float(mb.bottom), float(mb.width), float(mb.height)
    l, t, r, b = (v * MM for v in box_mm)
    aw, ah = A4W - l - r, A4H - t - b
    if w > h * 1.05:   # landscape: rotate 90 degrees counter-clockwise
        s = min(aw / h, ah / w, 1.0)
        tw, th = h * s, w * s
        tx = l + (aw - tw) / 2 + tw
        ty = b + (ah - th) / 2
        tf = Transformation().translate(-x0, -y0).scale(s, s).rotate(90).translate(tx, ty)
    else:
        s = min(aw / w, ah / h, 1.0)
        tw, th = w * s, h * s
        tx = l + (aw - tw) / 2
        ty = b + (ah - th) / 2
        tf = Transformation().translate(-x0, -y0).scale(s, s).translate(tx, ty)
    # transform the page itself (keeps its resources shared with the other pages of the same file)
    src.add_transformation(tf)
    box = pypdf.generic.RectangleObject([0, 0, A4W, A4H])
    src.mediabox = box
    src.cropbox = box
    for k in ("/TrimBox", "/BleedBox", "/ArtBox"):
        if k in src:
            del src[k]
    return src, s


# ---------------------------------------------------------------------------------------------------- build
def main():
    if WORK.exists():
        shutil.rmtree(WORK)
    (WORK / "html").mkdir(parents=True)
    (WORK / "pdf").mkdir(parents=True)
    T.install_fonts()
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    raster_packaging()

    # pass 1: render every md / html / gen item (except the index) and read the inserted PDFs
    jobs = []
    for pnum, ptitle, _, items in BOOK:
        kick = f"Part {pnum} · {ptitle}" if pnum != "A" else "Appendix"
        for k, it in enumerate(items):
            it["id"] = f"p{pnum}-{k:02d}"
            it["run"] = ptitle
            if it["kind"] == "md":
                title, doc = md_to_html(it["src"], kick, it["title"])
                it["title"] = it["title"] or title
                hp = WORK / "html" / f"{it['id']}.html"
                hp.write_text(doc, encoding="utf-8")
                it["pdf"] = WORK / "pdf" / f"{it['id']}.pdf"
                jobs.append({"html": str(hp), "pdf": str(it["pdf"]), "outline": True})
            elif it["kind"] == "html":
                it["pdf"] = WORK / "pdf" / f"{it['id']}.pdf"
                jobs.append({"html": str(ROOT / it["src"]), "pdf": str(it["pdf"]), "wait": 300,
                             "css": "@page{size:A4;margin:21mm 19mm 21mm 19mm} html,body{background:#fff!important}",
                             "script": "document.documentElement.setAttribute('data-theme','day')"})
            elif it["kind"] == "gen" and it["src"] != "index":
                hp = WORK / "html" / f"{it['id']}.html"
                hp.write_text(gen_page(it["src"], kick, it["title"]), encoding="utf-8")
                it["pdf"] = WORK / "pdf" / f"{it['id']}.pdf"
                jobs.append({"html": str(hp), "pdf": str(it["pdf"])})
            elif it["kind"] == "pdf" and it.get("halves"):
                it["pdf"] = WORK / "pdf" / f"{it['id']}.pdf"
                split_halves(ROOT / it["src"], it["pdf"])
            elif it["kind"] == "pdf":
                it["pdf"] = ROOT / it["src"]
    print_jobs(jobs)
    print(f"pass 1: {len(jobs)} documents printed")

    for _, _, _, items in BOOK:
        for it in items:
            if it["kind"] == "gen" and it["src"] == "index":
                it["n"] = None
                continue
            r = pypdf.PdfReader(str(it["pdf"]))
            it["n"] = len(r.pages)
            it["sections"] = [(t, p) for d, t, p in outline_of(it["pdf"]) if d == 1] if it["kind"] == "md" else []

    # index rows (part numbers on sheets) - from the title blocks of every inserted sheet
    sheet_parts = []   # (item, page offset, part, name)
    names = {}
    for f in ("hardware/bom/master-parts-list.csv", "hardware/bom/production-parts-list.csv"):
        for r in csv.DictReader(open(ROOT / f, encoding="utf-8")):
            names.setdefault(r["ID"], r["Name"])
    for _, _, _, items in BOOK:
        for it in items:
            if it["kind"] != "pdf":
                continue
            r = pypdf.PdfReader(str(it["pdf"]))
            for i, pg in enumerate(r.pages):
                txt = pg.extract_text() or ""
                m = re.search(r"Part\s+ST\s?-\s?(\d{3}(?:-\d)?)\s*\n\s*Name\s+(.+)", txt)
                if m:
                    nm = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", m.group(2).strip()))
                    sheet_parts.append((it, i, "ST-" + m.group(1), re.sub(r"\s+,", ",", nm), "drawing"))
                elif "schematic" in it["src"]:
                    pn = re.search(r"st-(\d{3})", it["src"]).group(1)
                    if i == 0:
                        nm = {"501": "Mainboard", "520": "Cartridge board", "602": "Battery board", "934": "Jig interface board"}[pn]
                        rev = " rev B (production)" if "prod" in it["src"] else ""
                        sheet_parts.append((it, i, f"ST-{pn}", nm + rev, "schematic, one A2 sheet in two halves" if it.get("halves") else f"schematic, {it['n']} sheet{'s' if it['n'] > 1 else ''}"))
    n_index = 2  # placeholder; measured below

    # layout: front matter = cover + verso + about + contents (measured) ; parts each start on a right page
    def layout(n_contents, n_index):
        pages = []   # list of dicts describing each physical page
        pages.append({"type": "cover"})
        pages.append({"type": "verso"})
        pages.append({"type": "about"})
        for i in range(n_contents):
            pages.append({"type": "contents", "i": i})
        for pnum, ptitle, desc, items in BOOK:
            if len(pages) % 2 == 1:          # next page index even -> physical odd? (index 0 = page 1, right)
                pages.append({"type": "notes", "run": ptitle})
            pages.append({"type": "divider", "part": pnum})
            for it in items:
                it["start"] = len(pages) + 1
                n = it["n"] if it["n"] is not None else n_index
                for k in range(n):
                    pages.append({"type": "item", "item": it, "k": k, "run": ptitle})
            # two notes pages, then make the part end on a left page so the next part opens on the right
            pages.append({"type": "notes", "run": ptitle})
            pages.append({"type": "notes", "run": ptitle})
            if len(pages) % 2 == 1:
                pages.append({"type": "notes", "run": ptitle})
        return pages

    def contents_entries():
        es = []
        for pnum, ptitle, _, items in BOOK:
            es.append({"level": 0, "num": pnum, "title": ptitle if pnum != "A" else "Appendices",
                       "page": items[0]["start"] - 1})
            prev = None
            for it in items:
                t = it["title"]
                grp = re.match(r"(Fixture|Jig) ST-", t)
                if grp:
                    if prev == grp.group(1):
                        continue
                    prev = grp.group(1)
                    t = {"Fixture": "Fixture drawings ST-901 to ST-921", "Jig": "Jig drawings ST-931 to ST-933"}[grp.group(1)]
                else:
                    prev = None
                es.append({"level": 1, "title": t, "page": it["start"]})
                for st, sp in it.get("sections", []):
                    es.append({"level": 2, "title": short(st), "page": it["start"] + sp})
        return es

    def index_rows():
        rows = []
        for it, i, pn, nm, what in sheet_parts:
            what = what if what != "drawing" else ("production drawing" if "production" in it["src"] else "drawing")
            rows.append((pn, nm, what, it["start"] + i))
        rows.sort(key=lambda r: (r[0], r[3]))
        return rows

    # measure contents and index lengths (page numbers do not change their length much: two rounds)
    n_contents, idx_item = 3, next(it for _, _, _, its in BOOK for it in its if it["src"] == "index")
    for _ in range(3):
        layout(n_contents, n_index)
        ch = WORK / "html" / "contents.html"
        ch.write_text(page(contents_html(contents_entries()), FRONT_CSS), encoding="utf-8")
        ih = WORK / "html" / "index.html"
        ih.write_text(gen_page("index", "Appendix", idx_item["title"], index_rows()), encoding="utf-8")
        print_jobs([{"html": str(ch), "pdf": str(WORK / "pdf/contents.pdf")},
                    {"html": str(ih), "pdf": str(WORK / "pdf/index.pdf")}])
        nc = len(pypdf.PdfReader(str(WORK / "pdf/contents.pdf")).pages)
        ni = len(pypdf.PdfReader(str(WORK / "pdf/index.pdf")).pages)
        if (nc, ni) == (n_contents, n_index):
            break
        n_contents, n_index = nc, ni
    idx_item["pdf"], idx_item["n"] = WORK / "pdf/index.pdf", n_index
    pages = layout(n_contents, n_index)
    total = len(pages)

    # front pages, dividers, notes and the folio layer
    fh = WORK / "html" / "front.html"
    parts_list = [(p if p != "A" else "A", t if p != "A" else "Appendices", d) for p, t, d, _ in BOOK]
    fh.write_text(page(cover_html(commit) + about_html(parts_list, total), FRONT_CSS + BOOK_CSS), encoding="utf-8")
    divs = []
    for pnum, ptitle, desc, items in BOOK:
        lst = [(e["title"], e["page"]) for e in contents_entries() if e["level"] == 1 and
               any(it["start"] <= e["page"] < it["start"] + it["n"] for it in items)]
        divs.append(divider_html(pnum, ptitle, desc, lst))
    dh = WORK / "html" / "dividers.html"
    dh.write_text(page("".join(divs), FRONT_CSS + BOOK_CSS), encoding="utf-8")
    nh = WORK / "html" / "notes.html"
    nh.write_text(page(notes_html(), FRONT_CSS + BOOK_CSS), encoding="utf-8")
    folios = []
    for i, p in enumerate(pages):
        if p["type"] in ("cover", "verso", "divider"):
            folios.append(None)
            continue
        run = {"about": "About this book", "contents": "Contents"}.get(p["type"], p.get("run", ""))
        if p["type"] == "item":
            run = f"{p['run']} · {p['item']['title']}" if p["item"]["kind"] != "md" else p["run"] + " · " + p["item"]["title"]
        folios.append({"num": i + 1, "run": run, "right": (i % 2 == 0)})
    oh = WORK / "html" / "folio.html"
    oh.write_text(folio_html(folios), encoding="utf-8")
    print_jobs([{"html": str(fh), "pdf": str(WORK / "pdf/front.pdf")},
                {"html": str(dh), "pdf": str(WORK / "pdf/dividers.pdf")},
                {"html": str(nh), "pdf": str(WORK / "pdf/notes.pdf")},
                {"html": str(ch), "pdf": str(WORK / "pdf/contents.pdf")},
                {"html": str(oh), "pdf": str(WORK / "pdf/folio.pdf")}])

    # assemble
    rd = {}

    def reader(p):
        p = str(p)
        if p not in rd:
            rd[p] = pypdf.PdfReader(p)
        return rd[p]
    front, dvd, notes = reader(WORK / "pdf/front.pdf"), reader(WORK / "pdf/dividers.pdf"), reader(WORK / "pdf/notes.pdf")
    cont, folio = reader(WORK / "pdf/contents.pdf"), reader(WORK / "pdf/folio.pdf")
    assert len(folio.pages) == total, (len(folio.pages), total)
    w = pypdf.PdfWriter()
    part_i = -1
    scales = []
    for i, p in enumerate(pages):
        t = p["type"]
        if t == "cover":
            pg = front.pages[0]
        elif t == "verso":
            pg = front.pages[1]
        elif t == "about":
            pg = front.pages[2]
        elif t == "contents":
            pg = cont.pages[p["i"]]
        elif t == "divider":
            part_i += 1
            pg = dvd.pages[part_i]
        elif t == "notes":
            pg = PageObject.create_blank_page(width=A4W, height=A4H)
            pg.merge_page(notes.pages[0])
        else:
            it = p["item"]
            src = reader(it["pdf"]).pages[p["k"]]
            if it["kind"] == "pdf":
                pg, s = place(src)
                scales.append(s)
            else:
                pg = src
        w.add_page(pg)
        w.pages[-1].merge_page(folio.pages[i])
        w.pages[-1].compress_content_streams(level=9)

    # bookmarks
    w.add_outline_item("Cover", 0, fit=Fit.fit())
    w.add_outline_item("About this book", 2, fit=Fit.fit())
    w.add_outline_item("Contents", 3, fit=Fit.fit())
    for pnum, ptitle, _, items in BOOK:
        top = w.add_outline_item(f"Part {pnum} · {ptitle}" if pnum != "A" else "Appendices", items[0]["start"] - 2,
                                 fit=Fit.fit())
        for it in items:
            o = w.add_outline_item(it["title"], it["start"] - 1, parent=top, fit=Fit.fit())
            for st, sp in it.get("sections", []):
                w.add_outline_item(st, it["start"] - 1 + sp, parent=o, fit=Fit.fit())
    w.page_mode = "/UseOutlines"
    w.add_metadata({"/Title": f"Canopus working book, {EDITION}", "/Author": "Canopus project",
                    "/Subject": "Technical designs and documents", "/Creator": "tools/book/build_book.py"})
    w.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "wb") as f:
        w.write(f)
    print(f"wrote {OUT.relative_to(ROOT)}: {total} pages, {OUT.stat().st_size / 1e6:.1f} MB; "
          f"sheets reduced to {min(scales) * 100:.0f}-{max(scales) * 100:.0f} %")
    (WORK / "layout.json").write_text(json.dumps(
        [{"page": it["start"], "pages": it["n"], "title": it["title"], "part": pn}
         for pn, _, _, its in BOOK for it in its], indent=1))


if __name__ == "__main__":
    main()
