"""Builds the Canopus style guide, Edition 2 ("Turned", D118):
docs/style/canopus-style-guide.html (Day/Night switch) and canopus-style-guide.pdf (A4).

Every colour, contrast figure and type size comes from tools/style/turned.py, so the guide
cannot drift from the code. Pictures are the project's own generated outputs.
Usage: python3 docs/style/build_guide.py   (needs Playwright + Chromium for the PDF)
"""
import base64
import html
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools" / "style"))
import turned as T  # noqa: E402

EDITION = "Edition 2 · 7 December 2026"
E = html.escape

# Pictures (repo-relative). Each is embedded so the HTML and PDF stand alone.
PIC = {
    "app_day": "docs/img/06-screens/dashboard-day.png",
    "app_night": "docs/img/06-screens/dashboard-night.png",
    "app_red": "docs/img/06-screens/dashboard-red.png",
    "app_phone": "docs/img/06-screens/dashboard-night-phone.png",
    "web_day": "docs/style/img/website-day.png",
    "web_night": "docs/style/img/website-night.png",
    "guide": "docs/style/img/build-guide.png",
    "rfq": "docs/style/img/rfq-cover.png",
    "diagram": "docs/img/05-axis-states.png",
    "diagram2": "docs/img/04-power-tree.png",
    "chart": "docs/img/08-line-balance.png",
    "render": "docs/img/03-three-quarter.png",
    "box": "hardware/production/packaging/artwork/box-preview.png",
    "label": "hardware/production/packaging/img/box-label.png",
}


def pic(key, alt, cls="shot"):
    p = ROOT / PIC[key]
    if not p.exists():
        return f'<div class="missing">Missing picture: {E(PIC[key])}</div>'
    ext = p.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    data = base64.b64encode(p.read_bytes()).decode()
    return f'<img class="{cls}" src="data:{mime};base64,{data}" alt="{E(alt)}">'


def fig(key, alt, cap, cls="shot"):
    return f'<figure>{pic(key, alt, cls)}<figcaption>{E(cap)}</figcaption></figure>'


def swatches(pal, rows, on=("bg", "panel")):
    out = ['<table class="tok"><thead><tr><th></th><th>Token</th><th>Hex</th><th>Use</th>'
           f'<th class="n">On {E(on[0])}</th><th class="n">On {E(on[1])}</th></tr></thead><tbody>']
    for key, use in rows:
        h = pal[key]
        c1 = T.contrast(h, pal[on[0]]); c2 = T.contrast(h, pal[on[1]])
        out.append(f'<tr><td><i class="sw" style="background:{h}"></i></td><td><code>--{key.replace("_", "-")}</code></td>'
                   f'<td><code>{h}</code></td><td>{E(use)}</td><td class="n">{c1:.1f} : 1</td><td class="n">{c2:.1f} : 1</td></tr>')
    out.append("</tbody></table>")
    return "".join(out)


def simple(rows, head):
    th = "".join(f"<th>{E(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="tok"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'


def sw(h):
    return f'<i class="sw" style="background:{h}"></i>'


def cover_rings(w, h):
    return (f'<svg class="rings" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
            + T.rings_svg(w * 0.64, h * 0.34, max(w, h), step=6, stroke="#F3F3F1", boss=T.DAY["accent"], boss_r=34)
            + "</svg>")


def mark(size=44, dark=False):
    s = "#F3F3F1" if dark else T.DAY["ink"]
    rings = "".join(f'<circle cx="24" cy="24" r="{r}" fill="none" stroke="{s}" stroke-width="1.3" opacity="{o}"/>'
                    for r, o in ((22, .9), (17, .6), (12, .9)))
    return (f'<svg class="mk" width="{size}" height="{size}" viewBox="0 0 48 48" aria-hidden="true">{rings}'
            f'<circle cx="24" cy="24" r="6.5" fill="{T.DAY["accent"]}"/></svg>')


D, K, N, F = T.DAY, T.DARK, T.NIGHT, T.FIG

CSS = f"""
/* VOICE reference document: calm, exact, scanned at the bench and printed
   IDEA a machinist's data book: specimen plates, token tables, one gunmetal cover plate
   PICTURE the cover plate with lathe rings and the violet boss; real outputs as figures
   COLOUR Turned itself: bead-blast, panel, ink, gunmetal, one violet
   TYPE Instrument Sans throughout, JetBrains Mono for tokens and code
   LAYOUT A4 pages, one column, tables full width; on screen max 900 px */
{(HERE / 'turned' / 'fonts.css').read_text().replace('url(fonts/', 'url(turned/fonts/')}
{T.css()}
*{{box-sizing:border-box;min-width:0}}
html{{background:var(--bg)}}
body{{margin:0;font:15px/1.55 var(--font);color:var(--ink);background:var(--bg);-webkit-print-color-adjust:exact;print-color-adjust:exact;font-variant-numeric:tabular-nums}}
.top{{position:sticky;top:0;z-index:5;display:flex;justify-content:space-between;align-items:center;padding:10px 20px;background:var(--panel);border-bottom:1px solid var(--line)}}
.top b{{font-weight:600}}
.tog{{display:flex;border:1px solid var(--line);border-radius:999px;padding:3px;gap:2px}}
.tog button{{font:600 14px var(--font);border:0;background:transparent;color:var(--muted);padding:9px 16px;border-radius:999px;cursor:pointer;min-height:40px}}
.tog button[aria-pressed=true]{{background:var(--ink);color:var(--bg)}}
.tog button:focus-visible{{outline:2px solid var(--accent);outline-offset:2px}}
main{{max-width:900px;margin:0 auto;padding:24px 20px 60px}}
section{{padding:8px 0 18px}}
h1{{font-size:40px;line-height:1.08;letter-spacing:-.02em;font-weight:600;margin:0 0 12px}}
h2{{font-size:26px;line-height:1.15;letter-spacing:-.02em;font-weight:600;margin:28px 0 10px;padding-top:12px;border-top:1px solid var(--ink)}}
h3{{font-size:18px;letter-spacing:-.01em;font-weight:600;margin:20px 0 6px}}
p,li{{max-width:72ch}}
p{{margin:0 0 10px}}
ul,ol{{margin:0 0 10px;padding-left:20px}}
code{{font-family:var(--mono);font-size:.86em}}
a{{color:var(--accent)}}
.lead{{font-size:17px;color:var(--muted)}}
table.tok{{width:100%;border-collapse:collapse;font-size:13.5px;margin:6px 0 14px;background:var(--raised)}}
.tok th,.tok td{{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:middle}}
.tok th{{font-weight:600;font-size:12.5px;color:var(--muted);background:var(--panel)}}
.tok .n{{text-align:right;white-space:nowrap}}
.sw{{display:inline-block;width:28px;height:20px;border-radius:4px;border:1px solid var(--line);vertical-align:middle}}
.scroll{{overflow-x:auto}}
figure{{margin:10px 0 16px}}
figcaption{{font-size:13px;color:var(--muted);margin-top:6px}}
img.shot{{display:block;max-width:100%;height:auto;border:1px solid var(--line);border-radius:8px;background:#FFFFFF}}
.row{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:12px;align-items:start}}
.note{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:10px 0 14px}}
.note b{{font-weight:600}}
.missing{{padding:24px;border:1px dashed var(--bad);color:var(--bad);border-radius:8px;font-size:13px}}
.do{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.do div{{border-radius:12px;padding:12px 14px;border:1px solid var(--line);background:var(--raised)}}
.do h4{{margin:0 0 6px;font-size:14px;font-weight:600}}
.do .y h4{{color:var(--ok)}}.do .x h4{{color:var(--bad)}}
.cover{{position:relative;overflow:hidden;background:{D['gunmetal']};color:#F3F3F1;border-radius:12px;min-height:520px;display:flex;flex-direction:column;justify-content:flex-end;padding:40px}}
.cover .rings{{position:absolute;inset:0;width:100%;height:100%}}
.cover .t{{position:relative;max-width:60%}}
.cover .wm{{font-size:76px;font-weight:600;letter-spacing:-.03em;line-height:1;margin:0}}
.cover p{{color:#C9CCD0;margin:10px 0 0;font-size:17px}}
.cover .ed{{font-size:14px;color:#AEB3B8;margin-top:18px}}
.spec{{background:var(--raised);border:1px solid var(--line);border-radius:12px;padding:18px;margin:8px 0 14px}}
.spec .big{{font-size:64px;font-weight:600;letter-spacing:-.03em;line-height:1}}
.spec .s{{display:flex;gap:18px;flex-wrap:wrap;align-items:baseline;border-top:1px solid var(--line);padding-top:8px;margin-top:8px}}
.spec .s span{{color:var(--muted);font-size:13px;width:7em}}
.wmrow{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:8px 0 14px}}
.wmrow div{{border-radius:12px;padding:22px 18px;display:flex;align-items:center;gap:12px;border:1px solid var(--line)}}
.wmrow b{{font-size:34px;font-weight:600;letter-spacing:-.03em}}
.ui{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px;display:grid;gap:10px;max-width:420px}}
.ui .r{{display:flex;justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:6px}}
.ui .r span{{color:var(--muted)}}
.ui .r b{{font-weight:500}}
.ui .bt{{display:flex;gap:8px}}
.ui button{{flex:1;min-height:44px;border-radius:999px;font:600 15px var(--font);cursor:default}}
.ui .p{{background:var(--accent);color:var(--on-accent);border:1px solid var(--accent)}}
.ui .s2{{background:transparent;color:var(--ink);border:1px solid var(--ink)}}
.toc{{columns:2;column-gap:28px;font-size:15px}}
.toc li{{break-inside:avoid}}
html.night,html.night body{{background:#000000;color:#FF3B30}}
html.night{{--bg:#000000;--panel:#000000;--raised:#000000;--ink:#FF3B30;--muted:#FF3B30;--faint:#FF3B30;--line:#5A120D;--accent:#FF3B30;--on-accent:#000000;--ok:#FF3B30;--bad:#FF3B30}}
html.night .sw{{filter:grayscale(1)}}
html.night img.shot{{filter:grayscale(1) invert(1) brightness(.85) url(#nightred);background:#000000}}
html.night .cover{{background:#000000;color:#FF3B30;border:1px solid #5A120D}}
html.night .cover p,html.night .cover .ed{{color:#FF3B30}}
html.night .cover .rings circle{{stroke:#FF3B30}}html.night .cover .rings circle[fill="{D['accent']}"],html.night .mk circle[fill="{D['accent']}"]{{fill:#FF3B30}}
html.night .mk circle{{stroke:#FF3B30}}
html.night .wmrow div{{background:#000000 !important;color:#FF3B30 !important}}
@media(max-width:600px){{.cover{{padding:24px;min-height:420px}}.cover .t{{max-width:100%}}.cover .wm{{font-size:52px}}.wmrow{{grid-template-columns:1fr}}.do{{grid-template-columns:1fr}}h1{{font-size:32px}}.toc{{columns:1}}}}
@page{{size:A4;margin:16mm 16mm 18mm}}
@media print{{
  .top{{display:none}}
  html,body{{background:#FFFFFF}}
  main{{max-width:none;padding:0}}
  .cover{{min-height:240mm;break-after:page;padding:20mm}}
  h2.pg{{break-before:page;border-top:0;margin-top:0;padding-top:0}}
  figure,table.tok tr,.note,.spec,.wmrow,.do{{break-inside:avoid}}
  h2,h3{{break-after:avoid}}
  img.shot{{max-height:150mm;width:auto}}
}}
"""


def body():
    day_rows = [("bg", "Page ground: bead-blasted aluminium"), ("panel", "Cards, tables, panels"),
                ("raised", "Fields, raised tiles, figure plate"), ("ink", "Text"), ("muted", "Secondary text"),
                ("faint", "Hints, axis labels"), ("line", "Rules, card edges (not text)"),
                ("accent", "The one accent: primary action, active item, key figure"),
                ("on_accent", "Text on the accent"), ("accent_soft", "Selected row, active group (not text)"),
                ("gunmetal", "Dark plates: cover, hero, box"), ("titanium", "Secondary marks, chart series (not text)"),
                ("ok", "Pass, running"), ("warn", "Caution"), ("bad", "Fault, limit, fail"),
                ("well", "Live view and chart wells")]
    dark_rows = [r for r in day_rows if r[0] not in ("gunmetal",)]
    fig_rows = [(sw(F[k]), f"<code>{F[k]}</code>", E(u)) for k, u in (
        ("node", "Default node fill"), ("node_line", "Node outline"), ("text", "All diagram text"),
        ("edge", "Edges"), ("data", "Data path, emphasis"), ("power", "Power path"),
        ("group_host", "Host, app, ESP32 side"), ("group_active", "Running, healthy, the state that matters"),
        ("group_wait", "Waiting for the user (white, dashed outline)"), ("group_power", "Power, battery"),
        ("group_fault", "Fault, stop"))]
    series = [(sw(c), str(i + 1), f"<code>{c}</code>", u) for i, (c, u) in enumerate(zip(T.SERIES, (
        "First series, reference, Bruno's station", "The series that matters (one per chart)",
        "Second reference, other stations", "Fourth; power-related series", "Background, idle, totals")))]
    series += [(sw(T.PASS), "pass", f"<code>{T.PASS}</code>", "Passed, inside limit"),
               (sw(T.FAIL), "fail", f"<code>{T.FAIL}</code>", "Limit lines, failures")]
    ts = T.TYPE["scale_px"]
    scale = [(E(k), f"{v} px", E(u)) for k, v, u in (
        ("display", ts["display"], "Wordmark on covers and hero"), ("h1", ts["h1"], "Page title"),
        ("h2", ts["h2"], "Section"), ("h3", ts["h3"], "Sub-section, card title"),
        ("lead", ts["lead"], "Intro line"), ("body", ts["body"], "Text (16 px on the website)"),
        ("caption", ts["caption"], "Captions, labels, table heads"))]
    mats = [(sw(h), E(n), f"<code>{h}</code>", E(u)) for n, h, u in (
        ("aluminium", "#B3B5BA", "Machined parts, clear anodise"), ("steel", "#D9D9E0", "Pins, bushings, dowels"),
        ("black", "#1A1A1A", "Black anodise, PA12 prints"), ("dark grey", "#4D4F57", "Motors, reducers"),
        ("PCB green", "#1A7333", "Boards ST-501, ST-520, ST-602"), ("signal red", "#D9331F", "Seals"),
        ("highlight", T.DAY["accent"], "Moving part, attention, changed feature (was amber)"),
        ("limit ghosts", f'{T.DAY["accent"]} / {T.DAY["titanium"]}', "Roll limits A / B (were blue / orange)"))]
    gen = [(E(a), f"<code>{E(b)}</code>") for a, b in (
        ("Tokens, CSS, fonts, figure styles", "tools/style/turned.py → docs/style/turned/"),
        ("This guide", "docs/style/build_guide.py"),
        ("Apps (Android, Windows, station app)", "app/ui/ui.css, st.css, tokens.css, theme.js"),
        ("App screenshots", "app/tools/screenshots.mjs → docs/img/06-screens/"),
        ("Website study", "docs/website/design-canvas/ → tools/render_dc.mjs"),
        ("Firmware, app, electronics diagrams", "firmware/tools, app/tools, hardware/electronics/tools diagrams.py"),
        ("Phase 2 and user-guide figures", "tools/figures/"),
        ("Charts and production figures", "tools/production/*.py"),
        ("CAD renders and drawings", "hardware/cad/stcad/render.py, drawings.py (workflow \"Phase 3 CAD build\")"),
        ("Guides", "tools/guides/, docs/guides/"),
        ("RFQs, plans, packaging, labels", "tools/production/*.py → hardware/production/"),
        ("The twelve directions (history)", "docs/style/build.py → graphics-directions.html"))]
    ntoc = ["The idea", "Name and wording", "Colour", "Type", "Wordmark and mark", "Shape, space and ornament",
            "Apps", "Website", "Guides, RFQs and print", "Diagrams", "Charts", "CAD renders and drawings",
            "Files and generators", "Checklist"]
    toc = "".join(f"<li>{E(t)}</li>" for t in ntoc)

    return f"""
<div class="top"><b>Canopus style guide</b><div class="tog" role="group" aria-label="Day or night"><button id="bd" type="button" aria-pressed="true">Day</button><button id="bn" type="button" aria-pressed="false">Night</button></div></div>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><filter id="nightred"><feColorMatrix type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0"/></filter></svg>
<main>
<div class="cover">{cover_rings(900, 560)}<div class="t"><p class="wm">Canopus</p><p>Style guide: colour, type, shape and every graphic of the project</p><p class="ed">{EDITION} · system "Turned" (D118) · replaces Edition 1</p></div></div>

<h2 class="pg" style="border-top:0">Contents</h2>
<ol class="toc">{toc}</ol>
<div class="note"><b>Authority.</b> D118 (this system), D7 (night is red #FF3B30 on black), D100–D103 (the name), D112 (labels). Where this guide and the decisions log differ, the log wins. Every colour and contrast figure in this guide is read from <code>tools/style/turned.py</code> when the guide is built.</div>

<h2>1. The idea</h2>
<p class="lead">Turned takes its look from the head itself: bead-blasted aluminium, black anodise, titanium grey and one anodised violet. The only ornament is the ring pattern a lathe leaves on a faced part.</p>
<ul>
<li><b>Material first.</b> Grounds and panels are the colours of the metal. Nothing pretends to be glass, sky or paper.</li>
<li><b>One accent.</b> Violet marks the one thing that matters on a page: the primary action, the active item, the key figure. Never two violet things competing.</li>
<li><b>Flat and exact.</b> Solid fills, 1 px rules, small radii. No gradients, no glows, no big shadows.</li>
<li><b>Rings, only on plates.</b> Lathe rings appear on covers, the hero, the box and splash screens, never behind text you read.</li>
<li><b>Night is red.</b> After dark every screen is red #FF3B30 on black and nothing else (D7). Identity then rests on type and shape alone, which Turned is built for.</li>
</ul>
<p>Turned replaces the four looks of Edition 1: "Night observatory" (website, D101), "Blue Hour" (apps, from Benro-Polaris-Controller under D12; its code may still be reused), "Workshop" (guides) and the old figure colours.</p>

<h2>2. Name and wording</h2>
<ul>
<li><b>Canopus</b> (D102) is the only visible product name: app, window title, installer, OLED splash, Wi-Fi/BLE <code>Canopus-XXXX</code>, <code>canopus.local</code>, LX200 and Alpaca names, update file <code>canopus-update.stfw</code>, simulator <code>Canopus-SIM</code> (D103).</li>
<li>Kept as they are, never shown as a name: app id <code>pt.brunomonte.startracker</code>, API <code>/startracker/v1/…</code>, mDNS <code>_startracker._tcp</code>, code comments, package names, the bring-up banner, <code>StarTrackerSim.exe</code> (D100, D103).</li>
<li>Plain, short English. Metric units with a space (<code>7 kg</code>, <code>3 mm</code>). Angles in °, ′, ″ (<code>12° 30′ 15″</code>). Euro amounts as <code>EUR 1,105</code>.</li>
<li>Parts <code>ST-xxx rev D</code>; decisions <code>D118</code>; questions <code>Q98</code>; RFQs <code>CAN-RFQ-00n</code>; serials <code>CAN-2701-0042</code> (D112); payloads P1–P5; prototypes P0, P1, pilot P2.</li>
<li>Never call anything "working" that has not run on a real head; give test counts as <code>37/37</code>.</li>
</ul>

<h2 class="pg">3. Colour</h2>
<h3>Day: bead-blast (pages, documents, apps by day)</h3>
<div class="scroll">{swatches(D, day_rows)}</div>
<h3>Night (apps only): gunmetal</h3>
<p>The apps' default. A dark layout for indoor use and dusk; still not for dark-adapted eyes. Mode key <code>night</code>.</p>
<div class="scroll">{swatches(K, dark_rows)}</div>
<h3>Red: the only colour after dark (D7)</h3>
<table class="tok"><thead><tr><th></th><th>Token</th><th>Hex</th><th>Use</th><th class="n">On black</th></tr></thead><tbody>
<tr><td>{sw(N['ink'])}</td><td>ink, accent, every mark</td><td><code>{N['ink']}</code></td><td>All text, icons, accents</td><td class="n">{T.contrast(N['ink'], N['bg']):.1f} : 1</td></tr>
<tr><td>{sw(N['line'])}</td><td>line</td><td><code>{N['line']}</code></td><td>Rules and edges only</td><td class="n">–</td></tr>
<tr><td>{sw(N['bg'])}</td><td>bg</td><td><code>{N['bg']}</code></td><td>Everything else</td><td class="n">–</td></tr></tbody></table>
<ul><li><b>Pages and documents:</b> tokens swap to red on black; pictures pass <code>grayscale(1) invert(1) brightness(.85)</code> and a red-only colour matrix.</li>
<li><b>Apps:</b> mode <code>red</code> = the Night layout with a full-screen <code>#B80000</code> layer in <code>mix-blend-mode: multiply</code>, which also covers the camera live view. Never design a separate red palette.</li>
<li><b>Head OLED and status LED:</b> red only at night (D7).</li></ul>
<div class="note"><b>Rules.</b> Text at 4.5 : 1 or more on its ground (all text tokens above pass; <code>line</code>, <code>titanium</code> and the soft fills are never used for text). Violet once per view. Status colours only for status. Colours that must be told apart also differ in lightness.</div>

<h2 class="pg">4. Type</h2>
<div class="spec"><div class="big">Instrument Sans</div>
<div class="s"><span>Heading 600</span><b style="font-size:26px;font-weight:600;letter-spacing:-.02em">Fit the altitude cartridge</b></div>
<div class="s"><span>Text 400</span><span style="width:auto;color:var(--ink);font-size:15px">Plug the 15-way JST-GH lead first, then slide the cartridge home.</span></div>
<div class="s"><span>Numbers</span><b style="font-size:26px;font-weight:500">182° 14′ 06″ · 0.4″ RMS · 78 %</b></div>
<div class="s"><span>Mono (code)</span><code style="font-size:14px">factory.start {{"loaded":true}}</code></div></div>
<ul>
<li><b>Instrument Sans</b> 400/500/600/700 for all text, headings and numbers. Numbers use tabular figures in tables and readouts.</li>
<li><b>Inter</b> follows it in every font stack: Instrument Sans has no ′ ″ µ ±, Inter supplies them.</li>
<li><b>JetBrains Mono</b> only for code, logs, protocol text and token names.</li>
<li>Stack: <code>{E(T.FONT)}</code>. All three are bundled (WOFF2 for pages and apps, TTF for figure tools) in <code>docs/style/turned/fonts/</code>, SIL OFL 1.1, so nothing needs the internet.</li>
<li>Headings in sentence case, weight 600, tracking −0.02em, leading 1.1. No tracked capitals, no small line above a heading.</li>
</ul>
{simple(scale, ("Role", "Size", "Use"))}

<h2 class="pg">5. Wordmark and mark</h2>
<p>There is no logo. The name is set in Instrument Sans 600, tracking −0.03em, sentence case. Beside it, where space allows, sits the <b>ring mark</b>: three lathe rings around a violet boss. The mark alone is used for the app icon and favicon.</p>
<div class="wmrow"><div style="background:{D['panel']};color:{D['ink']}">{mark()}<b>Canopus</b></div>
<div style="background:{D['gunmetal']};color:#F3F3F1">{mark(dark=True)}<b>Canopus</b></div>
<div style="background:#000000;color:#FF3B30;border-color:#5A120D">{mark(dark=True).replace('#F3F3F1', '#FF3B30').replace(T.DAY['accent'], '#FF3B30')}<b>Canopus</b></div></div>
<ul><li>Clear space around the wordmark: the height of the letter "C" on every side.</li>
<li>Smallest size: 14 px wordmark, 16 px mark.</li>
<li>Ink on light, <code>#F3F3F1</code> on gunmetal, red at night. Never violet type, never outlined, never stretched.</li></ul>

<h2>6. Shape, space and ornament</h2>
{simple([(E(a), E(b)) for a, b in (("Card radius", "12 px"), ("Tile and field radius", "8 px"), ("Buttons", "Pill (999 px), 44 px tall or more"), ("Borders", "1 px --line; dashed only for \"waiting\" in diagrams"), ("Grid", "4 px; spacing 4, 8, 12, 16, 24, 32, 48"), ("Content width", "1240 px on screen; A4 with 15–18 mm margins in print"), ("Icons", "Stroke 1.75 px, round caps and joins, currentColor"), ("Shadows", "None. Depth comes from the ground/panel/raised steps"))], ("Element", "Value"))}
<div class="do"><div class="y"><h4>Rings: do</h4><ul><li>Covers, hero plate, box, quick-start card, app splash and Connect screen.</li><li>Centre off the page edge; thin strokes at 12–30 % opacity; one violet boss at most.</li></ul></div>
<div class="x"><h4>Rings: don't</h4><ul><li>Behind running text, tables or charts.</li><li>As a loading spinner, a bullet or a border pattern.</li><li>More than one ring field per page.</li></ul></div></div>

<h2 class="pg">7. Apps</h2>
<p>One stylesheet for Android, Windows and the station app (<code>app/ui/ui.css</code>, tokens in <code>tokens.css</code> generated from <code>turned.py</code>). Three modes, remembered under <code>startracker-theme</code>; <code>?theme=day|night|red</code> forces one.</p>
<div class="row">{fig('app_day', 'Dashboard by day', 'Day: bead-blast.')}{fig('app_night', 'Dashboard, Night mode', 'Night (default): gunmetal.')}{fig('app_red', 'Dashboard, Red mode', 'Red: Night multiplied by #B80000.')}</div>
<div class="row" style="grid-template-columns:minmax(0,1fr) minmax(0,1.4fr)">{fig('app_phone', 'Dashboard on a phone', 'Phone: screens in a bottom bar.')}
<div><h3>Parts</h3><ul><li><b>App bar:</b> ring mark and name, screens as pills, mode switch. Active screen = violet pill.</li><li><b>Cards:</b> panel, 1 px line, 12 px radius, sentence-case title.</li><li><b>Readouts:</b> Instrument Sans tabular, label muted above or left.</li><li><b>Buttons:</b> one violet primary per card; others outlined in ink.</li><li><b>Wells:</b> live view and charts on <code>--well</code>; measured curve violet, limits red.</li><li><b>States:</b> dot + word, ok/warn/bad colours.</li></ul>
<div class="ui"><div class="r"><span>Azimuth</span><b>182° 14′ 06″</b></div><div class="r"><span>Tracking RMS</span><b>0.4″</b></div><div class="bt"><button class="p" type="button" tabindex="-1">Stop</button><button class="s2" type="button" tabindex="-1">Park</button></div></div></div></div>

<h2 class="pg">8. Website</h2>
<p>Three pages, <code>index</code>, <code>specs</code>, <code>support</code>, rendered from the design canvas. Hero: the CAD render on a light plate beside a gunmetal ring plate with the name; one violet button; specs as a plain table against the Polaris class with sources; no price until the cost model sets it. Day/Night switch top right, remembered between pages.</p>
<div class="row">{fig('web_day', 'Website landing page by day', 'Landing page, Day.')}{fig('web_night', 'Website landing page at night', 'Same page, Night.')}</div>

<h2 class="pg">9. Guides, RFQs and print</h2>
<p>Bench guides (P0 build guide, bring-up companion, bench logger), RFQs, plans and the quick-start card share one page look: bead-blast screen ground, white panels, numbered step badges (done = violet with a white number), fact boxes with a large figure over a muted caption. Covers carry the gunmetal ring plate. Fonts are bundled with each page so it works offline. Formal guides and manuals are A4 PDF, 15–18 mm margins, printed from the HTML.</p>
<div class="row">{fig('guide', 'P0 build guide page', 'P0 build guide.')}{fig('rfq', 'RFQ cover page', 'RFQ cover (supplier-facing, name Canopus).')}</div>
<h3>Packaging and labels</h3>
<p>The box is gunmetal with the ring field on the lid and the wordmark in <code>#F3F3F1</code>; text panels on the sides in bead-blast. Serial and box labels print black on white laminated tape (Brother TZe-261, D112): only the type (Instrument Sans) and layout follow Turned.</p>
<div class="row">{fig('box', 'Box artwork', 'Box artwork.')}{fig('label', 'Box label 62 × 36 mm', 'Box label, 62 × 36 mm.')}</div>

<h2 class="pg">10. Diagrams</h2>
<p>Block diagrams, state machines and flows are generated by script, never drawn by hand: Graphviz where the layout can be automatic (state machines, flows), matplotlib with <code>tools/figures/turned_draw.py</code> where boxes must sit in fixed places (block diagrams, front views, user-guide figures). Each generator writes an SVG and a PNG of the same name. Graphviz attributes come from <code>turned.GV_GRAPH</code>, <code>GV_NODE</code>, <code>GV_EDGE</code> and <code>GV_GROUP</code>; the drawing kit uses the same colours.</p>
{simple([(E(a), E(b)) for a, b in (("Graph", "White plate, Instrument Sans 11 pt, pad 0.25"), ("Node", "Rounded box, fill #F3F3F1, outline #53585E 1 px, 10 pt; two lines: name, then detail (pin, current, mode)"), ("Edge", "#53585E, 9 pt muted label = the event or signal"))], ("Element", "Style"))}
<div class="scroll">{simple(fig_rows, ("", "Hex", "Use"))}</div>
<div class="row">{fig('diagram', 'Axis state diagram', 'Axis states (firmware/tools/diagrams.py).')}{fig('diagram2', 'Power tree', 'Power tree (hardware/electronics/tools/diagrams.py).')}</div>

<h2 class="pg">11. Charts</h2>
<p>matplotlib through <code>turned.mpl()</code>: white plate, no top or right spines, light grid, the title states the finding and sits left, legend below without a frame, value labels inside bars, 170 dpi PNG. One series in violet: the one the chart is about.</p>
<div class="scroll">{simple(series, ("", "Order", "Hex", "Use"))}</div>
{fig('chart', 'Assembly line balance chart', 'Assembly line balance (tools/production/assembly_line.py).')}

<h2 class="pg">12. CAD renders and drawings</h2>
<p>Renders come from <code>hardware/cad/stcad/render.py</code> (scenes in <code>scenes.py</code>): three-quarter view at azimuth −35°, elevation 22°; 1600 × 1200 px, 2× supersampled, white plate, 6 % margin; key light (0.35, 0.55, 0.75), fill (−0.6, −0.2, 0.3), specular 0.25. Titles are set in Instrument Sans 600 ink, subtitle muted, left. Materials stay true to the part; only the highlight colours changed.</p>
<div class="scroll">{simple(mats, ("", "Material", "Hex", "Use"))}</div>
{fig('render', 'Canopus P1 three-quarter render', 'Standard three-quarter view.')}
<p>A4 part drawings (<code>hardware/cad/stcad/drawings.py</code>): ISO layout, geometry in ink, title block in Instrument Sans with the wordmark, revision marker in violet. KiCad board plots keep KiCad's own colours; Phase 8 board figures mark changed areas in violet.</p>

<h2 class="pg">13. Files and generators</h2>
<p>Figures live in <code>docs/img/</code> as <code>NN-name.png</code> (NN = the document they belong to). Diagrams ship SVG + PNG; renders and charts PNG; drawings and print matter PDF. Every graphic comes from a script and is rebuilt, never edited by hand. Lower case, hyphens, no spaces.</p>
<div class="scroll">{simple(gen, ("What", "Made by"))}</div>

<h2>14. Checklist for a new page or figure</h2>
<ol>
<li>Take colours, type and shapes from <code>tools/style/turned.py</code> (or the generated <code>turned.css</code>); add a token there before using a new colour.</li>
<li>One violet thing per view.</li>
<li>Add the Day/Night switch; night is #FF3B30 on black, pictures through the red filter.</li>
<li>Text at 4.5 : 1 or more (<code>python3 tools/style/turned.py --check</code>).</li>
<li>Rings only on a cover or plate, never behind text.</li>
<li>Bundle the fonts; nothing may need the internet.</li>
<li>Name it <code>NN-name</code>, generate it from a script, commit the script with it.</li>
<li>Write "Canopus", metric units, ° ′ ″, part numbers ST-xxx.</li>
<li>Send HTML and Markdown deliverables as files too; manuals and guides as PDF.</li>
</ol>
</main>
<script>
{{
const r=document.documentElement,bd=document.getElementById("bd"),bn=document.getElementById("bn");
function set(m){{r.classList.toggle("night",m==="night");bd.setAttribute("aria-pressed",m!=="night");bn.setAttribute("aria-pressed",m==="night");try{{localStorage.setItem("canopus-guide-mode",m)}}catch(e){{}}}}
bd.addEventListener("click",()=>set("day"));bn.addEventListener("click",()=>set("night"));
let s="day";try{{s=localStorage.getItem("canopus-guide-mode")||"day"}}catch(e){{}}set(s);
}}
</script>"""


def main():
    page = (f'<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>Canopus style guide</title>\n'
            f'<meta name="claude:search" content="The Canopus style guide, edition 2, system Turned: colour tokens with contrast figures, type, wordmark, shapes, and how apps, website, guides, diagrams, charts, CAD renders and packaging look. A brand guidelines and design system reference with a Day/Night switch.">\n'
            f"<style>{CSS}</style>\n</head>\n<body>{body()}\n</body>\n</html>\n")
    out = HERE / "canopus-style-guide.html"
    out.write_text(page, encoding="utf-8")
    print("wrote", out, len(page) // 1024, "KB")
    pdf = HERE / "canopus-style-guide.pdf"
    js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://{out}'); await p.evaluate(() => document.fonts.ready);
  await p.pdf({{ path: '{pdf}', format: 'A4', printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: '<div style="width:100%;font:8px Helvetica,Arial,sans-serif;color:#53585E;text-align:center">Canopus style guide · <span class="pageNumber"></span> / <span class="totalPages"></span></div>',
    margin: {{ top: '16mm', bottom: '18mm', left: '16mm', right: '16mm' }} }});
  await b.close();
}})();"""
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True)
    if r.returncode:
        print(r.stderr); sys.exit(1)
    print("wrote", pdf)


if __name__ == "__main__":
    main()
