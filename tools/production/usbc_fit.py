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

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "style"))
import turned as T                                  # noqa: E402

plt = T.mpl()                                       # Canopus "Turned" style (D118)
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle   # noqa: E402

PCB = os.path.join(ROOT, "hardware", "electronics", "mainboard", "st-501.kicad_pcb")
OUT = os.path.join(ROOT, "docs", "img", "08-usbc-fit")

BOARD_FACE_TO_BEZEL_OUT = 9.0        # parts_misc: BOARD_X = BODY_X_MIN + 5, bezel outer = BODY_X_MIN - 1 - 3
BEZEL_T = 3.0
BEZEL_OPENING = (10.0, 4.6, 2.2)     # w, h, corner radius (ST-315 rev C)

# Turned colours: the recommended socket (the change) violet, the rest gunmetal / titanium / steel, bezel opening bronze
VIOLET, GUN, TI, STEEL, INK = T.DAY["accent"], T.DAY["gunmetal"], T.DAY["titanium"], T.DAY["line"], T.DAY["ink"]
MUTED, BRONZE, BEAD = T.DAY["muted"], T.DAY["warn"], T.DAY["bg"]

# Candidate receptacles: name -> dict(court=(w, h) courtyard on the board, body=(w, h) seal outline seen from the front,
# height above board, pads=[(x, y, w, h)], holes=[(x, y, d)], colour). Filled from the datasheets read on 6 Dec 2026.
def _gct_pads():
    pads = [(-2.75 + 0.5 * k, -1.30, 0.30, 0.90) for k in range(12)] + [(-2.75 + 0.5 * k, 1.30, 0.30, 0.90) for k in range(12)]
    pads += [(sx * 2.40, sy * 2.15, 1.35, 1.10) for sx in (-1, 1) for sy in (-1, 1)]        # plated shell slots (copper)
    return pads


def _shouhan_pads():
    pads = [(-3.0 + 0.8 * k, -0.80, 0.35, 1.10) for k in range(8)] + [(-2.6 + 0.8 * k, 0.80, 0.35, 1.10) for k in range(8)]
    pads += [(sx * 4.90, 0.0, 0.90, 1.70) for sx in (-1, 1)]
    return pads


CANDIDATES = {
    "Recommended: GCT USB4725-03-C + gasket USBTJ-04 (IP67, 6.55 mm)": dict(
        court=(11.90, 6.10), pads=_gct_pads(), holes=[(-3.75, 0.0, 0.55), (3.75, 0.0, 0.55)], colour=VIOLET,
        opening=(9.14, 3.36, 1.43),
        caption="Same shell slots and pegs as today's socket; 24 pads at 0.50\npitch (rows 2.60 apart) instead of 16 at 0.79. "
                "Body 11.40 x 5.60.\nSame footprint: Amphenol LTW UC-00PFFT-QF7001, Kycon\nKUSBV67X-SMT-CS-24-BTR, Stewart SS-52400-012"),
    "Alternative: SHOU HAN TYPE-C 16PFS LTH7.45 IPX8 (LCSC C3020055, 7.45 mm)": dict(
        court=(10.60, 5.00), pads=_shouhan_pads(), colour=T.DAY["muted"], opening=(10.0, 4.2, 2.0),
        caption="16 pads at 0.80 pitch, 2 slots on 9.80 centres. Radial ring\n10.04 x 4.26 seals in a bezel bore (size not given).\n"
                "Rated 3.0 A: no margin on port A. Body outline not\ngiven: ring outline + 0.3 mm shown"),
}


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


def section(ax):
    """Side section through one port: board face at height 0, bezel inner face at 6.0, outer face at 9.0."""
    ax.set_title("GCT USB4725 in the bezel: section (heights above the board\nface; today's socket is 10.5 tall, 1.5 proud of the bezel)", fontsize=8.5)
    inner, outer = BOARD_FACE_TO_BEZEL_OUT - BEZEL_T, BOARD_FACE_TO_BEZEL_OUT
    ax.add_patch(Rectangle((-14, -1.6), 28, 1.6, fc=TI, ec=GUN, lw=0.5))
    ax.text(-13.5, -0.8, "ST-501 (1.6 mm)", fontsize=6, va="center")
    # bezel with the production opening, the plug counterbore and the seal face
    for x0, x1 in ((-14, -4.57), (4.57, 14)):
        ax.add_patch(Rectangle((x0, inner), x1 - x0, outer - inner - 1.0, fc=STEEL, ec="none"))
    for x0, x1 in ((-14, -7.0), (7.0, 14)):
        ax.add_patch(Rectangle((x0, outer - 1.0), x1 - x0, 1.0, fc=STEEL, ec="none"))
    ax.text(9.5, inner + 0.9, "ST-315 bezel\n3.0 mm", fontsize=6)
    ax.annotate("1.0 deep plug counterbore\n(proposed)", xy=(-5.5, outer - 0.5), xytext=(-13.5, outer + 1.8), fontsize=6,
                arrowprops=dict(arrowstyle="->", lw=0.6))
    # GCT USB4725: body to the shoulder at 5.05, nose 8.94 wide to 6.55, gasket 1.50 on the shoulder compressed to 0.95
    ax.add_patch(Rectangle((-5.70, 0), 11.40, 5.05, fill=False, ec=VIOLET, lw=1.2))
    ax.add_patch(Rectangle((-4.47, 5.05), 8.94, 1.50, fill=False, ec=VIOLET, lw=1.2))
    for x0 in (-5.32, 4.47):
        ax.add_patch(Rectangle((x0, 5.05), 0.85, inner - 5.05, color=VIOLET))
    ax.annotate("gasket USBTJ-04, 1.50 free,\npressed to 0.95 by the bezel\ninner face (0.55 = 37 %)", xy=(5.0, 5.5),
                xytext=(6.0, 2.0), fontsize=6, arrowprops=dict(arrowstyle="->", lw=0.6))
    ax.annotate("", xy=(0, 6.55), xytext=(0, outer), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text(0.3, 7.7, "2.45 recess", fontsize=6)
    for h, lab in ((inner, "6.0 inner face"), (outer, "9.0 outer face"), (5.05, "5.05 shoulder")):
        ax.axhline(h, color=TI, lw=0.5, ls=":")
        ax.text(14.2, h, lab, fontsize=5.5, va="center", color=MUTED)
    ax.set_xlim(-14, 19)
    ax.set_ylim(-2, 13)
    ax.set_aspect("equal")
    ax.tick_params(labelsize=6)
    ax.set_xlabel("mm across the port", fontsize=6)


def main():
    fps = footprints()
    j = {f["ref"]: f for f in fps}
    jx = [(j["J3"]["x"], j["J3"]["y"], "J3 port A"), (j["J4"]["x"], j["J4"]["y"], "J4 port B")]
    names = list(CANDIDATES)
    n = max(1, len(names))
    fig, axes = plt.subplots(1, n + 2, figsize=(5.0 * (n + 2), 5.6), dpi=150,
                             gridspec_kw=dict(width_ratios=[1] * (n + 1) + [0.8]))
    win = (53.0, 85.0, 105.0, 131.0)    # x0, x1, y0, y1 in board coordinates (board edge at y = 130)

    def base(ax, title):
        ax.set_title(title, fontsize=8.5)
        ax.add_patch(Rectangle((50, 70), 100, 60, fill=False, ec=GUN, lw=1.2))
        for f in fps:
            if f["ref"] in ("J3", "J4"):
                continue
            inwin = win[0] - 6 < f["x"] < win[1] + 6 and win[2] - 6 < f["y"] < win[3] + 6
            if not inwin:
                continue
            for (a, b) in f["segs"]:
                ax.plot([a[0], b[0]], [a[1], b[1]], color=MUTED if f["layer"] == "F" else TI,
                        lw=0.8, ls="-" if f["layer"] == "F" else "--")
            if f["segs"] and f["layer"] == "F":
                ax.text(f["x"], f["y"], f["ref"], fontsize=5, ha="center", va="center", color=MUTED, clip_on=True)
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
            ax.plot([a[0] + dx, b[0] + dx], [a[1] + dy, b[1] + dy], color=GUN, lw=1.4)
        opening(ax, x, y, *BEZEL_OPENING, BRONZE)
        ax.text(x, y - 4.2, lab, fontsize=6, ha="center", color=GUN)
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
                opening(ax, cx, cy, *c["opening"], BRONZE)
            ax.text(cx, cy - h / 2 - 0.6, lab, fontsize=6, ha="center", color=c["colour"])
        if c.get("caption"):
            ax.text(win[0] + 0.5, win[3] - 0.5, c["caption"], fontsize=6, va="bottom", wrap=True,
                    bbox=dict(fc=T.FIG["bg"], ec=STEEL, lw=0.5, pad=2.5))
    section(axes[-1])
    fig.suptitle("ST-501 front face around the USB-C sockets: today's socket and two sealed candidates", x=0.01, ha="left", fontsize=11,
                 weight=600)
    fig.text(0.01, 0.915, "Courtyards from st-501.kicad_pcb: solid grey = front face, dashed = inner face; dotted bronze = bezel "
             "opening; violet = recommended socket.", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT + ".png")
    fig.savefig(OUT + ".svg")
    print("wrote", OUT + ".png")


if __name__ == "__main__":
    main()
