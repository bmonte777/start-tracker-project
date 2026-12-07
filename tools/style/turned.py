"""Canopus graphic system "Turned" (D118): the one source of every colour, font and
shape used by the project's pages, apps, figures, diagrams and print matter.

Turned takes its look from the head's own materials: bead-blasted aluminium,
gunmetal (black anodise), titanium grey and one anodised violet. Its only
ornament is the concentric rings left by a lathe facing cut.

Usage
  python3 tools/style/turned.py            write docs/style/turned/{tokens.json,turned.css,fonts.css}, check contrast
  python3 tools/style/turned.py --check    contrast check only (exit 1 on a failure)

From other scripts
  import sys; sys.path.insert(0, 'tools/style'); import turned as T
  T.mpl()                 # matplotlib defaults (fonts registered, colours, spines)
  T.GV_GRAPH, T.GV_NODE, T.GV_EDGE, T.GV_GROUP   # Graphviz attributes
  T.rings_svg(...)        # lathe-ring ornament as SVG markup

Night everywhere is red #FF3B30 on black and nothing else (D7).
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "style" / "turned"
FONTS = OUT / "fonts"

# ---------------------------------------------------------------- colour
# Day: bead-blast ground, light panels.
DAY = {
    "bg": "#E3E4E2",        # bead-blasted aluminium, page ground
    "panel": "#F3F3F1",     # cards, tables
    "raised": "#FFFFFF",    # fields, raised tiles, figure plate
    "ink": "#23262A",       # text
    "muted": "#53585E",     # secondary text
    "faint": "#5F6469",     # hints, axis labels
    "line": "#BEC2C6",      # rules, card edges
    "accent": "#5B3F9E",    # anodised violet: the one accent
    "on_accent": "#FFFFFF",
    "accent_soft": "#E9E4F4",
    "gunmetal": "#2B2E33",  # dark plates, first chart series
    "titanium": "#8D939A",  # secondary marks
    "ok": "#266B42",
    "warn": "#8A4E00",      # anodised bronze
    "bad": "#B42318",
    "ok_soft": "#E2EFE6",
    "warn_soft": "#F5E9D6",
    "bad_soft": "#F7E1DE",
    "well": "#15171A",      # live view and chart wells
}
# Dark: gunmetal ground (the apps' default indoors / at dusk).
DARK = {
    "bg": "#1C1E22",
    "panel": "#26292E",
    "raised": "#2F3338",
    "ink": "#ECEDEE",
    "muted": "#A8ADB3",
    "faint": "#989DA3",
    "line": "#3D4248",
    "accent": "#A994E6",
    "on_accent": "#1C1E22",
    "accent_soft": "#352F4A",
    "gunmetal": "#15171A",
    "titanium": "#8D939A",
    "ok": "#6CCB93",
    "warn": "#E2A54E",
    "bad": "#FF8C82",
    "ok_soft": "#1F3328",
    "warn_soft": "#3A2F1E",
    "bad_soft": "#3D2321",
    "well": "#0B0C0E",
}
# Night (D7): red on black, nothing else. Lines may use the dark red.
NIGHT = {"bg": "#000000", "ink": "#FF3B30", "line": "#5A120D", "overlay": "#B80000"}

# Figures (PNG/SVG on white documents) and charts.
FIG = {
    "bg": "#FFFFFF",
    "node": "#F3F3F1",
    "node_line": "#53585E",
    "text": "#23262A",
    "edge": "#53585E",
    "data": "#5B3F9E",      # data path, emphasis
    "power": "#8A4E00",     # power path
    "group_host": "#E3E4E2",     # host / app / ESP32 side
    "group_active": "#E9E4F4",   # running, healthy, the state that matters
    "group_wait": "#FFFFFF",     # waiting for the user (dashed outline)
    "group_power": "#F5E9D6",    # power, battery
    "group_fault": "#F7E1DE",    # fault, stop
}
SERIES = ["#2B2E33", "#5B3F9E", "#8D939A", "#8A4E00", "#BEC2C6"]  # gunmetal, violet, titanium, bronze, steel
PASS, FAIL = DAY["ok"], DAY["bad"]

# ---------------------------------------------------------------- type, shape
FONT = '"Instrument Sans","Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif'
MONO = '"JetBrains Mono",ui-monospace,Consolas,monospace'
TYPE = {
    "family": "Instrument Sans",   # all text, headings and numbers (tabular figures)
    "fallback": "Inter",           # supplies ′ ″ µ ± that Instrument Sans lacks
    "mono": "JetBrains Mono",      # code, logs, register dumps only
    "scale_px": {"caption": 13, "body": 15, "lead": 17, "h3": 19, "h2": 26, "h1": 40, "display": 64},
    "weights": {"text": 400, "label": 500, "heading": 600, "wordmark": 600},
    "tracking": {"heading": "-0.02em", "wordmark": "-0.03em", "body": "0"},
    "leading": {"heading": 1.1, "body": 1.5},
}
SHAPE = {"r_card": 12, "r_tile": 8, "r_field": 8, "r_button": 999, "border": 1, "grid": 4,
         "space": [4, 8, 12, 16, 24, 32, 48], "content_max": 1240}

# ---------------------------------------------------------------- contrast


def _lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def check():
    """Every text colour on every surface it is used on, at 4.5 : 1 or more."""
    rows, bad = [], 0
    for name, p in (("day", DAY), ("dark", DARK)):
        for fg in ("ink", "muted", "faint", "accent", "ok", "warn", "bad"):
            for bg in ("bg", "panel", "raised"):
                r = contrast(p[fg], p[bg])
                rows.append((name, fg, bg, r))
                bad += r < 4.5
        r = contrast(p["on_accent"], p["accent"])
        rows.append((name, "on_accent", "accent", r)); bad += r < 4.5
    r = contrast(NIGHT["ink"], NIGHT["bg"]); rows.append(("night", "ink", "bg", r)); bad += r < 4.5
    for fg in ("text", "data", "power"):
        for bg in ("bg", "node", "group_host", "group_active", "group_power", "group_fault"):
            r = contrast(FIG[fg], FIG[bg]); rows.append(("fig", fg, bg, r)); bad += r < 4.5
    return rows, bad

# ---------------------------------------------------------------- fonts for figure tools


def install_fonts():
    """Make the TTFs visible to fontconfig (Graphviz) and matplotlib. Safe to call often."""
    target = pathlib.Path.home() / ".local" / "share" / "fonts" / "canopus-turned"
    target.mkdir(parents=True, exist_ok=True)
    fresh = False
    for f in FONTS.glob("*.ttf"):
        if not (target / f.name).exists():
            shutil.copy(f, target / f.name); fresh = True
    if fresh and shutil.which("fc-cache"):
        subprocess.run(["fc-cache", "-f", str(target)], check=False, capture_output=True)
    return target


def mpl():
    """matplotlib defaults for every Canopus chart. Returns the pyplot module."""
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import font_manager, pyplot as plt
    for f in FONTS.glob("*.ttf"):
        font_manager.fontManager.addfont(str(f))
    plt.rcParams.update({
        "font.family": ["Instrument Sans", "Inter", "DejaVu Sans"],
        "font.size": 9,
        "axes.titlesize": 11, "axes.titleweight": 600, "axes.titlelocation": "left", "axes.titlepad": 10,
        "axes.labelsize": 9, "axes.labelcolor": DAY["muted"],
        "axes.edgecolor": DAY["line"], "axes.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.prop_cycle": matplotlib.cycler(color=SERIES),
        "axes.grid": True, "grid.color": "#E3E4E2", "grid.linewidth": 0.7, "axes.axisbelow": True,
        "xtick.color": DAY["faint"], "ytick.color": DAY["faint"], "xtick.labelsize": 8, "ytick.labelsize": 8,
        "text.color": DAY["ink"], "axes.titlecolor": DAY["ink"],
        "legend.frameon": False, "legend.fontsize": 8,
        "figure.facecolor": FIG["bg"], "axes.facecolor": FIG["bg"], "savefig.facecolor": FIG["bg"],
        "savefig.dpi": 170, "figure.dpi": 100,
        "hatch.color": DAY["titanium"],
    })
    return plt


# Graphviz: pass these as graph_attr / node_attr / edge_attr, or write them into DOT.
GV_FONT = "Instrument Sans"
GV_GRAPH = {"bgcolor": FIG["bg"], "fontname": GV_FONT, "fontsize": "11", "fontcolor": FIG["text"],
            "pad": "0.25", "nodesep": "0.35", "ranksep": "0.45"}
GV_NODE = {"shape": "box", "style": "rounded,filled", "fillcolor": FIG["node"], "color": FIG["node_line"],
           "penwidth": "1", "fontname": GV_FONT, "fontsize": "10", "fontcolor": FIG["text"], "margin": "0.14,0.07"}
GV_EDGE = {"color": FIG["edge"], "fontname": GV_FONT, "fontsize": "9", "fontcolor": DAY["muted"],
           "arrowsize": "0.7", "penwidth": "1"}
GV_GROUP = {  # fill for a node or cluster by meaning
    "host": FIG["group_host"], "active": FIG["group_active"], "wait": FIG["group_wait"],
    "power": FIG["group_power"], "fault": FIG["group_fault"], "default": FIG["node"],
}
GV_EDGE_KIND = {"data": FIG["data"], "power": FIG["power"], "default": FIG["edge"]}


def gv_dot_header(name="G", kind="digraph", **extra):
    """DOT text opening a graph in the Turned style."""
    g = {**GV_GRAPH, **extra}
    a = lambda d: ", ".join(f'{k}="{v}"' for k, v in d.items())
    return f'{kind} {name} {{\n  graph [{a(g)}];\n  node [{a(GV_NODE)}];\n  edge [{a(GV_EDGE)}];\n'

# ---------------------------------------------------------------- ornament


def rings_svg(cx, cy, r_max, step=5, stroke="#F3F3F1", boss=None, boss_r=22, width=0.6):
    """Lathe-facing rings: concentric circles, alternating opacity, optional violet boss.
    Only on covers, plates and splash screens; never behind running text."""
    out = []
    r, i = step + 3, 0
    while r < r_max:
        op = 0.12 + 0.18 * (i % 2)
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{stroke}" stroke-width="{width}" opacity="{op:.2f}"/>')
        r += step; i += 1
    if boss:
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{boss_r}" fill="{boss}"/>')
    return "".join(out)

# ---------------------------------------------------------------- CSS


def css():
    def block(sel, p, scheme):
        v = "\n".join(f"  --{k.replace('_', '-')}:{c};" for k, c in p.items())
        return f"{sel}{{\n  color-scheme:{scheme};\n{v}\n}}"
    night = (".night-red{\n  color-scheme:dark;\n"
             + "".join(f"  --{k}:#000000;\n" for k in ("bg", "panel", "raised", "gunmetal", "well", "on-accent"))
             + "".join(f"  --{k}:#FF3B30;\n" for k in ("ink", "muted", "faint", "accent", "titanium", "ok", "warn", "bad"))
             + "".join(f"  --{k}:#5A120D;\n" for k in ("line", "accent-soft", "ok-soft", "warn-soft", "bad-soft"))
             + "}")
    shape = (f":root{{\n  --font:{FONT};\n  --mono:{MONO};\n  --r:{SHAPE['r_card']}px; --r-sm:{SHAPE['r_tile']}px; "
             f"--r-xs:{SHAPE['r_field']}px; --r-btn:{SHAPE['r_button']}px;\n  --gap:16px; --max:{SHAPE['content_max']}px;\n}}")
    return ("/* Canopus \"Turned\" tokens (D118). Generated by tools/style/turned.py - edit there, not here.\n"
            "   Day = bead-blast; Night/Dark = gunmetal; apps' Red = the gunmetal layout under a #B80000 multiply layer (D7);\n"
            "   .night-red = red #FF3B30 on black for pages and documents. */\n"
            + shape + "\n" + block(":root,html[data-theme=day]", DAY, "light") + "\n"
            + block("html[data-theme=night],html[data-theme=dark],html[data-theme=red]", DARK, "dark") + "\n" + night + "\n")


def fonts_css(prefix="fonts/"):
    lines = ["/* Instrument Sans (text, numbers), Inter (fills in ′ ″ µ ±), JetBrains Mono (code). Bundled, SIL OFL 1.1. */"]
    for w in (400, 500, 600, 700):
        lines.append(f"@font-face{{font-family:'Instrument Sans';font-style:normal;font-weight:{w};font-display:swap;src:url({prefix}instrument-sans-latin-{w}-normal.woff2) format('woff2')}}")
    lines.append(f"@font-face{{font-family:'Instrument Sans';font-style:italic;font-weight:400;font-display:swap;src:url({prefix}instrument-sans-latin-400-italic.woff2) format('woff2')}}")
    for w in (400, 500, 600, 700):
        lines.append(f"@font-face{{font-family:'Inter';font-style:normal;font-weight:{w};font-display:swap;src:url({prefix}inter-latin-{w}-normal.woff2) format('woff2')}}")
    for w in (400, 500, 700):
        lines.append(f"@font-face{{font-family:'JetBrains Mono';font-style:normal;font-weight:{w};font-display:swap;src:url({prefix}jetbrains-mono-latin-{w}-normal.woff2) format('woff2')}}")
    return "\n".join(lines) + "\n"


def tokens():
    return {"name": "Turned", "decision": "D118", "day": DAY, "dark": DARK, "night": NIGHT, "figure": FIG,
            "series": SERIES, "pass": PASS, "fail": FAIL, "type": TYPE, "shape": SHAPE,
            "font_stack": FONT, "mono_stack": MONO}


def main():
    rows, bad = check()
    for name, fg, bg, r in rows:
        if r < 4.5:
            print(f"FAIL {name}: {fg} on {bg} = {r:.2f}")
    print(f"contrast: {len(rows) - bad}/{len(rows)} pairs at 4.5 : 1 or more")
    if "--check" in sys.argv:
        sys.exit(1 if bad else 0)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "tokens.json").write_text(json.dumps(tokens(), indent=2) + "\n", encoding="utf-8")
    (OUT / "turned.css").write_text(css(), encoding="utf-8")
    (OUT / "fonts.css").write_text(fonts_css(), encoding="utf-8")
    print("wrote", OUT / "tokens.json", OUT / "turned.css", OUT / "fonts.css")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
