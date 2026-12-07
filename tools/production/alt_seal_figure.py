"""Canopus - D95 altitude seal: before (rev C, VA-80) / after (ST-312 rev D, V-65A) half sections of the altitude joint.

Writes docs/img/08-alt-seal-d95.html (Day/Night toggle) and docs/img/08-alt-seal-d95.png (day, printed by headless Chrome).
Numbers from hardware/cad/stcad/params.py; the V-ring section from the Trelleborg/Forsheda type A table (V-65A, V-80A).
Run: python3 tools/production/alt_seal_figure.py
"""
import os
import subprocess
import shutil
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))
from stcad import params as P  # noqa: E402

K = 13.0                       # px per mm
X0, X1, R0, R1 = 30.0, 58.0, 19.0, 55.0
W, H = (X1 - X0) * K, (R1 - R0) * K


def panel(rev_d):
    xa, r17 = P.ALT_OUT_X, P.RED[17]
    xf = xa - r17["L_flange"]                   # reducer fixed front face, X 40
    tw = P.TOWER_X_MAX                          # tower outer face 42.5
    out = []
    X = lambda x: (x - X0) * K                  # noqa: E731
    Y = lambda r: (R1 - r) * K                  # noqa: E731

    def rect(x0, x1, r0, r1, cls, extra=""):
        out.append(f'<rect x="{X(min(x0, x1)):.1f}" y="{Y(max(r0, r1)):.1f}" width="{abs(x1 - x0) * K:.1f}" '
                   f'height="{abs(r1 - r0) * K:.1f}" class="{cls}" {extra}/>')

    def text(x, r, s, anchor="start", cls=""):
        out.append(f'<text x="{X(x):.1f}" y="{Y(r):.1f}" text-anchor="{anchor}" class="{cls}">{s}</text>')

    # reducer: housing (fixed) and output flange + pilot (turning)
    rect(X0, xf, 27, r17["D"] / 2, "fix")
    rect(xf, xa, R0, r17["D_out"] / 2, "rot")
    rect(xa, xa + r17["L_pilot"], R0, r17["D_pilot"] / 2, "rot")
    # tower wall with the Ø84 opening and the 1 mm pad
    rect(tw - P.TOWER_WALL - 0.5, tw, 42, R1, "tower")
    rect(tw, tw + 1.0, 42, 50, "tower")
    # arm hub plate
    rect(xa, xa + P.ARM_T, r17["D_pilot"] / 2, P.ARM_HUB_R, "arm")
    if not rev_d:
        rect(xa - 2.5, xa, 35, 40, "arm")                                  # VA-80 seat ring
        rect(xa - 9.0, xa, 40, 40 + 6.8, "bad")                            # VA-80 at its fitted width 9.0
        text(X0 + 0.5, 53.0, "VA-80 needs 9.0 mm and", "start", "warn")
        text(X0 + 0.5, 51.5, "Ø98 lip: hits the tower", "start", "warn")
        text(X0 + 0.5, 50.0, "(only 2.5 mm free)", "start", "warn")
    else:
        sd, pr, rid, a = P.ALT_SEAL["seat_d"] / 2, P.ALT_SEAL_POCKET_R, P.ALT_SEAL_RING_ID / 2, P.ALT_SEAL["A"]
        xb = xa + P.ALT_SEAL_POCKET
        rect(xa, xb, sd, pr, "bg")                                         # pocket (air)
        rect(xb - a, xb, rid, sd, "arm")                                   # seat ring
        # V-ring: body on the seat, lip flaring to the reducer face
        body = [(xb, sd), (xb, sd + P.ALT_SEAL["c"]), (xb - a, sd + P.ALT_SEAL["c"]), (xb - a, sd)]
        lip = [(xb - a + 0.4, sd + P.ALT_SEAL["c"] - 0.6), (xf, sd + P.ALT_SEAL["d3_add"] / 2 - 0.2),
               (xf, sd + P.ALT_SEAL["d3_add"] / 2 - 1.4), (xb - a, sd + P.ALT_SEAL["c"] - 2.0)]
        for poly in (body, lip):
            out.append('<polygon class="seal" points="' + " ".join(f"{X(x):.1f},{Y(r):.1f}" for x, r in poly) + '"/>')
        text(X0 + 0.5, 53.0, "V-65A, fitted width 7.0", "start", "ok")
        text(X0 + 0.5, 51.5, "(B1 7.0 ± 1.0; WC 6.85–7.15)", "start", "ok")
        text(xb + 0.4, pr + 0.6, "1.0 pocket", "start", "small")
        text(xf - 0.4, 32.0, "Ø65 seat ring →", "end", "small")
    # labels
    text(X0 + 0.5, 36.0, "reducer housing (fixed)", "start", "small")
    text(xf + 0.3, 23.5, "output", "start", "small")
    text(xf + 0.3, 22.0, "flange", "start", "small")
    text(xa + 1.6, 30.0, "arm ST-312", "start", "small")
    text(tw + 1.4, R1 - 1.5, "tower ST-311", "start", "small")
    text(xf, R0 + 0.8, f"X {xf:.0f}", "middle", "small")
    text(xa, R0 + 0.8, f"X {xa:.0f}", "middle", "small")
    title = "ST-312 rev D (D104)" if rev_d else "Rev C (as in Phase 3)"
    return (f'<figure><figcaption>{title}</figcaption><svg viewBox="0 0 {W:.0f} {H:.0f}" role="img" '
            f'aria-label="{title}">' + "".join(out) + "</svg></figure>")


# Canopus "Turned" (D118): bead-blast page, white figure plate, parts in greys, the seal (the change) in violet.
# Night (D7): red #FF3B30 on black only; part outlines in red, fills black.
CSS = """
:root{--page:#E3E4E2;--plate:#FFFFFF;--ink:#23262A;--mute:#53585E;--line:#BEC2C6;--fix:#E3E4E2;--rot:#BEC2C6;--arm:#8D939A;
--tower:#F3F3F1;--stroke:#23262A;--seal:#5B3F9E;--bad:#B42318;--ok:#266B42;--btn:#F3F3F1}
:root[data-theme=night]{--page:#000;--plate:#000;--ink:#FF3B30;--mute:#FF3B30;--line:#5A120D;--fix:#000;--rot:#000;--arm:#000;
--tower:#000;--stroke:#FF3B30;--seal:#FF3B30;--bad:#FF3B30;--ok:#FF3B30;--btn:#000}
html{background:var(--page);color:var(--ink)}
body{margin:0;font:15px/1.5 "Instrument Sans","Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:900px;margin:0 auto;padding:20px}h1{font-weight:600;font-size:26px;letter-spacing:-0.02em;line-height:1.1;margin:0 0 6px}
.row{display:flex;gap:16px;flex-wrap:wrap}figure{margin:0;flex:1 1 400px}figcaption{font-weight:600;margin:10px 0 6px}
svg{width:100%;height:auto;background:var(--plate);border:1px solid var(--line);border-radius:8px;box-sizing:border-box}
svg text{font:500 11px "Instrument Sans","Inter",sans-serif;fill:var(--ink)}
svg .small{font-size:10.5px}svg .warn,svg .ok{font-weight:600;paint-order:stroke;stroke:var(--plate);stroke-width:4px;stroke-linejoin:round}
svg .warn{fill:var(--bad)}svg .ok{fill:var(--ok)}
.fix{fill:var(--fix);stroke:var(--stroke);stroke-width:.7}.rot{fill:var(--rot);stroke:var(--stroke);stroke-width:.7}
.arm{fill:var(--arm);stroke:var(--stroke);stroke-width:.7}.tower{fill:var(--tower);stroke:var(--stroke);stroke-width:.7}
.seal{fill:var(--seal);stroke:var(--stroke);stroke-width:.5}.bad{fill:var(--bad);opacity:.35}.bg{fill:var(--plate);stroke:var(--stroke);stroke-width:.4}
p{margin:6px 0}.note{color:var(--mute);font-size:13px}
button{height:36px;padding:0 16px;border-radius:999px;border:1px solid var(--mute);background:var(--btn);color:var(--ink);
font:600 14px "Instrument Sans","Inter",sans-serif;cursor:pointer;float:right}
"""

JS = """(function(){var r=document.documentElement,b=document.getElementById('theme'),t=null;try{t=localStorage.getItem('canopus-theme')}catch(e){}
function a(){r.dataset.theme=t==='night'?'night':'day';b.textContent=t==='night'?'Day':'Night'}
b.addEventListener('click',function(){t=(t==='night')?'day':'night';try{localStorage.setItem('canopus-theme',t)}catch(e){}a()});a();})();"""


def main():
    page = f"""<!DOCTYPE html><html lang="en" data-theme="day"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Canopus — altitude seal (D95)</title>
<link rel="stylesheet" href="../style/turned/fonts.css"><style>{CSS}</style></head>
<body><div class="wrap"><button id="theme" type="button" aria-label="Switch between day and night display">Night</button>
<h1>Altitude seal, D95: before and after</h1>
<p>Half section through the altitude axis (axis below the picture), the payload side to the right. Scale {K:.0f} px per mm.</p>
<div class="row">{panel(False)}{panel(True)}</div>
<p><b>Change (ST-312 only):</b> the Ø80 seat ring goes; a Ø65 h11 seat ring (bore Ø62.4, 5.5 long) is machined around the reducer's output
flange, with a 1.0 mm pocket R32.5–R38.5 for the seal's back face. The V-65A lip runs on the reducer's fixed front face (X 40), inside the
tower's Ø84 opening. The tower ST-311 does not change: its pad is now a 2.5 mm labyrinth in front of the seal. Same seal as the roll axis (ST-219).
ST-312 is 8.4 g lighter.</p>
<p class="note">CAD check 6 Dec 2026: seal touches only the reducer face; 4.5 mm to the tower opening (about 2 mm at the lip flare, d3 = Ø80);
4.2 mm to the cartridge housing; no new interference in any check. Stack-up: fitted width 7.0, worst case 6.85–7.15 against 6.0–8.0.</p>
</div><script>{JS}</script></body></html>"""
    hp = os.path.join(ROOT, "docs", "img", "08-alt-seal-d95.html")
    with open(hp, "w", encoding="utf-8") as f:
        f.write(page)
    chrome = shutil.which("google-chrome") or "/opt/pw-browsers/chromium"
    subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--window-size=900,820",
                    "--force-device-scale-factor=2", f"--screenshot={hp[:-5]}.png", "file://" + hp], check=True, capture_output=True)
    print("wrote", hp)


if __name__ == "__main__":
    main()
