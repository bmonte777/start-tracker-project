"""Small drawing kit for the hand-placed Canopus figures (boxes, groups, arrows, dimensions) in the "Turned" style (D118).

Coordinates are figure units (1 unit = 1/80 in), x to the right, y downwards, origin top left, so a layout can be
read straight off a sketch. Colours and fonts come from tools/style/turned.py only.

    import turned_draw as D
    fig, ax = D.canvas(672, 360)
    D.title(ax, "Finding stated as a sentence")
    D.box(ax, 21, 60, 120, 42, "Name", "detail", kind="active")
    D.arrow(ax, [(141, 81), (200, 81)], label="label")
    D.save(fig, "docs/img/xx-name")            # writes .svg and .png
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "style"))
import turned as T  # noqa: E402

plt = T.mpl()
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle  # noqa: E402,F401
from matplotlib.path import Path  # noqa: E402

UNIT = 80.0                 # units per inch
INK, MUTED, LINE = T.FIG["text"], T.DAY["muted"], T.FIG["node_line"]
VIOLET, BRONZE = T.FIG["data"], T.FIG["power"]
# kind -> (fill, outline, line width, dash)
KIND = {
    "default": (T.FIG["node"], LINE, 0.8, "-"),
    "active": (T.GV_GROUP["active"], VIOLET, 1.3, "-"),
    "host": (T.GV_GROUP["host"], LINE, 0.8, "-"),
    "wait": (T.GV_GROUP["wait"], LINE, 0.9, (0, (4, 2.5))),
    "power": (T.GV_GROUP["power"], BRONZE, 0.9, "-"),
    "fault": (T.GV_GROUP["fault"], T.FAIL, 1.3, "-"),
    "plain": (T.FIG["bg"], LINE, 0.8, "-"),
}
EDGE = {"default": T.FIG["edge"], "data": VIOLET, "power": BRONZE}


def canvas(w, h):
    T.install_fonts()
    fig = plt.figure(figsize=(w / UNIT, h / UNIT))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.grid(False)
    return fig, ax


def text(ax, x, y, s, size=9, color=INK, weight=400, ha="left", va="center", **kw):
    return ax.text(x, y, s, fontsize=size, color=color, weight=weight, ha=ha, va=va, linespacing=1.35, **kw)


def title(ax, s, sub=None, x=21, y=20):
    text(ax, x, y, s, size=12, weight=600, va="center")
    if sub:
        text(ax, x, y + 19, sub, size=9.5, color=MUTED)


def box(ax, x, y, w, h, name, detail=None, kind="default", align="left", pad=12, r=6, name_size=10, detail_size=9.5):
    """Rounded node: name (600) then detail lines (muted). align 'left' or 'center'."""
    fc, ec, lw, ls = KIND[kind]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, ls=ls))
    tx = x + pad if align == "left" else x + w / 2
    ha = "left" if align == "left" else "center"
    if detail:
        k = UNIT / 72                                   # units per point
        lines = detail.count("\n") + 1
        lh = detail_size * 1.3 * k                      # detail line height
        block = name_size * k + 4 + lh * lines
        y0 = y + (h - block) / 2 + name_size * k / 2
        text(ax, tx, y0, name, size=name_size, weight=600, ha=ha)
        if lines == 1:
            ax.text(tx, y0 + name_size * k / 2 + 4 + lh / 2, detail, fontsize=detail_size, color=MUTED, ha=ha, va="center")
        else:
            ax.text(tx, y0 + name_size * k / 2 + 3, detail, fontsize=detail_size, color=MUTED, ha=ha, va="top", linespacing=1.3)
    elif name:
        text(ax, tx, y + h / 2, name, size=name_size, weight=600, ha=ha)
    return (x, y, w, h)


def group(ax, x, y, w, h, label, kind="host", r=8):
    fc, ec, lw, ls = KIND[kind]
    if kind == "host":
        ec = T.DAY["line"]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, ls=ls, zorder=0))
    if label:
        text(ax, x + 14, y + 16, label, size=10.5, weight=600)


def arrow(ax, pts, both=False, kind="default", label=None, at=None, ha="left", va="center", lw=None, head=True, color=None):
    col = color or EDGE[kind]
    lw = lw or (1.6 if kind != "default" else 0.9)
    style = ("<|-|>" if both else "-|>") if head else "-"
    path = Path(pts, [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1))
    ax.add_patch(FancyArrowPatch(path=path, arrowstyle=style, mutation_scale=9, lw=lw, color=col, shrinkA=0, shrinkB=0,
                                 joinstyle="miter", capstyle="butt"))
    if label:
        lx, ly = at if at else ((pts[0][0] + pts[-1][0]) / 2, (pts[0][1] + pts[-1][1]) / 2 - 8)
        text(ax, lx, ly, label, size=9, color=col if kind != "default" else MUTED, ha=ha, va=va)


def dim(ax, p, q, label, at, ha="left"):
    """Dimension line with arrows both ends, in ink."""
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="<|-|>", mutation_scale=7, lw=0.8, color=INK, shrinkA=0, shrinkB=0))
    text(ax, at[0], at[1], label, size=9.5, ha=ha)


def line(ax, pts, color=None, lw=0.7, ls="-"):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color or T.DAY["titanium"], lw=lw, ls=ls, solid_capstyle="butt")


def save(fig, stem, svg=True):
    """Write <stem>.png (170 dpi) and, for diagrams, <stem>.svg. stem is relative to the repo root."""
    path = os.path.join(ROOT, stem)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path + ".png", dpi=170)
    if svg:
        fig.savefig(path + ".svg")
    plt.close(fig)
    print("wrote", stem + (".png, .svg" if svg else ".png"))
