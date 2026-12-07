"""Render the P0 bring-up companion (docs/guides/p0-bringup-companion.html) from bringup_data.py.

Same look as the P0 build guide. Day/Night toggle; ticks kept in the browser (localStorage, wrapped in try/catch).
Usage: python tools/guides/bringup_companion.py
"""
from __future__ import annotations

from pathlib import Path

import bringup_data as D

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "guides" / "p0-bringup-companion.html"

from guide_style import GUIDE_CSS as CSS, TD  # noqa: E402  (Canopus "Turned" look, D118; fonts embedded)

JS = r"""
{
  THEME
  const get = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const put = (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch (e) {} };
  for (const c of document.querySelectorAll('.stack td:not([data-l])')) { let i = 0, p = c; while ((p = p.previousElementSibling)) i += p.colSpan; c.dataset.l = c.closest('table').rows[0].cells[i]?.textContent || ''; }
  const boxes = [...document.querySelectorAll('input[data-k]')];
  const meter = document.getElementById('meter');
  const refresh = () => {
    let n = 0;
    for (const b of boxes) { const tr = b.closest('tr'); if (tr) tr.classList.toggle('ticked', b.checked); n += b.checked; }
    meter.textContent = n + ' of ' + boxes.length + ' checked';
    for (const a of document.querySelectorAll('.chips a[data-s]')) {
      const mine = boxes.filter((b) => b.dataset.s === a.dataset.s);
      a.classList.toggle('done', mine.length > 0 && mine.every((b) => b.checked));
    }
  };
  for (const b of boxes) { b.checked = get('st-bu-' + b.dataset.k) === '1'; b.addEventListener('change', () => { put('st-bu-' + b.dataset.k, b.checked ? '1' : null); refresh(); }); }
  document.getElementById('reset').addEventListener('click', () => { for (const b of boxes) { b.checked = false; put('st-bu-' + b.dataset.k, null); } refresh(); });
  refresh();
}
""".replace("THEME", TD.theme_js("st-theme"))

ROUTE_SVG = """<svg viewBox="0 0 1200 150" role="img" aria-label="Build and bring-up route: Stage A on the cartridge board before build sheet 8; Stages B and C on the mainboard before sheet 11; sheets 12 and 13; Stage D on the rig; then the P0 measurements">
<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>
<g style="color:var(--muted)" stroke="currentColor" stroke-width="2" fill="none" marker-end="url(#ar)">
<path d="M150 75H190"/><path d="M330 75H370"/><path d="M510 75H550"/><path d="M690 75H730"/><path d="M870 75H910"/><path d="M1040 75H1060"/>
</g>
<g font-family="Instrument Sans, Inter, sans-serif" font-weight="600" text-anchor="middle" letter-spacing="-0.3">
<rect x="20" y="35" width="130" height="80" rx="8" style="fill:var(--gunmetal);stroke:var(--line)"/><text x="85" y="72" font-size="30" style="fill:var(--plate-ink)" font-weight="600">A</text><text x="85" y="98" font-size="15" style="fill:var(--plate-ink)" font-weight="500">cartridge board</text>
<rect x="195" y="35" width="135" height="80" rx="8" style="fill:var(--raised);stroke:var(--line)" stroke-width="2"/><text x="262" y="72" font-size="22" style="fill:var(--ink)" font-weight="600">Sheets 1–8</text><text x="262" y="98" font-size="15" style="fill:var(--muted)" font-weight="500">cartridge built</text>
<rect x="375" y="35" width="135" height="80" rx="8" style="fill:var(--gunmetal);stroke:var(--line)"/><text x="442" y="72" font-size="30" style="fill:var(--plate-ink)" font-weight="600">B · C</text><text x="442" y="98" font-size="15" style="fill:var(--plate-ink)" font-weight="500">mainboard, bench</text>
<rect x="555" y="35" width="135" height="80" rx="8" style="fill:var(--raised);stroke:var(--line)" stroke-width="2"/><text x="622" y="72" font-size="22" style="fill:var(--ink)" font-weight="600">Sheets 9–13</text><text x="622" y="98" font-size="15" style="fill:var(--muted)" font-weight="500">rig on the tripod</text>
<rect x="735" y="35" width="135" height="80" rx="8" style="fill:var(--gunmetal);stroke:var(--line)"/><text x="802" y="72" font-size="30" style="fill:var(--plate-ink)" font-weight="600">D</text><text x="802" y="98" font-size="15" style="fill:var(--plate-ink)" font-weight="500">one axis moving</text>
<rect x="915" y="35" width="125" height="80" rx="8" style="fill:var(--accent);stroke:var(--accent)"/><text x="977" y="72" font-size="24" style="fill:var(--on-accent)" font-weight="600">M</text><text x="977" y="98" font-size="15" style="fill:var(--on-accent)" font-weight="500">measurements</text>
<rect x="1065" y="35" width="120" height="80" rx="8" style="fill:var(--raised);stroke:var(--line)" stroke-width="2" stroke-dasharray="6 4"/><text x="1125" y="72" font-size="22" style="fill:var(--ink)" font-weight="600">P1</text><text x="1125" y="98" font-size="15" style="fill:var(--muted)" font-weight="500">gauge set-up</text>
</g></svg>"""


def steps_table(stage: dict) -> str:
    rows = []
    for sid, key, title, do, expect, bad in stage["steps"]:
        keys = " ".join(f'<span class="key">{k}</span>' for k in key.split()) if key else ""
        rows.append(
            f'<tr id="{sid}"><td class="id">{sid}<small>{keys}</small></td><td><b>{title}</b><br>{do}</td>'
            f'<td class="exp">{expect}</td><td class="bad">{bad}</td>'
            f'<td class="tick"><input type="checkbox" data-k="{sid}" data-s="{stage["id"]}" aria-label="{sid} done"></td></tr>')
    return ('<div class="scroll"><table class="stack"><thead><tr><th>Step</th><th>Do</th><th>Expect</th><th>If it is wrong</th><th>Done</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table></div>")


def card(num: str, cid: str, title: str, sub: str, body: str) -> str:
    return f'<section class="card" id="{cid}"><header><div class="num">{num}</div><div><h2>{title}</h2><p>{sub}</p></div></header><div class="inner">{body}</div></section>'


def main() -> None:
    n_steps = sum(len(s["steps"]) for s in D.STAGES) + len(D.PD_STEPS)
    parts = []
    # before you start
    before = "".join(f"<div><h3>{h}</h3><ul>{''.join(f'<li>{x}</li>' for x in items)}</ul></div>" for h, items in D.BEFORE)
    tools = "<h3>Tools by stage</h3><ul>" + "".join(f"<li><b>{s}</b>: {t}</li>" for s, t in D.TOOLS) + "</ul>"
    safety = '<div class="warn"><b>Safety, every time</b><ul>' + "".join(f"<li>{x}</li>" for x in D.SAFETY) + "</ul></div>"
    parts.append(card("0", "start", "Before you start", "Files, recording, safety, parts that may be missing", f'{safety}<div class="two">{before}</div>{tools}'))
    for st in D.STAGES:
        body = f'<p>{st["intro"]}</p>{steps_table(st)}<div class="note">{st["after"]}</div>'
        parts.append(card(st["id"], st["id"], st["title"], st["when"], body))
        if st["id"] == "C":
            pass
    # PD card placed right after C
    pd_rows = "".join(
        f'<tr id="{sid}"><td class="id">{sid}</td><td><b>{title}</b><ol>{"".join(f"<li>{x}</li>" for x in items)}</ol></td>'
        f'<td class="tick"><input type="checkbox" data-k="{sid}" data-s="PD" aria-label="{sid} done"></td></tr>'
        for sid, title, items in D.PD_STEPS)
    pd = card("PD", "PD", "USB-C PD configuration (for C3 and C4)", "TI's customization tool, the web flasher and menu item P · once per board",
              '<p>The two PD controllers start from a configuration image in their EEPROM (D70). TI\'s tool makes the image; the web flasher puts it on the board; menu item <span class="key">P</span> writes it into each controller\'s EEPROM. Answers below are the Phase 5 section 9.1 settings.</p>'
              f'<div class="scroll"><table class="stack"><thead><tr><th>Step</th><th>Do</th><th>Done</th></tr></thead><tbody>{pd_rows}</tbody></table></div>')
    c_idx = next(i for i, p in enumerate(parts) if 'id="C"' in p)
    parts.insert(c_idx + 1, pd)
    # measurements hand-off
    mrows = "".join(f"<tr><td><span class='key'>{k}</span></td><td class='n'>{d}</td><td>{w}</td><td><code>{s}</code></td></tr>" for k, d, w, s in D.MEASURE)
    parts.append(card("M", "M", "Then the P0 measurements", "Procedures in docs/measurements/procedures.md · analysis in tools/measure/",
                      "<p>With Stage D passed, the same menu runs the measurement items with longer settings; the system firmware and the app run the rest. Each run gives a file; send it to me and I return the number against the spec.</p>"
                      f"<div class='scroll'><table class='stack'><thead><tr><th>Item</th><th>Takes</th><th>What it measures</th><th>Script</th></tr></thead><tbody>{mrows}</tbody></table></div>"))
    # gauge (P1)
    g = "<ol class='checks'>" + "".join(f"<li><input type='checkbox' data-k='G{i + 1}' data-s='G' aria-label='gauge step {i + 1} done'><span>{x}</span></li>" for i, x in enumerate(D.GAUGE)) + "</ol>"
    parts.append(card("G", "G", "Battery gauge in bqStudio (P1)", "EV2400 on the pack's blade connector · settings from firmware/config/bq40z50-r2-p50b.csv", g))
    trows = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td></tr>" for a, b in D.TROUBLE)
    parts.append(card("?", "help", "When something is off", "Quick answers; everything else: stop and send me the log",
                      f"<div class='scroll'><table class='stack'><thead><tr><th>Symptom</th><th>Do</th></tr></thead><tbody>{trows}</tbody></table></div>"))
    chips = "".join(f'<a href="#{c}" data-s="{c}">{c}</a>' for c in ["A", "B", "C", "PD", "D", "G"])
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>P0 Bring-up Companion</title>
<style>{CSS}</style>
</head>
<body>
{TD.NIGHT_DEFS}
<div class="bar"><div class="wrap"><nav class="chips" aria-label="Stages"><a href="#start">0</a>{chips}<a href="#M">M</a><a href="#help">?</a></nav><span class="meter" id="meter">0 checked</span><button class="theme" id="theme" type="button" aria-label="Switch between day and night display">Night</button></div></div>
<div class="band"><div class="wrap">
{TD.plate("P0 bring&#8209;up companion", "P0 bring-up · Phase 7")}
<p class="lead">Stages A–D of the Phase 4 plan, run from the Phase 5 bring-up menu, as a sheet to tick off: what to do, the reading to expect, and what to do when it is wrong. It goes hand in hand with the build guide.</p>
<div class="facts"><div class="fact"><b>4 stages</b><span>A cartridge · B, C mainboard · D rig</span></div><div class="fact"><b>{n_steps} checks</b><span>plus the gauge set-up for P1</span></div><div class="fact"><b>50 mA → 4.5 A</b><span>supply limit grows stage by stage</span></div><div class="fact"><b>Every test → a file</b><span>bench logger, for the measurements</span></div></div>
<div class="route">{ROUTE_SVG}</div>
</div></div>
<div class="band" style="padding-top:0">
{''.join(parts)}
<footer class="wrap"><p>Star Tracker Project · Phase 7, round P0 · from docs/04-electronics.md section 11, docs/05-firmware.md sections 4, 8–10, the bring-up code (tests.c, bringup.cpp), the ST-520 and ST-501 design files and the MT6835 datasheet · 24 Nov 2026. Nothing here has run on hardware yet: every reading is the expected value, not a measured one. <button id="reset" type="button" class="theme" style="height:36px">Clear all ticks</button></p></footer>
</div>
<script>{JS}</script>
</body>
</html>
"""
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT} ({len(html):,} bytes, {n_steps} checks)")


if __name__ == "__main__":
    main()
