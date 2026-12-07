"""Canopus - Phase 8, deliverable 10: the print files for the box.

  artwork/box-dieline.pdf   1:1 dieline and one-colour artwork for the RAJA-size RSC box (FEFCO 0201, 450 x 350 x 350
                            inside): for a corrugator's flexo quote at 500+ heads. Ink: one colour, #2B2E33 (Turned
                            gunmetal, D118) on brown kraft. Red lines = cut, blue dashed = crease (not printed).
  artwork/box-panel-label.pdf  the same front panel as a 100 x 150 mm thermal label, for the plain box at 100 heads
  artwork/box-preview.png   a flat preview
  quick-start-card.pdf      A6 (105 x 148 mm), two sides, 3 mm bleed: for Onlineprinters' A6 postcard (4/4, 300 gsm)
  label/box-label-<serial>.pdf  the box label, 100 x 150 mm (thermal, 203 dpi class): serial, pack serial, QR,
                            contents, weight, size; label/box-label-template.pdf is a sample
The box sizes, weight and contents come from packaging.json (tools/production/box_and_foam.py).
Look: Canopus "Turned" (D118, tools/style/turned.py): Instrument Sans (embedded), the wordmark in sentence case,
gunmetal and one anodised violet, lathe-facing rings only on the box panels and the card cover. Labels stay black
on white (D112: Brother TZe-261 class tape / thermal), only type and layout follow Turned.

usage: python3 tools/production/box_print.py [SERIAL ...]
"""
import json
import os
import re
import sys

from reportlab.graphics import renderPDF
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import HexColor, white
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "hardware", "production", "packaging")
GUIDE_URL = "https://github.com/bmonte777/start-tracker-project/blob/main/docs/09-user-guide.md"   # until the domain is chosen
sys.path.insert(0, os.path.join(ROOT, "tools", "style"))
import turned as T  # noqa: E402

# Turned (D118) colours. GUN is the one flexo ink on the box; VIOLET and the light tones are for the 4/4 card only.
GUN, VIOLET, INK, KRAFT = HexColor(T.DAY["gunmetal"]), HexColor(T.DAY["accent"]), HexColor(T.DAY["ink"]), HexColor("#C9A97A")
VIOLET_ON_DARK, PLATE_INK, PLATE_MUTED = HexColor(T.DARK["accent"]), HexColor(T.DAY["panel"]), HexColor("#C3C7CC")
MUTED, BLACK = HexColor(T.DAY["muted"]), HexColor("#000000")
CUT, CREASE = HexColor("#D0021B"), HexColor("#1F6FD1")

_F = os.path.join(ROOT, "docs", "style", "turned", "fonts")
pdfmetrics.registerFont(TTFont("Sans", os.path.join(_F, "instrument-sans-latin-400-normal.ttf")))
pdfmetrics.registerFont(TTFont("SansM", os.path.join(_F, "instrument-sans-latin-500-normal.ttf")))
pdfmetrics.registerFont(TTFont("SansB", os.path.join(_F, "instrument-sans-latin-600-normal.ttf")))
pdfmetrics.registerFont(TTFont("Mono", os.path.join(_F, "jetbrains-mono-latin-400-normal.ttf")))

SERIAL_RE = re.compile(r"^CAN-(P2|\d{4})-\d{4}$")


def pk():
    return json.load(open(os.path.join(OUT, "packaging.json")))


def wordmark(c, x, y, size, color=GUN, centre=True):
    """The Canopus wordmark (Turned, D118): Instrument Sans SemiBold, sentence case, tracking -0.03 em."""
    c.setFillColor(color)
    c.setFont("SansB", size)
    cs = -0.03 * size
    w = c.stringWidth("Canopus", "SansB", size) + cs * 6
    c.drawString(x - w / 2 if centre else x, y, "Canopus", charSpace=cs)
    return w


def rings(c, cx, cy, r_max, step, color, clip=None, width=0.6, alpha=True, boss=None, boss_r=0):
    """Lathe-facing rings (the only Turned ornament): concentric circles, alternating weight (alpha on the card,
    line width on one-colour flexo), optional solid boss. clip = (x, y, w, h) keeps them inside a panel."""
    c.saveState()
    if clip:
        p = c.beginPath()
        p.rect(*clip)
        c.clipPath(p, stroke=0, fill=0)
    c.setStrokeColor(color)
    r, i = step + 3 * step / 5, 0
    while r < r_max:
        if alpha:
            c.setStrokeAlpha(0.30 if i % 2 else 0.16)
            c.setLineWidth(width)
        else:
            c.setLineWidth(width * (1.6 if i % 2 else 1.0))
        c.circle(cx, cy, r, stroke=1, fill=0)
        r += step
        i += 1
    if boss:
        c.setStrokeAlpha(1)
        c.setFillColor(boss)
        c.circle(cx, cy, boss_r, stroke=0, fill=1)
    c.restoreState()


def qr(c, data, x, y, size, color=GUN):
    w = QrCodeWidget(data, barLevel="M")
    b = w.getBounds()
    bw, bh = b[2] - b[0], b[3] - b[1]
    w.barFillColor = color
    d = Drawing(size, size, transform=[size / bw, 0, 0, size / bh, 0, 0])
    d.add(w)
    from reportlab.graphics import shapes
    old = shapes.STATE_DEFAULTS["fontName"]
    shapes.STATE_DEFAULTS["fontName"] = "Sans"     # no stray, unembedded Times-Roman reference in the print PDF
    try:
        renderPDF.draw(d, c, x, y)
    finally:
        shapes.STATE_DEFAULTS["fontName"] = old


def arrows_up(c, x, y, h, color=GUN):
    """ISO 780 'this way up': two arrows over a bar."""
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(h * 0.07)
    for dx in (-h * 0.22, h * 0.22):
        c.line(x + dx, y + h * 0.12, x + dx, y + h * 0.72)
        p = c.beginPath()
        p.moveTo(x + dx - h * 0.13, y + h * 0.66)
        p.lineTo(x + dx + h * 0.13, y + h * 0.66)
        p.lineTo(x + dx, y + h * 0.92)
        p.close()
        c.drawPath(p, stroke=0, fill=1)
    c.line(x - h * 0.4, y + h * 0.04, x + h * 0.4, y + h * 0.04)


def glass(c, x, y, h, color=GUN):
    """ISO 780 'fragile': a stemmed glass."""
    c.setStrokeColor(color)
    c.setFillColor(color)
    p = c.beginPath()
    p.moveTo(x - h * 0.22, y + h * 0.92)
    p.lineTo(x + h * 0.22, y + h * 0.92)
    p.curveTo(x + h * 0.24, y + h * 0.6, x + h * 0.1, y + h * 0.48, x + h * 0.03, y + h * 0.46)
    p.lineTo(x + h * 0.03, y + h * 0.12)
    p.lineTo(x + h * 0.16, y + h * 0.06)
    p.lineTo(x - h * 0.16, y + h * 0.06)
    p.lineTo(x - h * 0.03, y + h * 0.12)
    p.lineTo(x - h * 0.03, y + h * 0.46)
    p.curveTo(x - h * 0.1, y + h * 0.48, x - h * 0.24, y + h * 0.6, x - h * 0.22, y + h * 0.92)
    p.close()
    c.drawPath(p, stroke=0, fill=1)


def umbrella(c, x, y, h, color=GUN):
    """ISO 780 'keep dry': umbrella with rain."""
    c.setStrokeColor(color)
    c.setFillColor(color)
    p = c.beginPath()
    p.moveTo(x - h * 0.36, y + h * 0.55)
    p.curveTo(x - h * 0.34, y + h * 0.82, x + h * 0.34, y + h * 0.82, x + h * 0.36, y + h * 0.55)
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.setLineWidth(h * 0.05)
    c.line(x, y + h * 0.55, x, y + h * 0.12)
    c.arc(x - h * 0.12, y + h * 0.04, x, y + h * 0.18, 180, 180)
    for dx in (-0.3, -0.1, 0.12, 0.32):
        c.line(x + h * dx, y + h * 0.98, x + h * (dx - 0.05), y + h * 0.88)


# ------------------------------------------------------------------------------------------------ dieline
def dieline(path):
    d = pk()
    L, W, H = d["box"]["inner"]
    F = W / 2                           # RSC flaps: half the width
    G = 35.0                            # glue flap
    pw, ph = (G + 2 * (L + W)) * mm, (H + 2 * F) * mm
    m = 20 * mm
    c = canvas.Canvas(path, pagesize=(pw + 2 * m, ph + 2 * m + 30 * mm), initialFontName="Sans")
    c.setTitle("Canopus box dieline and artwork, FEFCO 0201, rev A")
    ox, oy = m, m
    # panel x positions: glue | L (front) | W (right end) | L (back) | W (left end)
    xs = [0, G, G + L, G + L + W, G + 2 * L + W, G + 2 * (L + W)]
    names = ["glue", "front", "end", "back", "end"]
    # background tone of the board for the preview only
    c.setFillColor(HexColor("#F3E9D8"))
    c.rect(ox + G * mm, oy, (2 * (L + W)) * mm, ph, stroke=0, fill=1)
    # cut lines
    c.setStrokeColor(CUT)
    c.setLineWidth(0.8)
    c.rect(ox + G * mm, oy, 2 * (L + W) * mm, ph, stroke=1, fill=0)
    for x in xs[2:5]:                    # flap slots (cut through the flaps, 6 mm wide)
        for y0, y1 in ((0, F), (F + H, 2 * F + H)):
            c.line(ox + (x - 3) * mm, oy + y0 * mm, ox + (x - 3) * mm, oy + y1 * mm)
            c.line(ox + (x + 3) * mm, oy + y0 * mm, ox + (x + 3) * mm, oy + y1 * mm)
    p = c.beginPath()                    # glue flap, tapered
    p.moveTo(ox + G * mm, oy + F * mm)
    p.lineTo(ox, oy + (F + 10) * mm)
    p.lineTo(ox, oy + (F + H - 10) * mm)
    p.lineTo(ox + G * mm, oy + (F + H) * mm)
    c.drawPath(p, stroke=1, fill=0)
    # creases
    c.setStrokeColor(CREASE)
    c.setDash(6, 4)
    c.line(ox + G * mm, oy + F * mm, ox + xs[5] * mm, oy + F * mm)
    c.line(ox + G * mm, oy + (F + H) * mm, ox + xs[5] * mm, oy + (F + H) * mm)
    for x in xs[1:5]:
        c.line(ox + x * mm, oy + F * mm, ox + x * mm, oy + (F + H) * mm)
    c.setDash()
    # artwork, one colour
    for i, (x0, x1) in enumerate(zip(xs[1:5], xs[2:6])):
        cx = ox + (x0 + x1) / 2 * mm
        cy = oy + (F + H / 2) * mm
        kind = names[i + 1]
        if kind in ("front", "back"):
            # lathe rings from the lower right corner, clear of the text, the symbols and the label area
            rings(c, ox + x1 * mm, oy + F * mm, 125 * mm, 7 * mm, GUN, clip=(ox + x0 * mm, oy + F * mm, (x1 - x0) * mm, H * mm),
                  width=0.75, alpha=False, boss=GUN, boss_r=16 * mm)
            wordmark(c, cx, cy + 20 * mm, 34 * mm)
            c.setFont("SansM", 9 * mm)
            c.setFillColor(GUN)
            c.drawCentredString(cx, cy - 12 * mm, "Motorised three-axis astro head")
            c.setFont("Sans", 6 * mm)
            c.drawCentredString(cx, cy - 26 * mm, "Track, frame and shoot the night sky")
            arrows_up(c, ox + (x1 - 40) * mm, oy + (F + H - 60) * mm, 40 * mm)
            glass(c, ox + (x1 - 90) * mm, oy + (F + H - 60) * mm, 40 * mm)
            umbrella(c, ox + (x1 - 140) * mm, oy + (F + H - 60) * mm, 40 * mm)
            if kind == "front":
                c.setStrokeColor(GUN)
                c.setLineWidth(0.6)
                c.setDash(3, 3)
                c.rect(ox + (x0 + 25) * mm, oy + (F + 25) * mm, 150 * mm, 100 * mm, stroke=1, fill=0)
                c.setDash()
                c.setFont("Sans", 4 * mm)
                c.drawString(ox + (x0 + 30) * mm, oy + (F + 30) * mm, "box label 150 x 100 mm here (not printed)")
        else:
            c.setFillColor(GUN)
            wordmark(c, cx, oy + (F + H - 70) * mm, 20 * mm)
            c.setFont("SansB", 7 * mm)
            c.drawCentredString(cx, oy + (F + H - 105) * mm, "In the box")
            c.setFont("Sans", 5.5 * mm)
            rows = ["Canopus head with Arca-Swiss clamp", "Battery pack, 2S2P 21700 (in the head)", "Removable latitude wedge",
                    "Hex keys 2, 2.5 and 3 mm", "USB-C cable, shutter cable", "Quick-start card"]
            for k, r in enumerate(rows):
                c.drawCentredString(cx, oy + (F + H - 125 - 11 * k) * mm, r)
            arrows_up(c, cx, oy + (F + 30) * mm, 40 * mm)
            c.setFont("Sans", 4.5 * mm)
            c.drawCentredString(cx, oy + (F + 18) * mm, f"Gross {d['gross_kg']:.1f} kg")
    # title block
    c.setFillColor(INK)
    c.setFont("Sans", 4 * mm)
    c.drawString(m, oy + ph + 18 * mm, f"Canopus shipping box, FEFCO 0201, inside {L:.0f} x {W:.0f} x {H:.0f} mm, double wall BC, "
                                      "brown kraft. Print: one colour #2B2E33 (gunmetal), flexo, 1:1. Rev A, 7 Dec 2026; Turned look (D118).")
    c.drawString(m, oy + ph + 11 * mm, "Red = cut. Blue dashed = crease. Neither is printed. Panels: glue flap | front | end | back | end. "
                                      "Flaps half the width. The corrugator adjusts the panel sizes to its board caliper.")
    c.showPage()
    c.save()


def panel_label(path):
    """Front-panel identity on a 100 x 150 mm thermal label (black only), for plain boxes at 100 heads."""
    w, h = 150 * mm, 100 * mm
    c = canvas.Canvas(path, pagesize=(w, h), initialFontName="Sans")
    c.setTitle("Canopus box panel label")
    rings(c, 0, 0, 44 * mm, 3.2 * mm, BLACK, clip=(0, 0, w, h), width=0.6, alpha=False, boss=BLACK, boss_r=7 * mm)
    wordmark(c, w / 2, h * 0.55, 17 * mm, color=BLACK)
    c.setFont("SansM", 4.6 * mm)
    c.setFillColor(BLACK)
    c.drawCentredString(w / 2, h * 0.35, "Motorised three-axis astro head")
    c.setFont("Sans", 3.2 * mm)
    c.drawCentredString(w / 2, h * 0.24, "Track, frame and shoot the night sky")
    arrows_up(c, w - 18 * mm, 6 * mm, 16 * mm, BLACK)
    glass(c, w - 40 * mm, 6 * mm, 16 * mm, BLACK)
    umbrella(c, w - 62 * mm, 6 * mm, 16 * mm, BLACK)
    c.showPage()
    c.save()


# ------------------------------------------------------------------------------------------------ quick-start card
def card(path):
    bleed = 3 * mm
    W, H = 105 * mm, 148 * mm
    c = canvas.Canvas(path, pagesize=(W + 2 * bleed, H + 2 * bleed), initialFontName="Sans")
    c.setTitle("Canopus quick-start card")
    c.setAuthor("Canopus")
    b = bleed

    def head(txt, y):
        c.setFont("SansB", 8.4)
        c.setFillColor(INK)
        c.drawString(b + 8 * mm, y, txt)

    def para(lines, y, size=7.0, lead=9.2, x=None, font="Sans", color=INK):
        c.setFont(font, size)
        c.setFillColor(color)
        for ln in lines:
            c.drawString(x if x is not None else b + 8 * mm, y, ln)
            y -= lead
        return y

    # side 1 (cover): gunmetal, lathe rings top right, the wordmark and six steps
    c.setFillColor(GUN)
    c.rect(0, 0, W + 2 * b, H + 2 * b, stroke=0, fill=1)
    rings(c, b + W, b + H, 46 * mm, 2.2 * mm, PLATE_INK, width=0.45, boss=VIOLET, boss_r=7 * mm)
    wordmark(c, b + 8 * mm, b + H - 24 * mm, 11 * mm, color=PLATE_INK, centre=False)
    c.setFont("SansM", 9)
    c.setFillColor(VIOLET_ON_DARK)
    c.drawString(b + 8.4 * mm, b + H - 32 * mm, "Quick start")
    steps = [
        ("Charge", ["USB-C PD charger on port A (up to 45 W).", "The screen's top line shows the charge."]),
        ("Mount", ["Level the tripod; screw the head on its 3/8\"-16", "socket. For long lenses, fit the wedge first."]),
        ("Load", ["Camera on the Arca-Swiss clamp; balance it.", "Button 4 on page 4 picks the payload type."]),
        ("Connect", ["Join Wi-Fi Canopus-XXXX (button 3 to page 3", "for its name and password); open the app."]),
        ("Locate", ["Outdoors the head finds its place and time", "itself (page 2 shows PPS). Indoors: Send my", "location and Send my time in Connect."]),
        ("Point and track", ["Add two or three sync points, then go-to.", "Button 4 on page 1 starts or stops tracking."]),
    ]
    y = b + H - 46 * mm
    for i, (t, ls) in enumerate(steps, 1):
        c.setFillColor(VIOLET)
        c.circle(b + 11 * mm, y + 1.2 * mm, 2.6 * mm, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("SansB", 7.5)
        c.drawCentredString(b + 11 * mm, y + 0.2 * mm, str(i))
        c.setFillColor(PLATE_INK)
        c.setFont("SansB", 7.8)
        c.drawString(b + 16 * mm, y, t)
        y = para(ls, y - 9.6, size=7.0, lead=8.8, x=b + 16 * mm, color=PLATE_MUTED) - 7.0
    c.setFont("Sans", 6.0)
    c.setFillColor(PLATE_MUTED)
    c.drawCentredString(b + W / 2, b + 7 * mm, "Night mode: hold button 1 for 3 s (red only, dim).")
    c.showPage()

    # side 2: white, buttons, light, ports, low battery, the guide
    c.setFillColor(white)
    c.rect(0, 0, W + 2 * b, H + 2 * b, stroke=0, fill=1)
    c.setFillColor(GUN)
    c.rect(0, b + H - 14 * mm, W + 2 * b, 14 * mm + b, stroke=0, fill=1)
    wordmark(c, b + 8 * mm, b + H - 9.5 * mm, 5.5 * mm, color=PLATE_INK, centre=False)
    c.setFont("SansM", 6.5)
    c.setFillColor(VIOLET_ON_DARK)
    c.drawRightString(b + W - 8 * mm, b + H - 9.0 * mm, "the head at a glance")
    y = b + H - 22 * mm
    head("Screen pages (buttons 2 and 3)", y)
    y = para(["1 Sky: RA/Dec, az/alt. Button 4: track / stop.", "2 Axes: roll, motor volts, GNSS. Button 4: park.",
              "3 Network: Wi-Fi name, password, IP, BLE code.", "4 Payload: type P1-P5, wedge. Button 4: next type."], y - 10)
    y -= 3
    head("Status light", y)
    y = para(["Green blinking: tracking.   Blue: slewing.", "Red steady: a fault (read the screen).   Off: idle."], y - 10)
    y -= 3
    head("Ports", y)
    y = para(["A: charge and USB updates, 5-20 V, up to 45 W.", "B: powers your camera, 5 or 9 V at 3 A."], y - 10)
    y -= 3
    head("Battery", y)
    y = para(["Charges 0-50 °C (slowly below 10 °C). At 5 % the head", "finishes the exposure, sets roll to 0° and parks.",
              "Press the pack's button: four lights show the charge."], y - 10)
    y -= 3
    head("Stop everything", y)
    y = para(["Tilt the tripod over 3° and every axis stops.", "In the app: Stop, or Park over Bluetooth."], y - 10)
    y -= 3
    head("Wedge (equatorial)", y)
    y = para(["Set your latitude on the wedge, aim the azimuth", "axis at the pole: it then tracks on one axis."], y - 10)
    qr(c, GUIDE_URL, b + W - 33 * mm, b + 8 * mm, 25 * mm)
    c.setFont("SansB", 7.4)
    c.setFillColor(VIOLET)
    c.drawString(b + 8 * mm, b + 26 * mm, "The full user guide")
    para(["Scan the code. Set-up, the wedge, polar", "alignment, balance, camera control, every", "fault and what to do."],
         b + 26 * mm - 9.5, size=6.5, lead=8.0)
    c.setFont("Sans", 5.2)
    c.setFillColor(MUTED)
    c.drawString(b + 8 * mm, b + 5 * mm, "Canopus quick-start card, rev A, Dec 2026")
    c.showPage()
    c.save()


# ------------------------------------------------------------------------------------------------ box label
def box_label(serial, path, packed=None):
    """100 x 150 mm, portrait, black only (thermal)."""
    d = pk()
    serial = serial.upper()
    assert SERIAL_RE.match(serial), serial
    pack = "CANPK-" + serial[4:]
    w, h = 100 * mm, 150 * mm
    c = canvas.Canvas(path, pagesize=(w, h), initialFontName="Sans")
    c.setTitle(f"Canopus box label {serial}")
    wordmark(c, 6 * mm, h - 17 * mm, 10 * mm, color=BLACK, centre=False)
    c.setStrokeColor(BLACK)
    c.setLineWidth(0.8)
    c.line(5 * mm, h - 22 * mm, w - 5 * mm, h - 22 * mm)
    c.setFillColor(BLACK)
    c.setFont("SansM", 7)
    c.drawString(6 * mm, h - 28 * mm, "Motorised three-axis astro head")
    qr(c, serial, w - 36 * mm, h - 66 * mm, 31 * mm, color=BLACK)
    c.setFont("Sans", 6.5)
    c.drawString(6 * mm, h - 36 * mm, "Serial")
    c.setFont("SansB", 13)
    c.drawString(6 * mm, h - 42 * mm, serial)
    c.setFont("Sans", 6.5)
    c.drawString(6 * mm, h - 50 * mm, "Battery pack")
    c.setFont("Mono", 9)
    c.drawString(6 * mm, h - 55 * mm, pack)
    c.setFont("Sans", 6.5)
    c.drawString(6 * mm, h - 63 * mm, "Packed")
    c.setFont("Mono", 9)
    c.drawString(6 * mm, h - 68 * mm, packed or "____-__-__")
    c.line(5 * mm, h - 73 * mm, w - 5 * mm, h - 73 * mm)
    c.setFont("SansB", 8)
    c.drawString(6 * mm, h - 80 * mm, "Contents")
    c.setFont("Sans", 7)
    rows = ["1  Canopus head, pack inside", "1  Latitude wedge", "1  Accessory bag: hex keys 2 / 2.5 / 3 mm,",
            "    USB-C cable, shutter cable", "1  Quick-start card"]
    y = h - 86 * mm
    for r in rows:
        c.drawString(6 * mm, y, r)
        y -= 4.0 * mm
    c.line(5 * mm, y + 1 * mm, w - 5 * mm, y + 1 * mm)
    o = d["box"]["outer_mm"]
    c.setFont("Sans", 7)
    c.drawString(6 * mm, y - 5 * mm, f"Gross {d['gross_kg']:.1f} kg")
    c.drawString(6 * mm, y - 10 * mm, f"Box {o[0]:.0f} x {o[1]:.0f} x {o[2]:.0f} mm")
    arrows_up(c, w - 18 * mm, 6 * mm, 18 * mm, BLACK)
    glass(c, w - 42 * mm, 6 * mm, 18 * mm, BLACK)
    c.setFont("Sans", 5)
    c.drawString(6 * mm, 6 * mm, "Canopus box label rev A")
    c.showPage()
    c.save()


def preview_png(pdf, png, scale=0.25):
    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(pdf)
    img = doc[0].render(scale=scale).to_pil()
    img.save(png)


def main():
    os.makedirs(os.path.join(OUT, "artwork"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "label"), exist_ok=True)
    dieline(os.path.join(OUT, "artwork", "box-dieline.pdf"))
    preview_png(os.path.join(OUT, "artwork", "box-dieline.pdf"), os.path.join(OUT, "artwork", "box-preview.png"), 0.18)
    panel_label(os.path.join(OUT, "artwork", "box-panel-label.pdf"))
    card(os.path.join(OUT, "quick-start-card.pdf"))
    preview_png(os.path.join(OUT, "quick-start-card.pdf"), os.path.join(OUT, "img", "card-side1.png"), 2.0)
    box_label("CAN-P2-0001", os.path.join(OUT, "label", "box-label-template.pdf"), packed="2027-__-__")
    preview_png(os.path.join(OUT, "label", "box-label-template.pdf"), os.path.join(OUT, "img", "box-label.png"), 2.0)
    for s in sys.argv[1:]:
        box_label(s, os.path.join(OUT, "label", f"box-label-{s.upper()}.pdf"))
    print("box print files written")


if __name__ == "__main__":
    main()
