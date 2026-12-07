"""Canopus "Turned" (D118) for documents: guides, RFQs, plans, viewers and other HTML pages that are sent as
files or used at the bench without a network.

Everything colour- and type-related comes from turned.py; this module only turns it into what a self-contained
HTML page needs:

  font_faces()      @font-face rules with the WOFF2 files embedded as base64 (Instrument Sans 400/500/600, a small
                    Inter 400 fill for the characters Instrument Sans lacks, JetBrains Mono 400 on request), so a
                    page shows and prints in Instrument Sans offline and the PDF embeds it.
  VARS_CSS          Day (bead-blast) and Night (red #FF3B30 on black only, D7) as CSS variables; print is always
                    Day on white paper.
  BASE_CSS          type, links, tables, cards, pill buttons, the theme switch, the night image filter, the cover
                    plate with the lathe rings.
  NIGHT_DEFS        the inline SVG filter used by Night for images and fixed-colour drawings.
  theme_js(key)     Day/Night switch (button id="theme"), remembered in localStorage.
  plate(...)        cover / title plate: gunmetal, white type, lathe-facing rings at the side (never behind text).
  head(...)         <meta>, <title> and the full <style> for a page.
  print_pdf(h, p)   A4 PDF from an HTML file with headless Chromium (fonts embedded by Chromium).

    import sys; sys.path.insert(0, 'tools/style'); import turned_doc as TD
"""
import base64
import functools
import html
import io
import pathlib
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import turned as T  # noqa: E402

FONTS = T.FONTS
D, N = T.DAY, T.NIGHT


@functools.lru_cache(maxsize=None)
def _b64(name):
    return base64.b64encode((FONTS / name).read_bytes()).decode("ascii")


@functools.lru_cache(maxsize=None)
def _inter_fill():
    """Inter 400 cut down to the characters Instrument Sans does not have (′ ″ µ ± ½ …), as base64 WOFF2."""
    from fontTools import subset
    from fontTools.ttLib import TTFont
    have = set(TTFont(str(FONTS / "instrument-sans-latin-400-normal.woff2")).getBestCmap())
    inter = TTFont(str(FONTS / "inter-latin-400-normal.woff2"))
    need = sorted(set(inter.getBestCmap()) - have)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=need)
    sub.subset(inter)
    buf = io.BytesIO()
    inter.flavor = "woff2"
    inter.save(buf)
    rng = ",".join(f"U+{u:04X}" for u in need)
    return base64.b64encode(buf.getvalue()).decode("ascii"), rng


def font_faces(weights=(400, 500, 600), mono=False):
    """@font-face rules with embedded fonts. Bold (<b>) is mapped to 600 in BASE_CSS, so 700 is not needed."""
    out = []
    for w in weights:
        out.append("@font-face{font-family:'Instrument Sans';font-style:normal;font-weight:%d;font-display:block;"
                   "src:url(data:font/woff2;base64,%s) format('woff2')}" % (w, _b64(f"instrument-sans-latin-{w}-normal.woff2")))
    fill, rng = _inter_fill()
    out.append("@font-face{font-family:'Inter';font-style:normal;font-weight:100 900;font-display:block;"
               "src:url(data:font/woff2;base64,%s) format('woff2');unicode-range:%s}" % (fill, rng))
    if mono:
        out.append("@font-face{font-family:'JetBrains Mono';font-style:normal;font-weight:400;font-display:block;"
                   "src:url(data:font/woff2;base64,%s) format('woff2')}" % _b64("jetbrains-mono-latin-400-normal.woff2"))
    return "\n".join(out) + "\n"


def _vars(p):
    return "".join(f"--{k.replace('_', '-')}:{v};" for k, v in p.items())


DAY_DOC = {**{k: D[k] for k in ("bg", "panel", "raised", "ink", "muted", "faint", "line", "accent", "on_accent",
                                "accent_soft", "gunmetal", "titanium", "ok", "warn", "bad", "ok_soft", "warn_soft",
                                "bad_soft")},
           "plate_ink": D["panel"], "plate_muted": "#C3C7CC", "plate_line": "#4A4F56", "fig_bg": "#FFFFFF"}
NIGHT_DOC = {**{k: N["bg"] for k in ("bg", "panel", "raised", "gunmetal", "on_accent", "fig_bg")},
             **{k: N["ink"] for k in ("ink", "muted", "faint", "accent", "titanium", "ok", "warn", "bad",
                                      "plate_ink", "plate_muted")},
             **{k: N["line"] for k in ("line", "accent_soft", "ok_soft", "warn_soft", "bad_soft", "plate_line")}}
PRINT_DOC = {**DAY_DOC, "bg": "#FFFFFF"}

VARS_CSS = (
    "/* Canopus Turned (D118) document tokens, from tools/style/turned.py via turned_doc.py */\n"
    f":root{{--font:{T.FONT};--mono:{T.MONO};--r:{T.SHAPE['r_card']}px;--r-sm:{T.SHAPE['r_tile']}px;--r-btn:999px}}\n"
    f":root,html[data-theme=day]{{color-scheme:light;{_vars(DAY_DOC)}}}\n"
    f"html[data-theme=night]{{color-scheme:dark;{_vars(NIGHT_DOC)}}}\n"
    f"@media print{{:root,html[data-theme=day],html[data-theme=night]{{color-scheme:light;{_vars(PRINT_DOC)}}}}}\n"
)

# Night: images and fixed-colour drawings as red on black: grayscale, invert, dim, then a red multiply.
_R, _G, _B = (int(N["ink"][i:i + 2], 16) / 255 for i in (1, 3, 5))
NIGHT_DEFS = ('<svg class="tn-defs" width="0" height="0" aria-hidden="true" focusable="false" '
              'style="position:absolute;width:0;height:0;overflow:hidden">'
              '<filter id="tn-red" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="'
              f'{_R:.3f} 0 0 0 0 0 {_G:.3f} 0 0 0 0 0 {_B:.3f} 0 0 0 0 0 1 0"/></filter></svg>')
NIGHT_IMG = "grayscale(1) invert(1) brightness(.85) url(#tn-red)"

BASE_CSS = """
*{box-sizing:border-box}
html{background:var(--bg);color:var(--ink);-webkit-text-size-adjust:100%;print-color-adjust:exact;-webkit-print-color-adjust:exact}
body{margin:0;font:400 15px/1.5 var(--font);font-feature-settings:"tnum" 1;font-variant-numeric:tabular-nums;text-rendering:optimizeLegibility}
h1,h2,h3,h4{font-family:var(--font);font-weight:600;letter-spacing:-.02em;line-height:1.1;text-wrap:balance}
b,strong,th{font-weight:600}
a{color:var(--accent);text-decoration-thickness:1px;text-underline-offset:2px}
code,kbd,pre,samp{font-family:var(--mono);font-size:.9em}
hr{border:0;border-top:1px solid var(--line)}
table{font-variant-numeric:tabular-nums}
button.theme{flex:none;height:40px;padding:0 18px;border-radius:999px;border:1px solid var(--line);background:var(--raised);
  color:var(--ink);font:500 14px/1 var(--font);cursor:pointer;display:inline-flex;align-items:center;gap:8px}
button.theme::before{content:"";width:10px;height:10px;border-radius:50%;background:var(--accent)}
button.theme:hover{border-color:var(--muted)}
button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.tn-switch{position:fixed;top:12px;right:12px;z-index:50}
/* cover / title plate: gunmetal, lathe rings at the side only */
.plate{position:relative;display:grid;grid-template-columns:minmax(0,1fr) clamp(120px,22vw,230px);min-height:150px;background:var(--gunmetal);
  color:var(--plate-ink);border-radius:var(--r);overflow:hidden;border:1px solid var(--gunmetal)}
.plate-text{padding:26px 28px 24px;min-width:0}
.plate-kicker{margin:0 0 14px;font:500 14px/1.3 var(--font);color:var(--plate-muted);display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.plate-kicker .wordmark{font-weight:600;letter-spacing:-.03em;color:var(--plate-ink);font-size:17px}
.plate h1{margin:0;color:var(--plate-ink);font-size:clamp(26px,3.6vw,38px)}
.plate .meta,.plate p{color:var(--plate-muted)}
.plate .meta b,.plate p b{color:var(--plate-ink)}
.plate-rings{position:absolute;right:0;top:0;display:block;width:clamp(120px,22vw,230px);height:100%;color:var(--plate-ink)}
.plate-rings .boss{fill:var(--accent)}
html[data-theme=night] .plate{border-color:var(--line)}
/* Night: every picture red on black */
html[data-theme=night] .tn-img,html[data-theme=night] img:not(.tn-keep){filter:""" + NIGHT_IMG + """}
html[data-theme=night] input[type=checkbox]{appearance:none;-webkit-appearance:none;width:20px;height:20px;margin:0;border:1.5px solid var(--ink);
  border-radius:4px;background:#000;display:inline-grid;place-content:center;cursor:pointer}
html[data-theme=night] input[type=checkbox]:checked{background:var(--ink)}
html[data-theme=night] input[type=checkbox]:checked::after{content:"";width:5px;height:10px;border:solid #000;border-width:0 2px 2px 0;transform:translateY(-1px) rotate(45deg)}
@media print{button.theme,.tn-switch,.tn-noprint{display:none!important}html[data-theme=night] .tn-img,html[data-theme=night] img{filter:none}}
@media (max-width:520px){.plate{grid-template-columns:minmax(0,1fr) 64px}.plate-text{padding:20px 16px 18px 18px}.plate-rings{width:64px}}
"""


def theme_js(key="canopus-theme"):
    """Day/Night switch on the button with id="theme"; stored as 'day'/'night'. Older values are read too."""
    return ("(function(){var r=document.documentElement,b=document.getElementById('theme'),t=null;"
            f"try{{t=localStorage.getItem('{key}')}}catch(e){{}}"
            "if(t==='dark')t='night';if(t==='light')t='day';"
            "function a(){r.setAttribute('data-theme',t==='night'?'night':'day');if(b){b.textContent=t==='night'?'Day':'Night'}}"
            f"if(b)b.addEventListener('click',function(){{t=(t==='night')?'day':'night';try{{localStorage.setItem('{key}',t)}}catch(e){{}}a()}});"
            "a();})();")


def theme_button(cls="theme"):
    return (f'<button class="{cls}" id="theme" type="button" aria-label="Switch between day and night display">Night</button>')


def rings(w=230, h=230, cx=None, cy=None, step=7, boss=True):
    """The lathe-facing rings as a standalone SVG (stroke follows the text colour; boss = accent)."""
    cx = w if cx is None else cx
    cy = h / 2 if cy is None else cy
    r_max = ((max(cx, w - cx)) ** 2 + (max(cy, h - cy)) ** 2) ** 0.5
    body = T.rings_svg(cx, cy, r_max, step=step, stroke="currentColor", boss="BOSS" if boss else None, boss_r=24, width=0.8)
    body = body.replace('fill="BOSS"', 'class="boss"')
    return (f'<svg class="plate-rings" viewBox="0 0 {w} {h}" preserveAspectRatio="xMaxYMid slice" aria-hidden="true" '
            f'focusable="false">{body}</svg>')


def plate(title_html, kicker_html="", meta_html="", extra_html="", rings_on=True):
    """Gunmetal title plate. title/kicker/meta are HTML (escape before)."""
    k = (f'<p class="plate-kicker"><span class="wordmark">Canopus</span>{("<span>" + kicker_html + "</span>") if kicker_html else ""}</p>')
    m = f'<p class="meta">{meta_html}</p>' if meta_html else ""
    return (f'<header class="plate"><div class="plate-text">{k}<h1>{title_html}</h1>{m}{extra_html}</div>'
            f'{rings() if rings_on else ""}</header>')


def head(title, css="", mono=False, weights=(400, 500, 600)):
    return ('<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="color-scheme" content="light dark"><title>{html.escape(title)}</title>'
            f'<style>{font_faces(weights, mono)}{VARS_CSS}{BASE_CSS}{css}</style>')


def chrome():
    return shutil.which("google-chrome") or shutil.which("chromium") or "/opt/pw-browsers/chromium"


def print_pdf(html_path, pdf_path):
    """A4 PDF (page size and margins from the page's @page rule) printed by headless Chromium."""
    subprocess.run([chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    "--run-all-compositor-stages-before-draw", "--virtual-time-budget=4000",
                    f"--print-to-pdf={pdf_path}", "file://" + str(html_path)], check=True, capture_output=True)


if __name__ == "__main__":
    f, rng = _inter_fill()
    print(f"Inter fill: {len(f) * 3 // 4} bytes, {rng.count(',') + 1} characters; font block {len(font_faces()):,} bytes")
