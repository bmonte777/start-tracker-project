"""Canopus - Phase 8, D89: fit of sealed USB-C receptacles on ST-501 and in the bezel ST-315.

Reads the ST-501 layout (hardware/electronics/mainboard/st-501.kicad_pcb) and draws, around J3 (port A) and J4 (port B):
  - every footprint courtyard on the front face (solid) and the inner face (dashed), from the board file;
  - the courtyard of today's GT-USB-7051A and of each candidate sealed receptacle (CANDIDATES below);
  - the bezel opening and, in a side section, the board, bezel and socket heights.
Writes docs/img/08-usbc-fit.png (and .svg). Nothing on the board is changed: this is the picture shown before the change (D89).

Run:  python3 tools/production/usbc_fit.py
"""
import math
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                     # noqa: E402
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle   # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PCB = os.path.join(ROOT, "hardware", "electronics", "mainboard", "st-501.kicad_pcb")
OUT = os.path.join(ROOT, "docs", "img", "08-usbc-fit")

BOARD_FACE_TO_BEZEL_OUT = 9.0        # parts_misc: BOARD_X = BODY_X_MIN + 5, bezel outer = BODY_X_MIN - 1 - 3
BEZEL_T = 3.0
BEZEL_OPENING = (10.0, 4.6, 2.2)     # w, h, corner radius (ST-315 rev C)

# Candidate receptacles: name -> dict(court=(w, h) courtyard on the board, body=(w, h) seal outline seen from the front,
# height above board, pads=[(x, y, w, h)], holes=[(x, y, d)], colour). Filled from the datasheets read on 6 Dec 2026.
CANDIDATES = {}


def footprints():
    t = open(PCB).read()
    idx = [m.start() for m in re.finditer(r'\n\t\(footprint "', t)] + [len(t)]
    out = []
    for a, b in zip(idx, idx[1:]):
        s = t[a:b]
        layer = re.search(r'\(layer "([^"]+)"\)', s).group(1)
        at = re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', s)
        ref = re.search(r'\(property "Reference" "([^"]+)"', s).group(1)
        x0, y0, rot = float(at.group(1)), float(at.group(2)), float(at.group(3) or 0)
        segs = []
        c, sn = math.cos(math.radians(-rot)), math.sin(math.radians(-rot))

        def tr(u, v):
            return (x0 + u * c - v * sn, y0 + u * sn + v * c)
        for blk in re.split(r"\(fp_", s)[1:]:
            lay = re.search(r'\(layer "([FB])\.CrtYd"\)', blk)
            if not lay:
                continue
            st = re.search(r"\(start ([-\d.]+) ([-\d.]+)\)", blk)
            en = re.search(r"\(end ([-\d.]+) ([-\d.]+)\)", blk)
            if not (st and en):
                continue
            u0, v0, u1, v1 = float(st.group(1)), float(st.group(2)), float(en.group(1)), float(en.group(2))
            if blk.startswith("line"):
                segs.append([tr(u0, v0), tr(u1, v1)])
            elif blk.startswith("rect"):
                P = [tr(u0, v0), tr(u1, v0), tr(u1, v1), tr(u0, v1), tr(u0, v0)]
                segs += [[P[i], P[i + 1]] for i in range(4)]
        out.append(dict(ref=ref, layer=layer[0], x=x0, y=y0, rot=rot, segs=segs))
    return out


def main():
    fps = footprints()
    j = {f["ref"]: f for f in fps}
    jx = [(j["J3"]["x"], j["J3"]["y"], "J3 port A"), (j["J4"]["x"], j["J4"]["y"], "J4 port B")]
    names = list(CANDIDATES)
    n = max(1, len(names))
    fig, axes = plt.subplots(1, n + 1, figsize=(5.2 * (n + 1), 6.2), dpi=150)
    if n + 1 == 1:
        axes = [axes]
    win = (53.0, 85.0, 105.0, 131.0)    # x0, x1, y0, y1 in board coordinates (board edge at y = 130)

    def base(ax, title):
        ax.set_title(title, fontsize=9)
        ax.add_patch(Rectangle((50, 70), 100, 60, fill=False, ec="#444", lw=1.2))
        for f in fps:
            if f["ref"] in ("J3", "J4"):
                continue
            inwin = win[0] - 6 < f["x"] < win[1] + 6 and win[2] - 6 < f["y"] < win[3] + 6
            if not inwin:
                continue
            for (a, b) in f["segs"]:
                ax.plot([a[0], b[0]], [a[1], b[1]], color="#1f6fb4" if f["layer"] == "F" else "#999",
                        lw=0.8, ls="-" if f["layer"] == "F" else "--")
            if f["segs"] and f["layer"] == "F":
                ax.text(f["x"], f["y"], f["ref"], fontsize=5, ha="center", va="center", color="#1f6fb4", clip_on=True)
        ax.set_xlim(win[0], win[1])
        ax.set_ylim(win[3], win[2])
        ax.set_aspect("equal")
        ax.tick_params(labelsize=6)
        ax.set_xlabel("board x, mm (front face seen from the front)", fontsize=6)

    def opening(ax, x, y, w, h, r, col):
        ax.add_patch(FancyBboxPatch((x - w / 2 + r, y - h / 2 + r), w - 2 * r, h - 2 * r,
                                    boxstyle=f"round,pad={r}", fill=False, ec=col, lw=1.0, ls=":"))

    ax = axes[0]
    base(ax, "Today: GT-USB-7051A (10.5 mm tall, open)")
    for (x, y, lab) in jx:
        for (a, b) in j["J3"]["segs"]:
            dx, dy = x - j["J3"]["x"], y - j["J3"]["y"]
            ax.plot([a[0] + dx, b[0] + dx], [a[1] + dy, b[1] + dy], color="#c0392b", lw=1.4)
        opening(ax, x, y, *BEZEL_OPENING, "#e8a23a")
        ax.text(x, y - 4.2, lab, fontsize=6, ha="center", color="#c0392b")
    for k, name in enumerate(names, 1):
        c = CANDIDATES[name]
        ax = axes[k]
        base(ax, name)
        for (x, y, lab) in jx:
            dx, dy = c.get("offset", (0.0, 0.0))
            cx, cy = x + dx, y + dy
            w, h = c["court"]
            ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fill=False, ec=c["colour"], lw=1.4))
            for (px, py, pw, ph) in c.get("pads", []):
                ax.add_patch(Rectangle((cx + px - pw / 2, cy + py - ph / 2), pw, ph, color=c["colour"], alpha=0.5, lw=0))
            for (hx, hy, hd) in c.get("holes", []):
                ax.add_patch(Circle((cx + hx, cy + hy), hd / 2, fill=False, ec=c["colour"], lw=0.8))
            if "opening" in c:
                opening(ax, cx, cy, *c["opening"], "#e8a23a")
            ax.text(cx, cy - h / 2 - 0.6, lab, fontsize=6, ha="center", color=c["colour"])
        if c.get("caption"):
            ax.text(win[0] + 0.5, win[3] - 0.5, c["caption"], fontsize=6, va="bottom", wrap=True)
    fig.suptitle("ST-501 front face around the USB-C sockets: courtyards from st-501.kicad_pcb (blue = front face, grey dashed = "
                 "inner face); dotted amber = bezel opening", fontsize=8)
    fig.tight_layout()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT + ".png")
    fig.savefig(OUT + ".svg")
    print("wrote", OUT + ".png")


if __name__ == "__main__":
    main()
