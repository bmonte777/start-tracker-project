#!/usr/bin/env python3
"""Canopus style guide: writes docs/guides/canopus-style-guide.html (Day/Night toggle).
The PDF is printed from it by tools/guides/style_guide_pdf.mjs.

Every value here was read from the source files named next to it (7 Dec 2026). If a source changes, change it here.
"""
import html, os, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/guides/canopus-style-guide.html"


def lum(hexc):
    h = hexc.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def sw(rows, bg=None):
    """rows: (token, hex, use). Optional bg for the contrast column."""
    out = ['<table class="sw"><tr><th></th><th>Token</th><th>Hex</th><th>Use</th>'
           + ('<th>Contrast on bg</th>' if bg else '') + '</tr>']
    for tok, hx, use in rows:
        c = f'<td class="num">{contrast(hx, bg):.1f} : 1</td>' if bg else ''
        out.append(f'<tr><td><span class="chip" style="background:{hx}"></span></td><td><code>{tok}</code></td>'
                   f'<td><code>{hx.upper()}</code></td><td>{use}</td>{c}</tr>')
    return "\n".join(out) + "</table>"


def fig(src, cap, w="100%"):
    return f'<figure><img src="{src}" style="width:{w}" alt="{html.escape(cap)}"><figcaption>{cap}</figcaption></figure>'


# ---------- inventory of every graphic ----------
SOURCES = [
    (r"^02-", "Phase 2 engineering spec", "Made in the claude.ai Project; no generator in the repo"),
    (r"^03-", "Phase 3 CAD renders", "hardware/cad/build_all.py → stcad/render.py, scenes.py"),
    (r"^04-.*\.svg$|^04-(block-diagram|power-tree)", "Phase 4 electronics diagrams", "hardware/electronics/tools/diagrams.py (Graphviz)"),
    (r"^04-", "Phase 4 board views", "KiCad plots, Phase 4 electronics build workflow"),
    (r"^05-", "Phase 5 firmware diagrams", "firmware/tools/diagrams.py (Graphviz)"),
    (r"^06-screens/", "Phase 6 app screenshots", "app/tools/screenshots.mjs (Playwright, simulator)"),
    (r"^06-", "Phase 6 app diagrams", "app/tools/diagrams.py (Graphviz)"),
    (r"^08-alt-seal", "Phase 8 altitude seal", "tools/production/alt_seal_figure.py"),
    (r"^08-line-balance", "Phase 8 assembly line", "tools/production/assembly_line.py (matplotlib)"),
    (r"^08-st315", "Phase 8 bezel", "tools/production/bezel_prod.py"),
    (r"^08-st501", "Phase 8 ST-501 rev B", "tools/production/st501_prod_figure.py"),
    (r"^08-usbc", "Phase 8 sealed USB-C", "tools/production/usbc_fit.py"),
    (r"^09-", "Phase 9a user guide", "Made in the claude.ai Project; no generator in the repo"),
]


def inventory():
    img = ROOT / "docs/img"
    files = sorted(str(p.relative_to(img)) for p in img.rglob("*") if p.is_file() and p.suffix in (".png", ".svg", ".html"))
    groups = {}
    for f in files:
        for pat, name, src in SOURCES:
            if re.search(pat, f):
                groups.setdefault((name, src), []).append(f)
                break
        else:
            groups.setdefault(("Other", "—"), []).append(f)
    rows = []
    for (name, src), fs in groups.items():
        if name.startswith("Phase 6 app screenshots"):
            shown = f"{len(fs)} files: 17 screens × Day / Night / Red × desktop / phone, plus factory pages"
        else:
            shown = ", ".join(f"<code>{os.path.basename(x)}</code>" for x in fs)
        rows.append(f"<tr><td>{name}</td><td>{shown}</td><td><code>{src}</code></td></tr>")
    other = []
    for d, name, src in [("docs/website/img", "Website images (D101 crops of the CAD renders)", "docs/website/tools"),
                         ("hardware/production/packaging", "Packaging artwork, quick-start card, foam", "tools/production/box_and_foam.py, box_print.py"),
                         ("hardware/production/drawings", "Production drawings (ST-315 rev D …)", "tools/production/bezel_prod.py"),
                         ("hardware/drawings", "A4 part drawings", "hardware/cad/stcad/drawings.py")]:
        p = ROOT / d
        if p.exists():
            n = sum(1 for q in p.rglob("*") if q.suffix in (".png", ".svg", ".pdf"))
            other.append(f"<tr><td>{name}</td><td>{n} files in <code>{d}/</code></td><td><code>{src}</code></td></tr>")
    return len(files), "\n".join(rows + other)


N_IMG, INV = inventory()

CSS = """
:root{--bg:#FFFFFF;--ink:#16181C;--soft:#5A606B;--line:#D5D2CA;--acc:#B5701A;--panel:#F6F4EF;--plate:#F1EEE7}
html[data-theme=night]{--bg:#000;--ink:#FF3B30;--soft:#FF3B30;--line:#5A120D;--acc:#FF3B30;--panel:#0D0201;--plate:#000}
html[data-theme=night] img{filter:grayscale(1) invert(1) brightness(.85) url(#nightred)}
html[data-theme=night] .chip{filter:grayscale(1) url(#nightred)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,-apple-system,'Segoe UI',sans-serif}
main{max-width:860px;margin:0 auto;padding:24px 28px 60px}
h1,h2,h3{font-family:'Iowan Old Style',Georgia,serif;font-weight:600;line-height:1.15}
h1{font-size:40px;margin:.2em 0 .1em}
h2{font-size:26px;margin:1.6em 0 .4em;padding-top:.4em;border-top:2px solid var(--acc);break-before:page}
h2.first{break-before:auto}
h3{font-size:18px;margin:1.3em 0 .3em}
p,li{max-width:72ch}
code{font-family:ui-monospace,Consolas,monospace;font-size:.88em}
table{border-collapse:collapse;width:100%;margin:.6em 0 1em;font-size:13.5px;break-inside:auto}
th,td{border-bottom:1px solid var(--line);padding:5px 7px;text-align:left;vertical-align:top}
th{font-weight:600;color:var(--soft)}
tr{break-inside:avoid}
.num{font-variant-numeric:tabular-nums;white-space:nowrap}
.chip{display:inline-block;width:30px;height:22px;border-radius:4px;border:1px solid var(--line)}
figure{margin:1em 0;break-inside:avoid}
figure img{display:block;border:1px solid var(--line);border-radius:6px;background:var(--plate)}
figcaption{font-size:12.5px;color:var(--soft);margin-top:4px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.three{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px}
.note{background:var(--panel);border-left:4px solid var(--acc);padding:8px 12px;border-radius:4px;margin:1em 0}
.cover{min-height:92vh;display:flex;flex-direction:column;justify-content:center}
.cover .sub{font-size:19px;color:var(--soft)}
.toggle{position:fixed;top:12px;right:14px;z-index:9;background:var(--panel);color:var(--ink);border:1px solid var(--line);
  border-radius:20px;padding:6px 14px;font:inherit;cursor:pointer}
.spec{font-family:'Iowan Old Style',Georgia,serif}
.demo-site{background:#0B1020;color:#EDE6D8;padding:18px 20px;border-radius:8px}
.demo-site h4{font-family:'Iowan Old Style',Georgia,serif;font-size:26px;margin:0 0 4px;font-weight:600}
.demo-site .a{color:#E8A23A}
.demo-site .btn{display:inline-block;background:#E8A23A;color:#0B1020;padding:6px 14px;border-radius:6px;font-weight:600;margin-top:8px}
.demo-app{background:linear-gradient(#0f1a2e,#2b4366 70%,#6d84a6);color:#f1f4f9;padding:18px;border-radius:8px;font-family:Inter,system-ui,sans-serif}
.demo-app .glass{background:rgba(26,36,54,.66);border:1px solid rgba(255,255,255,.10);border-radius:22px;padding:14px 16px}
.demo-app .n{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:26px}
.demo-app .acc{color:#ffb43d}
.demo-red{background:#000;color:#FF3B30;padding:14px 18px;border-radius:8px;border:1px solid #5A120D}
html[data-theme=night] .demo-site,html[data-theme=night] .demo-app{filter:grayscale(1) url(#nightred)}
@media print{.toggle{display:none}main{max-width:none;padding:0}h2{break-before:page}}
@page{size:A4;margin:16mm 15mm 18mm}
"""

JS = """
(function(){var k='canopus-style-theme',r=document.documentElement;
function set(t){r.setAttribute('data-theme',t);try{localStorage.setItem(k,t)}catch(e){}
document.getElementById('tg').textContent=t==='night'?'Day':'Night'}
var q=/[?&]theme=(day|night)/.exec(location.search),t=q?q[1]:null;
try{t=t||localStorage.getItem(k)}catch(e){}
set(t==='night'?'night':'day');
document.getElementById('tg').onclick=function(){set(r.getAttribute('data-theme')==='night'?'day':'night')}})();
"""

I = "../img/"

BODY = f"""
<button class="toggle" id="tg" aria-label="Switch Day / Night">Night</button>
<svg width="0" height="0" style="position:absolute"><filter id="nightred" color-interpolation-filters="sRGB">
<feColorMatrix type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0"/></filter></svg>
<main>

<section class="cover">
<p class="sub">Canopus · open, user-repairable 3-axis astro head</p>
<h1>Style guide</h1>
<p class="sub">Colours, type, layout and graphics for the website, the apps, the guides and every figure in the project</p>
<p>Edition 1 · 7 December 2026 · covers the repository as of Phase 8 (sixth Claude Code session)</p>
<p style="margin-top:2em">Authority: decisions D7 (night mode), D12 (reuse of the Benro-Polaris-Controller look), D100–D103 (the Canopus name) and D101 (website look). Where this guide and the decisions log differ, the log wins.</p>
</section>

<h2 class="first">1. The four looks at a glance</h2>
<p>The project uses four visual systems, each tuned to where it is seen. They share one rule: <b>every screen has a night mode that is red <code>#FF3B30</code> on black and nothing else</b> (D7), so a dark-adapted eye is never spoiled.</p>
<table><tr><th>Look</th><th>Where</th><th>Mood</th><th>Source of truth</th></tr>
<tr><td><b>Night observatory</b></td><td>Website design study</td><td>Deep navy, warm white, one amber accent, serif headings</td><td>D101; <code>docs/website/</code></td></tr>
<tr><td><b>Blue Hour</b></td><td>Android and Windows apps, station app, simulator UI</td><td>Dusk sky, mountains, frosted glass, amber</td><td>D12; <code>app/ui/ui.css</code>, <code>st.css</code>, <code>theme.js</code></td></tr>
<tr><td><b>Workshop</b></td><td>Build guide, bring-up companion, bench logger, this guide</td><td>Plain, legible, print-first; condensed headings</td><td><code>docs/guides/*.html</code></td></tr>
<tr><td><b>Engineering figures</b></td><td>Diagrams, CAD renders, charts, drawings</td><td>White background, slate lines, muted fills</td><td>Generators listed in section 9</td></tr></table>

<h3>Night mode, everywhere</h3>
<table><tr><th>Surface</th><th>How night is made</th></tr>
<tr><td>Website, guides, this guide</td><td>Colour tokens swap to red <code>#FF3B30</code> on <code>#000000</code>, lines <code>#5A120D</code>. Images get <code>grayscale(1) invert(1) brightness(.85)</code> then an SVG colour matrix that keeps only the red channel (filter <code>#nightred</code>), so CAD renders become red-on-black.</td></tr>
<tr><td>Apps</td><td>Three modes: Day, Night (default, dark), Red. Red = Night layout with a full-screen layer <code>#B80000</code> in <code>mix-blend-mode: multiply</code>, which also covers the camera live view and pictures. Choice stored under <code>startracker-theme</code>; <code>?theme=day|night|red</code> forces it.</td></tr>
<tr><td>Head OLED and status LED</td><td>Red only at night (D7).</td></tr>
<tr><td>Every HTML page</td><td>Has a Day/Night switch at the top right; the choice is remembered.</td></tr></table>
<div class="demo-red"><b>Night sample</b> — this is the only colour allowed after dark: <code>#FF3B30</code> on black.</div>

<h2>2. Name and wording</h2>
<ul>
<li><b>Canopus</b> (D102) is the only visible product name: app name, window title, installer, OLED splash, Wi-Fi/BLE <code>Canopus-XXXX</code>, <code>canopus.local</code>, LX200 and Alpaca names, update file <code>canopus-update.stfw</code>, simulator <code>Canopus-SIM</code> (D103).</li>
<li>Kept as they are, never shown as a name: app id <code>pt.brunomonte.startracker</code>, API <code>/startracker/v1/…</code>, mDNS service <code>_startracker._tcp</code>, code comments, package names, the bring-up banner, <code>StarTrackerSim.exe</code> (D100, D103).</li>
<li>Set the word in the same type as the text around it; there is no logo yet. Do not use any other brand's logo or photo.</li>
<li>Plain, short English. Metric units with a space (<code>7 kg</code>, <code>21700</code> cells, <code>3 mm</code>). Angles in °, ′, ″ (<code>12° 30′ 15″</code>). Euro amounts as <code>EUR 1,105</code>.</li>
<li>Parts as <code>ST-xxx</code> with revision letter (<code>ST-315 rev D</code>); decisions as <code>D101</code>, questions <code>Q95</code>, RFQs <code>CAN-RFQ-00n</code>; payloads <code>P1–P5</code>; prototypes P0, P1, pilot P2.</li>
<li>Never call anything “working” that has not run on a real head; give test counts as <code>37/37</code>.</li></ul>

<h2>3. Website — “Night observatory” (D101)</h2>
<p>A calm, dark page that looks like an observatory at night: the hardware is lit, everything else steps back. One accent colour only.</p>
<div class="demo-site"><h4>Canopus</h4><div>Three axes. Seven kilograms. <span class="a">Repairable by you.</span></div><span class="btn">See the specs</span></div>
<h3>Colour — Day (the default)</h3>
{sw([("--bg","#0B1020","Page background, near-black navy"),("--panel","#121933","Cards, spec tables"),("--panel2","#18213F","Raised panels, hover"),
     ("--line","#2A3560","Hairlines, table rules"),("--ink","#EDE6D8","Body text, warm white"),("--muted","#B4AE9F","Captions, secondary text"),
     ("--accent","#E8A23A","The one accent: links, buttons, key figures"),("--plate","#F1EEE7","Light plate behind CAD renders")], bg="#0B1020")}
<h3>Colour — Night</h3>
{sw([("--bg","#000000","Background"),("--panel","#000000","Panels"),("--panel2","#0D0201","Raised panels"),("--line","#5A120D","Rules"),
     ("--ink / --muted / --accent","#FF3B30","All text and accents"),("--plate","#000000","Render plate")], bg="#000000")}
<h3>Type</h3>
<table><tr><th>Role</th><th>Family</th><th>Notes</th></tr>
<tr><td>Headings</td><td class="spec">'Iowan Old Style', Georgia, serif</td><td>Serif gives the “observatory” feel; weight 600; tight leading 1.1</td></tr>
<tr><td>Body, UI</td><td>system-ui, -apple-system, 'Segoe UI', sans-serif</td><td>No web-font download</td></tr>
<tr><td>Numbers in specs</td><td>Body family, tabular figures</td><td>Units after a space</td></tr></table>
<h3>Layout and parts</h3>
<ul><li>Three pages: landing <code>index.html</code>, <code>specs.html</code>, <code>support.html</code>; same header, Day/Night switch top right, remembered between pages.</li>
<li>Hero: one large CAD render on dark, the name in serif, one line of promise, one amber button.</li>
<li>Specs: a table against the Polaris class with sources in a footnote; no price until the cost model sets it.</li>
<li>Images: CAD renders only (<code>docs/website/img/</code>: hero, battery, cartridge, eq, nowedge), cropped from <code>docs/img/03-*.png</code>. Real photos replace them after P1.</li>
<li>The design canvas “Canopus — Website design study” holds the editable sources (<code>docs/website/design-canvas/</code>); <code>docs/website/tools/render_dc.mjs</code> turns them into the standalone pages.</li></ul>
{fig("../website/img/hero.png","Website hero image: P1 CAD render on the light plate (Night mode turns it red on black).","70%")}

<h2>4. Apps — “Blue Hour” (D12)</h2>
<p>Reused from the Benro-Polaris-Controller app: slate-blue dusk over layered mountains, frosted-glass panels floating on it, an amber accent. One stylesheet for every screen on Android and Windows (<code>app/ui/ui.css</code>; Canopus additions in <code>st.css</code>).</p>
<div class="demo-app"><div class="glass"><div style="opacity:.7">Tracking · sidereal</div><div class="n">+0.4″ <span class="acc">RMS</span></div></div></div>
<h3>Colour — Night (default, also the base of Red)</h3>
{sw([("--sky1","#0F1A2E","Sky top, page background"),("--sky2","#2B4366","Sky middle"),("--sky3","#6D84A6","Sky horizon"),("--glow","#F2B36B","Horizon glow"),
     ("--m1 / --m2 / --m3","#465A78","Mountain layers (m1; m2 #2E3D55, m3 #1D2738)"),("--fg","#121821","Foreground ridge"),("--water","#26354B","Lake"),
     ("--ink","#F1F4F9","Text"),("--muted","#A6B1C4","Secondary text"),("--faint","#7B879B","Hints"),
     ("--accent","#FFB43D","Primary buttons, active state"),("--on-accent","#1D1406","Text on accent"),
     ("--ok","#5EE6A0","Good"),("--warn","#FFB43D","Warning"),("--bad","#FF7A7A","Fault"),("--well","#05070D","Live view / chart wells")], bg="#0F1A2E")}
<p>Glass: <code>rgba(26,36,54,.66)</code>, strong <code>rgba(44,56,78,.94)</code>, line <code>rgba(255,255,255,.10)</code>, shadow <code>0 18px 50px rgba(5,10,20,.35)</code>, backdrop <code>saturate(150%) blur(20px)</code>. Stars and Milky Way show at night only.</p>
<h3>Colour — Day</h3>
{sw([("--sky1","#5F8FC4","Sky top"),("--sky2","#9CC0E3","Sky middle"),("--sky3","#E3EEF7","Horizon"),("--ink","#14202F","Text"),("--muted","#55657D","Secondary"),
     ("--accent","#F29A00","Accent"),("--ok","#14965F","Good"),("--warn","#C77A00","Warning"),("--bad","#D23C3C","Fault")], bg="#E3EEF7")}
<h3>Colour — Red</h3>
<p>Night tokens, then the whole screen multiplied by <code>#B80000</code>. Never design a separate red palette; the overlay guarantees no green or blue light leaves the screen.</p>
<h3>Type and shape</h3>
<table><tr><th>Token</th><th>Value</th></tr>
<tr><td><code>--font</code></td><td>Inter 400/500/600/700, then system-ui, Segoe UI, Roboto — bundled as WOFF2 in <code>app/ui/fonts/</code> so the app works offline</td></tr>
<tr><td><code>--mono</code></td><td>JetBrains Mono 400/500/700 — every live number (coordinates, RMS, voltages)</td></tr>
<tr><td>Body</td><td>15 px, line-height 1.45, antialiased</td></tr>
<tr><td>Radii</td><td><code>--r</code> 22 px (cards), <code>--r-sm</code> 14 px (tiles), <code>--r-xs</code> 10 px (fields, chips)</td></tr>
<tr><td>Spacing</td><td><code>--gap</code> 18 px; content max 1320 px; page padding 20 px plus safe areas</td></tr></table>
<div class="three">{fig(I+"06-screens/dashboard-day.png","Dashboard, Day")}{fig(I+"06-screens/dashboard-night.png","Dashboard, Night")}{fig(I+"06-screens/dashboard-red.png","Dashboard, Red")}</div>
<p>Screens: connect, dashboard, sky, align, rig, roll, camera, gallery, PEC, night, health, settings, update, plus the station pages (factory test, board test, box label).</p>

<h2>5. Guides — “Workshop”</h2>
<p>For the P0 build guide, the bring-up companion and the bench logger: pages used at the bench, often printed. Light by default, follows the system dark setting, Day/Night switch on top.</p>
<h3>Colour — light</h3>
{sw([("--bg","#E9EAEC","Page"),("--panel","#FFFFFF","Cards, fact boxes"),("--ink","#16181C","Text"),("--soft","#5A606B","Secondary"),("--line","#CDD0D5","Rules"),
     ("--acc","#C9631A","Accent, done steps"),("--accbg","#FBE9DB","Accent background"),("--warn","#A8261B","Warnings"),("--warnbg","#FBE3E0","Warning background"),("--ok","#1F7A3E","Pass")], bg="#FFFFFF")}
<h3>Colour — dark</h3>
{sw([("--bg","#14161A","Page"),("--panel","#1D2026","Cards"),("--ink","#E8E9EC","Text"),("--soft","#A3A9B4","Secondary"),("--line","#333842","Rules"),
     ("--acc","#F08A3C","Accent"),("--warn","#FF7A6B","Warnings"),("--ok","#5FD08A","Pass")], bg="#14161A")}
<p>Night switch: red <code>#FF3B30</code> on black, as everywhere.</p>
<h3>Type and parts</h3>
<ul><li>Body: Barlow, system-ui; 16 px / 1.55. Headings and big numbers: Barlow Condensed, leading 1.05, letter-spacing −0.01 em. Code and readings: ui-monospace, Consolas.</li>
<li>Sticky top bar with step buttons (40 × 40 px, radius 8 px; done = accent fill, white number).</li>
<li>Fact boxes: radius 10 px, big condensed figure over a soft caption. Pictures on a white plate, radius 12 px.</li>
<li>Formal guides and manuals are delivered as formatted PDF (A4, 15–18 mm margins), printed from the HTML.</li></ul>

<h2>6. Diagrams (Graphviz)</h2>
<p>Block diagrams, state machines, flows. Generated, never drawn by hand: <code>firmware/tools/diagrams.py</code>, <code>app/tools/diagrams.py</code>, <code>hardware/electronics/tools/diagrams.py</code>. Each writes an SVG and a PNG with the same name.</p>
<table><tr><th>Element</th><th>Style</th></tr>
<tr><td>Graph</td><td>Helvetica 11 pt, white background, pad 0.2</td></tr>
<tr><td>Node</td><td>Helvetica 10 pt, rounded filled box, fill <code>#F4F6FA</code>, outline <code>#4A5A75</code>; two lines: name, then the detail (pin, current, mode)</td></tr>
<tr><td>Edge</td><td>Helvetica 9 pt, <code>#4A5A75</code>; label = the event or signal</td></tr></table>
{sw([("node fill","#F4F6FA","Default node"),("line","#4A5A75","Outlines, arrows, text"),("blue group","#E3ECF9","Host / app / ESP32 side"),("green group","#E3F3E3","Healthy / running states"),
     ("cream group","#FFF8DC","Waiting, user action"),("peach group","#FBEEE4","Power, battery"),("rose group","#F8DDDD","Fault and stop states"),
     ("blue edge","#2F6DB5","Data path / emphasis"),("copper edge","#B5602F","Power path / emphasis")])}
<div class="two">{fig(I+"05-axis-states.png","Axis states (firmware/tools/diagrams.py)")}{fig(I+"06-connection-states.png","Connection states (app/tools/diagrams.py)")}</div>

<h2>7. CAD renders</h2>
<p>Made by the project's own renderer, <code>hardware/cad/stcad/render.py</code>, from the build123d model in <code>hardware/cad/</code> (built by <code>build_all.py</code>, scenes in <code>scenes.py</code>).</p>
<table><tr><th>Setting</th><th>Value</th></tr>
<tr><td>View</td><td>Azimuth −35°, elevation 22° (three-quarter); front, side, top and exploded views as named</td></tr>
<tr><td>Size</td><td>1600 × 1200 px, 2× supersampled, 6 % margin, white background</td></tr>
<tr><td>Lights</td><td>Key light (0.35, 0.55, 0.75) plus fill (−0.6, −0.2, 0.3), specular 0.25</td></tr>
<tr><td>Sheets</td><td><code>03-renders-sheet.png</code> and <code>03-steps-sheet.png</code> combine views; assembly steps numbered <code>03-step-01 … 10</code></td></tr></table>
<h3>Material colours</h3>
{sw([("aluminium","#B3B5BA","Machined parts, clear anodise (0.70, 0.71, 0.73)"),("steel","#D9D9E0","Pins, bushings, dowels (0.85, 0.85, 0.88)"),
     ("black","#1A1A1A","Black anodise, PA12 prints (0.10, 0.10, 0.10)"),("dark grey","#4D4F57","Motors, reducers (0.30, 0.31, 0.34)"),
     ("PCB green","#1A7333","Boards ST-501, ST-520, ST-602 (0.10, 0.45, 0.20)"),("signal red","#D9331F","Seals, highlight parts (0.85, 0.20, 0.15)"),
     ("amber","#F28C1A","Moving part / attention (0.95, 0.55, 0.10)"),("camera","#38383D","Payload body (0.22, 0.22, 0.24)"),
     ("lens","#DBDEE3","Payload lens (0.86, 0.87, 0.89)"),("limit A / B","#3359BF","Roll-limit ghosts: blue (0.20, 0.35, 0.75) and orange (0.80, 0.40, 0.10)")])}
<div class="two">{fig(I+"03-three-quarter.png","Standard three-quarter view")}{fig(I+"03-exploded.png","Exploded view")}</div>

<h2>8. Charts, board views, figures, screenshots</h2>
<h3>Charts (matplotlib)</h3>
<ul><li>Saved at 170 dpi PNG; white background; no top/right spines.</li>
<li>Title 10 pt, labels 8–9 pt, legend 7 pt below the plot without a frame; value labels inside bars in white.</li>
<li>Series colours, in order: blue <code>#2C6FB0</code>, red <code>#C0392B</code>, green <code>#1E8449</code>, purple <code>#7A1FA2</code>, orange <code>#FF9F1C</code>, grey <code>#9A9AA0</code>. Amber <code>#E8A23A</code> and warm white <code>#E9E4D8</code> only on dark-plate figures. Limits and failures in red.</li></ul>
{sw([("1","#2C6FB0","First series / Bruno's station"),("2","#C0392B","Limit, fail, second series"),("3","#1E8449","Pass, third series"),("4","#7A1FA2","Fourth; USB-C and seal highlights"),("5","#FF9F1C","Fifth"),("6","#9A9AA0","Reference, idle")])}
{fig(I+"08-line-balance.png","Assembly line balance (tools/production/assembly_line.py)","80%")}
<h3>Board views</h3>
<p>KiCad plots of top and bottom (<code>04-st-xxx-top/bottom.png</code>), layout and placement views; the Phase 8 board figures mark changed areas in purple <code>#7A1FA2</code>.</p>
<h3>App screenshots</h3>
<p>From <code>app/tools/screenshots.mjs</code> against the simulator: every screen in Day, Night and Red, desktop and phone. Names: <code>&lt;screen&gt;-&lt;day|night|red&gt;[-phone].png</code> in <code>docs/img/06-screens/</code>. Screenshots for people use device scale 2.</p>
<h3>Drawings, packaging</h3>
<p>A4 part drawings with title block (<code>hardware/drawings/</code>, <code>hardware/production/drawings/</code>); box artwork, quick-start card (PDF) and 62 × 36 mm QR labels in <code>hardware/production/packaging/</code> follow the website look: navy, warm white, amber, serif name.</p>

<h2>9. File names and every graphic</h2>
<ul><li>Figures live in <code>docs/img/</code> as <code>NN-name.png</code>; <code>NN</code> = the document they belong to (02 spec, 03 mechanical, 04 electronics, 05 firmware, 06 apps, 08 production, 09 user guide).</li>
<li>Diagrams ship SVG + PNG; renders and charts PNG; drawings and print matter PDF.</li>
<li>Every figure comes from a script in the repo and is rebuilt, not edited. Lower-case, hyphens, no spaces.</li></ul>
<p>Inventory of <code>docs/img/</code> today: <b>{N_IMG} files</b>.</p>
<table><tr><th>Group</th><th>Files</th><th>Made by</th></tr>
{INV}</table>

<h2>10. Checklist for a new page or figure</h2>
<ol><li>Pick the look from section 1 by where it is seen.</li>
<li>Use only the tokens listed; one accent per page.</li>
<li>Add the Day/Night switch; night is <code>#FF3B30</code> on black, images through the red filter.</li>
<li>Text contrast at least 4.5 : 1 on its background (tables above give the ratios).</li>
<li>Name it <code>NN-name</code>, generate it from a script, commit the script with it.</li>
<li>Write “Canopus”, metric units, ° ′ ″, part numbers ST-xxx.</li>
<li>Send HTML and Markdown deliverables as files too; manuals and guides as PDF.</li></ol>
</main>
"""

OUT.write_text(f"""<!DOCTYPE html>
<html lang="en" data-theme="day"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Canopus — Style guide</title><style>{CSS}</style></head><body>{BODY}<script>{JS}</script></body></html>
""")
print("wrote", OUT.relative_to(ROOT), N_IMG, "images")
