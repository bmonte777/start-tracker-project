"""A4 drawings, one part per sheet, ISO first-angle projection. Writes PDF per part + combined set with index.

Views: FRONT (seen from -Y; X right, Z up) top-left; PLAN (from +Z; X right, Y up) below it; LEFT view
(from -X; -Y right, Z up) to the right of the front view (first-angle placement). Feature positions are given
in a hole/feature table from datum O, marked on every view.
"""
from __future__ import annotations
import io, math, os, datetime
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon as MPoly, Circle as MCircle
from build123d import Pos, Rot, Compound

from . import params as P
from .core import REGISTRY, part_mass
from . import render as R

A4 = (297.0, 210.0)
FRAME = (20.0, 10.0, 287.0, 200.0)
TB = (107.0, 10.0, 287.0, 44.0)
PANEL = (199.0, 44.0, 287.0, 200.0)
VIEWS = (22.0, 46.0, 197.0, 198.0)
SCALES = [5, 2, 1, 0.5, 0.4, 0.25, 0.2]
SCALE_TXT = {5: "5:1", 2: "2:1", 1: "1:1", 0.5: "1:2", 0.4: "1:2.5", 0.25: "1:4", 0.2: "1:5"}
VIEWDEF = {"front": ((0, -1, 0), (0, 0, 1)), "top": ((0, 0, 1), (0, 1, 0)), "left": ((-1, 0, 0), (0, 0, 1))}
LW_VIS, LW_HID, LW_THIN = 0.45, 0.2, 0.18

# Sheet frame and title block in the Canopus "Turned" style (D118, tools/style/turned.py): Instrument Sans with Inter
# filling in the glyphs it lacks, ink lines, muted labels, a small Canopus wordmark, violet only for a revised part's
# revision. View geometry, dimensions, tolerances and part data are drawn as before.
INK, MUTED, LINE, VIOLET = "#23262A", "#53585E", "#BEC2C6", "#5B3F9E"
_FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "docs", "style", "turned", "fonts")
_RC = {"font.family": ["Instrument Sans", "Inter", "DejaVu Sans"], "text.color": INK, "pdf.fonttype": 42}


def _fonts():
    from matplotlib import font_manager
    known = {f.fname for f in font_manager.fontManager.ttflist}
    for f in sorted(os.listdir(_FONT_DIR)) if os.path.isdir(_FONT_DIR) else []:
        fp = os.path.join(_FONT_DIR, f)
        if f.endswith(".ttf") and fp not in known and not f.startswith("jetbrains"):
            font_manager.fontManager.addfont(fp)


def _wordmark(ax, x, y, size=6.6):
    """Small Canopus wordmark: three lathe rings round a solid boss, then the name. (x, y) = left baseline, mm."""
    r0 = size * 0.19
    cx, cy = x + r0, y + size * 0.13
    for k, rr in enumerate((r0, r0 * 0.72, r0 * 0.46)):
        ax.add_patch(MCircle((cx, cy), rr, fill=False, lw=0.25, color=INK))
    ax.add_patch(MCircle((cx, cy), r0 * 0.24, fill=True, lw=0, color=INK))
    ax.text(x + 2 * r0 + 1.0, y, "Canopus", fontsize=size, fontweight=600, color=INK, va="baseline")

# per-part drawing options: datum and view set
OPTS = {
    "ST-310": dict(views=("front", "top"), datum="bbox"),
    "ST-311": dict(views=("front", "top", "left"), datum="bbox"),
    "ST-319": dict(views=("top", "front"), datum="bbox"),
    "ST-324": dict(views=("top",), datum="bbox"),
    "ST-323": dict(views=("top",), datum="bbox"),
    "ST-325": dict(views=("front",), datum="bbox"),
    "ST-327": dict(views=("left",), datum="bbox"),
    "ST-328": dict(views=("front",), datum="bbox"),
    "ST-610": dict(views=("top",), datum="bbox"),
    "ST-303": dict(views=("front", "top"), datum="origin", section=True),
    "ST-208": dict(views=("front", "top"), datum="origin", section=True),
    "ST-215": dict(views=("front", "top"), datum="origin", section=True),
    "ST-211": dict(views=("front", "top"), datum="origin", section=True),
    "ST-210": dict(views=("front", "top"), datum="origin", section=True),
    "ST-212": dict(views=("front", "top"), datum="origin"),
    "ST-216": dict(views=("front", "top"), datum="origin"),
    "ST-207": dict(views=("front", "top", "left"), datum="origin"),
    "ST-316": dict(views=("front", "top"), datum="origin"),
    "ST-320": dict(views=("front", "top", "left"), datum="origin"),
    "ST-322": dict(views=("front", "top"), datum="origin"),
    "ST-606": dict(views=("front", "top"), datum="origin"),
    "ST-611": dict(views=("front", "top", "left"), datum="origin"),
}


def _proj(shape, view):
    d, up = VIEWDEF[view]
    org = tuple(5000 * v for v in d)
    vis, hid = shape.project_to_viewport(org, up, (0, 0, 0))
    return vis, hid


def _edge_pts(e, n=24):
    try:
        if e.geom_type.name == "LINE":
            a, b = e.start_point(), e.end_point()
            return np.array([[a.X, a.Y], [b.X, b.Y]])
    except Exception:
        pass
    pts = [e.position_at(t) for t in np.linspace(0, 1, n)]
    return np.array([[p.X, p.Y] for p in pts])


def _bb2(edges):
    allp = np.vstack([_edge_pts(e, 8) for e in edges]) if edges else np.zeros((1, 2))
    return allp.min(axis=0), allp.max(axis=0)


def _arrow(ax, x0, y0, x1, y1, txt, off=6.0, fs=6.5, ext=None):
    """Linear dimension between (x0,y0)-(x1,y1) in paper mm, drawn offset `off` along the normal."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if L < 1e-6:
        return
    nx, ny = -dy / L, dx / L
    a = (x0 + nx * off, y0 + ny * off)
    b = (x1 + nx * off, y1 + ny * off)
    for (px, py), (qx, qy) in [((x0, y0), a), ((x1, y1), b)]:
        ax.plot([px + nx * 1.0, qx + nx * 1.5], [py + ny * 1.0, qy + ny * 1.5], color="k", lw=LW_THIN)
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="<|-|>", lw=LW_THIN, color="k",
                                                    shrinkA=0, shrinkB=0, mutation_scale=5))
    ang = math.degrees(math.atan2(dy, dx))
    if ang > 90 or ang < -90:
        ang += 180
    ax.text((a[0] + b[0]) / 2 + nx * 1.6, (a[1] + b[1]) / 2 + ny * 1.6, txt, fontsize=fs, rotation=ang,
            ha="center", va="center", bbox=dict(fc="white", ec="none", pad=0.2))


def _fmt(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def _section_fill(ax, shape, view, plane_y, tf):
    """Hatch the faces of `shape` lying on the cut plane Y = plane_y (front view)."""
    for f in shape.faces():
        try:
            c = f.center()
            n = f.normal_at(c)
        except Exception:
            continue
        if abs(abs(n.Y) - 1) > 1e-3 or abs(c.Y - plane_y) > 1e-3:
            continue
        for wi, w in enumerate([f.outer_wire()] + list(f.inner_wires())):
            pts = []
            for e in w.order_edges() if hasattr(w, "order_edges") else w.edges():
                for t in np.linspace(0, 1, 16):
                    p = e.position_at(t)
                    pts.append(tf(p.X, p.Z))
            pts = np.array(pts)
            if wi == 0:
                ax.add_patch(MPoly(pts, closed=True, fc="none", ec="0.35", hatch="////", lw=0.05))
            else:
                ax.add_patch(MPoly(pts, closed=True, fc="white", ec="none"))


def draw_part(pd, out_dir, sheet_no, sheet_total, iso_png=None):
    opt = OPTS.get(pd.pid, {})
    views = opt.get("views", pd.views if pd.views else ("front", "top", "left"))
    shape = pd.get()
    bb = shape.bounding_box()
    datum = opt.get("datum", "bbox")
    if datum == "bbox":
        d0 = (bb.min.X, bb.min.Y, bb.min.Z)
    else:
        d0 = (0.0, 0.0, 0.0)
    sh = shape.moved(Pos(-d0[0], -d0[1], -d0[2]))
    bb = sh.bounding_box()
    ext = {"front": (bb.size.X, bb.size.Z), "top": (bb.size.X, bb.size.Y), "left": (bb.size.Y, bb.size.Z)}
    W = VIEWS[2] - VIEWS[0] - 6
    H = VIEWS[3] - VIEWS[1] - 10
    G2 = opt.get("gap", 20.0)                  # paper gap between views, mm

    def fit(vs):
        v0 = vs[0]
        best = None
        for sc in [x for x in SCALES if x <= opt.get("max_scale", 99)]:
            w = ext[v0][0] * sc + (G2 + ext["left"][0] * sc if "left" in vs else 0)
            others = [v for v in vs[1:] if v in ("top", "front")]
            h = ext[v0][1] * sc + sum(G2 + ext[v][1] * sc for v in others)
            if w <= W and h <= H:
                best = sc
                break
        return best or SCALES[-1]

    s = fit(views)
    if "left" in views and len(views) == 3:
        alt = tuple(v for v in views if v != "left")
        if fit(alt) >= 2 * s:
            views, s = alt, fit(alt)
    _fonts()
    plt.rcParams.update(_RC)
    fig = plt.figure(figsize=(A4[0] / 25.4, A4[1] / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, A4[0])
    ax.set_ylim(0, A4[1])
    ax.set_aspect("equal")
    ax.axis("off")
    # frame and title block
    ax.add_patch(Rectangle((FRAME[0], FRAME[1]), FRAME[2] - FRAME[0], FRAME[3] - FRAME[1], fill=False, lw=0.7, ec=INK))
    ax.add_patch(Rectangle((TB[0], TB[1]), TB[2] - TB[0], TB[3] - TB[1], fill=False, lw=0.6, ec=INK))
    ax.plot([PANEL[0], PANEL[0]], [PANEL[1], PANEL[3]], color=INK, lw=0.4)
    # place views
    origin = {}
    x_left = VIEWS[0] + 8
    y_top = VIEWS[3] - 8
    v0 = views[0]
    origin[v0] = (x_left, y_top - ext[v0][1] * s)
    yb = origin[v0][1]
    for v in views[1:]:
        if v in ("top", "front"):
            origin[v] = (x_left, yb - G2 - ext[v][1] * s)
            yb = origin[v][1]
        elif v == "left":
            origin[v] = (x_left + ext[v0][0] * s + G2, origin[v0][1])
    section = opt.get("section", False)
    for v in views:
        ox, oy = origin[v]
        vis, hid = _proj(sh, v)
        mn, mx = _bb2(vis)
        # map view coords so that the view's min corner sits at the origin
        tf = (lambda ox, oy, mn: (lambda x, y: (ox + (x - mn[0]) * s, oy + (y - mn[1]) * s)))(ox, oy, mn)
        if section and v == "front":
            ymid = (bb.min.Y + bb.max.Y) / 2
            from .core import box as _box
            cut = sh & _box(bb.min.X - 5, bb.max.X + 5, ymid, bb.max.Y + 5, bb.min.Z - 5, bb.max.Z + 5)
            vis, hid = _proj(cut, v)
            mn2, _ = _bb2(vis)
            tf = (lambda ox, oy, mn: (lambda x, y: (ox + (x - mn[0]) * s, oy + (y - mn[1]) * s)))(ox, oy, mn)
            _section_fill(ax, cut, v, ymid, lambda X, Z: tf(X, Z))
            hid = []
        for e in hid:
            p = _edge_pts(e)
            q = np.array([tf(*xy) for xy in p])
            ax.plot(q[:, 0], q[:, 1], color="0.45", lw=LW_HID, ls=(0, (3, 1.5)))
        for e in vis:
            p = _edge_pts(e)
            q = np.array([tf(*xy) for xy in p])
            ax.plot(q[:, 0], q[:, 1], color="k", lw=LW_VIS, solid_capstyle="round")
        # view label
        lab = {"front": "FRONT", "top": "PLAN (from above)", "left": "LEFT SIDE (from -X)"}[v]
        if section and v == "front":
            lab = "SECTION A-A (through the axis)"
        w, h = ext[v][0] * s, ext[v][1] * s
        ax.text(ox, oy + h + 3.2, lab, fontsize=6.5, fontweight="bold")
        # overall dimensions
        dims = {"front": ("X", "Z"), "top": ("X", "Y"), "left": ("Y", "Z")}[v]
        size = {"X": bb.size.X, "Y": bb.size.Y, "Z": bb.size.Z}
        _arrow(ax, ox, oy, ox + w, oy, _fmt(size[dims[0]]), off=-6.0)
        _arrow(ax, ox + w, oy, ox + w, oy + h, _fmt(size[dims[1]]), off=-6.5)
        # datum O marker
        pO = {"front": (0 - 0, 0), "top": (0, 0), "left": (0, 0)}
        if v == "front":
            dx, dy = (0 - bb.min.X), (0 - bb.min.Z)
        elif v == "top":
            dx, dy = (0 - bb.min.X), (0 - bb.min.Y)
        else:
            dx, dy = (bb.max.Y - 0), (0 - bb.min.Z)
        Ox, Oy = ox + dx * s, oy + dy * s
        ax.add_patch(MCircle((Ox, Oy), 1.4, fill=False, lw=0.35, color="tab:blue"))
        ax.plot([Ox - 2.4, Ox + 2.4], [Oy, Oy], color="tab:blue", lw=0.3)
        ax.plot([Ox, Ox], [Oy - 2.4, Oy + 2.4], color="tab:blue", lw=0.3)
        ax.text(Ox + 1.6, Oy + 1.4, "O", fontsize=5.5, color="tab:blue")
        # axis arrows
        ax_l = {"front": ("X", "Z"), "top": ("X", "Y"), "left": ("-Y", "Z")}[v]
        bx, by = ox - 7, oy - 4
        ax.annotate("", xy=(bx + 5, by), xytext=(bx, by), arrowprops=dict(arrowstyle="->", lw=0.3, color="tab:blue"))
        ax.annotate("", xy=(bx, by + 5), xytext=(bx, by), arrowprops=dict(arrowstyle="->", lw=0.3, color="tab:blue"))
        ax.text(bx + 5.4, by - 0.8, ax_l[0], fontsize=4.5, color="tab:blue")
        ax.text(bx - 1.0, by + 5.6, ax_l[1], fontsize=4.5, color="tab:blue")
        # datum feature symbols (ISO 5459): filled triangle on the feature, leader, letter in a square
        for dl, dv, dpos, dnorm, _txt in getattr(pd, "datums", []):
            if dv != v:
                continue
            fx, fy, fz = (dpos[0] - d0[0], dpos[1] - d0[1], dpos[2] - d0[2])
            if v == "front":
                px, py = ox + (fx - bb.min.X) * s, oy + (fz - bb.min.Z) * s
            elif v == "top":
                px, py = ox + (fx - bb.min.X) * s, oy + (fy - bb.min.Y) * s
            else:
                px, py = ox + (bb.max.Y - fy) * s, oy + (fz - bb.min.Z) * s
            _datum_symbol(ax, px, py, _paper_dir(v, dnorm), dl)
        # moulded parts: parting line (chain line), gate G and ejector E marks
        mould = getattr(pd, "mould", None) or {}
        if mould.get("parting"):
            pa, lvl = mould["parting"]
            lv = lvl - {"X": d0[0], "Y": d0[1], "Z": d0[2]}[pa]
            seg = None
            if v == "front" and pa == "Z":
                yy = oy + (lv - bb.min.Z) * s
                seg = ((ox - 4, yy), (ox + w + 4, yy))
            elif v == "left" and pa == "Z":
                yy = oy + (lv - bb.min.Z) * s
                seg = ((ox - 4, yy), (ox + w + 4, yy))
            elif v in ("front", "top") and pa == "X":
                xx = ox + (lv - bb.min.X) * s
                seg = ((xx, oy - 4), (xx, oy + h + 4))
            elif v == "top" and pa == "Y":
                yy = oy + (lv - bb.min.Y) * s
                seg = ((ox - 4, yy), (ox + w + 4, yy))
            elif v == "left" and pa == "Y":
                xx = ox + (bb.max.Y - lv) * s
                seg = ((xx, oy - 4), (xx, oy + h + 4))
            if seg:
                ax.plot([seg[0][0], seg[1][0]], [seg[0][1], seg[1][1]], color=INK, lw=0.3, ls=(0, (8, 1.5, 1, 1.5)))
                lab_at = seg[0] if seg[0][0] == seg[1][0] else seg[1]          # vertical line: label at the bottom end
                ax.text(lab_at[0] + 0.8, lab_at[1] - (2.2 if lab_at is seg[0] else -0.6), "PL", fontsize=4.8, color=INK, fontweight=600)
        look = {"front": "Y", "top": "Z", "left": "X"}[v]

        def _paper(q):
            fx, fy, fz = (q[0] - d0[0], q[1] - d0[1], q[2] - d0[2])
            if v == "front":
                return ox + (fx - bb.min.X) * s, oy + (fz - bb.min.Z) * s
            if v == "top":
                return ox + (fx - bb.min.X) * s, oy + (fy - bb.min.Y) * s
            return ox + (bb.max.Y - fy) * s, oy + (fz - bb.min.Z) * s
        for q in mould.get("gates", []):                   # (x, y, z, view) : drawn on that view only
            if q[3] != v:
                continue
            px, py = _paper(q)
            ax.add_patch(MPoly([(px - 1.4, py + 2.6), (px + 1.4, py + 2.6), (px, py)], closed=True, fc=INK, ec=INK, lw=0.3, zorder=6))
            ax.text(px, py + 4.3, "G", fontsize=5.2, ha="center", va="center", fontweight=600, zorder=6)
        for q in mould.get("ejectors", []):                # (x, y, z, axis): drawn where the pin looks at the viewer
            if q[3].strip("-") != look:
                continue
            px, py = _paper(q)
            ax.add_patch(MCircle((px, py), 1.05, fill=True, fc="white", ec=INK, lw=0.35, zorder=6))
            ax.text(px, py - 0.05, "E", fontsize=3.4, ha="center", va="center", zorder=7)
        # diameter callouts for bores/pins whose axis looks at the viewer
        k = 0
        for f in pd.features:
            if f.kind not in ("bore", "pin") or f.axis.strip("-") != look:
                continue
            fx, fy, fz = (f.pos[0] - d0[0], f.pos[1] - d0[1], f.pos[2] - d0[2])
            if v == "front":
                px, py = ox + (fx - bb.min.X) * s, oy + (fz - bb.min.Z) * s
            elif v == "top":
                px, py = ox + (fx - bb.min.X) * s, oy + (fy - bb.min.Y) * s
            else:
                px, py = ox + (bb.max.Y - fy) * s, oy + (fz - bb.min.Z) * s
            try:
                dval = float(f.size.split()[0])
            except ValueError:
                continue
            ang = math.radians(35 + 25 * k)
            rr = dval / 2 * s
            ax.annotate(f"Ø{f.size}", xy=(px + rr * math.cos(ang), py + rr * math.sin(ang)),
                        xytext=(px + (rr + 9) * math.cos(ang), py + (rr + 9) * math.sin(ang)), fontsize=5.5,
                        arrowprops=dict(arrowstyle="-|>", lw=0.25, color="k", mutation_scale=4),
                        bbox=dict(fc="white", ec="none", pad=0.1))
            k += 1
    # iso image, bottom of the notes panel, when the feature table leaves room for it
    if iso_png is not None and _panel(None, pd, d0, dry=True) >= PANEL[1] + 52:
        box_iso = (PANEL[0] + 6, PANEL[1] + 2, 76, 46)
        ia = fig.add_axes([box_iso[0] / A4[0], box_iso[1] / A4[1], box_iso[2] / A4[0], box_iso[3] / A4[1]])
        ia.imshow(plt.imread(iso_png))
        ia.axis("off")
        ax.text(PANEL[0] + 2, PANEL[1] + 48.5, "ISOMETRIC (not to scale)", fontsize=5)
    _title(ax, pd, SCALE_TXT.get(s, f"{s}"), f"{sheet_no} / {sheet_total}" if not pd.gdt else "1 / 2")
    # panel: notes + feature table
    _panel(ax, pd, d0, iso=iso_png is not None and _panel(None, pd, d0, dry=True) >= PANEL[1] + 52)
    fn = os.path.join(out_dir, f"{pd.pid}.pdf")
    if pd.gdt:
        from matplotlib.backends.backend_pdf import PdfPages
        fig2 = _gdt_sheet(pd, SCALE_TXT.get(s, f"{s}"))
        with PdfPages(fn) as pp:
            pp.savefig(fig)
            pp.savefig(fig2)
        png2 = os.path.join(out_dir, "png", f"{pd.pid}-2.png")
        os.makedirs(os.path.dirname(png2), exist_ok=True)
        fig2.savefig(png2, dpi=110)
        plt.close(fig2)
    else:
        fig.savefig(fn)
    png = os.path.join(out_dir, "png", f"{pd.pid}.png")
    os.makedirs(os.path.dirname(png), exist_ok=True)
    fig.savefig(png, dpi=110)
    plt.close(fig)
    return fn, s


def _paper_dir(view, norm):
    """Unit direction on the paper of a part-frame normal ('X', '-Z' ...), or (0, 0) if it points at the viewer."""
    sg = -1.0 if norm.startswith("-") else 1.0
    a = norm.strip("-")
    m = {"front": {"X": (1, 0), "Z": (0, 1), "Y": (0, 0)}, "top": {"X": (1, 0), "Y": (0, 1), "Z": (0, 0)},
         "left": {"Y": (-1, 0), "Z": (0, 1), "X": (0, 0)}}[view][a]
    return (sg * m[0], sg * m[1])


def _datum_symbol(ax, px, py, d, letter):
    """ISO 5459 datum feature symbol: filled triangle with its base on the feature at (px, py), leader along d, letter box."""
    dx, dy = d
    if dx == 0 and dy == 0:
        return
    nx, ny = -dy, dx
    b, h, L, q = 1.3, 2.0, 5.0, 4.0
    ax.add_patch(MPoly([(px + nx * b, py + ny * b), (px - nx * b, py - ny * b), (px + dx * h, py + dy * h)], closed=True,
                       fc=INK, ec=INK, lw=0.3, zorder=5))
    ex, ey = px + dx * (h + L), py + dy * (h + L)
    ax.plot([px + dx * h, ex], [py + dy * h, ey], color=INK, lw=0.35, zorder=5)
    cx, cy = ex + dx * q / 2, ey + dy * q / 2
    ax.add_patch(Rectangle((cx - q / 2, cy - q / 2), q, q, fill=True, fc="white", ec=INK, lw=0.4, zorder=5))
    ax.text(cx, cy - 0.05, letter, fontsize=6.2, ha="center", va="center", fontweight=600, zorder=6)


def _gdt_sym(ax, kind, cx, cy, h=2.6):
    """Geometric characteristic symbols of ISO 1101 drawn as lines (no font dependence)."""
    k = dict(color=INK, lw=0.4)
    r = h / 2
    if kind == "flatness":
        ax.add_patch(MPoly([(cx - r, cy - r * 0.45), (cx + r * 0.45, cy - r * 0.45), (cx + r, cy + r * 0.45),
                            (cx - r * 0.45, cy + r * 0.45)], closed=True, fill=False, ec=INK, lw=0.4))
    elif kind == "parallelism":
        for o in (-0.35 * r, 0.35 * r):
            ax.plot([cx + o - 0.35 * r, cx + o + 0.35 * r], [cy - r, cy + r], **k)
    elif kind == "perpendicularity":
        ax.plot([cx - r, cx + r], [cy - r, cy - r], **k)
        ax.plot([cx, cx], [cy - r, cy + r], **k)
    elif kind == "position":
        ax.add_patch(MCircle((cx, cy), r * 0.62, fill=False, ec=INK, lw=0.4))
        ax.plot([cx - r, cx + r], [cy, cy], **k)
        ax.plot([cx, cx], [cy - r, cy + r], **k)
    elif kind == "profile":
        t = np.linspace(0, math.pi, 20)
        ax.plot(cx + r * np.cos(t), cy - r * 0.45 + r * np.sin(t), **k)
        ax.plot([cx - r, cx + r], [cy - r * 0.45, cy - r * 0.45], **k)
    elif kind == "circularity":
        ax.add_patch(MCircle((cx, cy), r * 0.8, fill=False, ec=INK, lw=0.4))
    elif kind == "cylindricity":
        ax.add_patch(MCircle((cx, cy), r * 0.6, fill=False, ec=INK, lw=0.4))
        for o in (-0.25 * r, 0.25 * r):
            ax.plot([cx + o - 0.55 * r, cx + o + 0.55 * r], [cy - r, cy + r], **k)
    elif kind == "runout":
        ax.annotate("", xy=(cx + r * 0.7, cy + r), xytext=(cx - r * 0.7, cy - r),
                    arrowprops=dict(arrowstyle="-|>", lw=0.4, color=INK, mutation_scale=4))
    else:
        ax.text(cx, cy, kind[:2], fontsize=4.5, ha="center", va="center")


def _gdt_frame(ax, x, y, g):
    """One ISO 1101 tolerance frame at (x, y) = lower left; returns its width."""
    hh = 4.0
    cells = [("sym", 5.0)]
    tol = ("Ø" if g.get("dia") else "") + f"{g['tol']}" + (" Ⓜ" if g.get("mod") == "M" else "")
    cells.append(("tol", max(9.0, 1.45 * len(tol) + 3.0)))
    for d in g.get("datums", []):
        cells.append((d, 4.6))
    cx = x
    for name, w in cells:
        ax.add_patch(Rectangle((cx, y), w, hh, fill=False, ec=INK, lw=0.4))
        if name == "sym":
            _gdt_sym(ax, g["sym"], cx + w / 2, y + hh / 2)
        elif name == "tol":
            ax.text(cx + w / 2, y + hh / 2 - 0.1, tol, fontsize=5.4, ha="center", va="center")
        else:
            ax.text(cx + w / 2, y + hh / 2 - 0.1, name, fontsize=5.4, ha="center", va="center", fontweight=600)
        cx += w
    return cx - x


def _title(ax, pd, scale_txt, sheet_txt):
    """Projection symbol, title block and wordmark (Turned)."""
    _first_angle_symbol(ax, TB[0] + 150, TB[1] + 6)
    # title block text
    m = P.MAT.get(pd.material, {})
    kg = part_mass(pd)
    rows = [
        ("Part", pd.pid, 0), ("Name", pd.name, 1),
        ("Material", m.get("label", pd.material), 2), ("Finish", pd.finish or "-", 3),
        ("General tol.", pd.tol or "-", 4), ("Mass", (f"{kg * 1000:.0f}" if kg >= 0.01 else f"{kg * 1000:.2f}") + " g (calc.)", 5),
    ]
    x0, y0 = TB[0] + 2, TB[3] - 4.2
    for lab, val, i in rows:
        yy = y0 - i * 4.85
        ax.text(x0, yy, lab, fontsize=5, color=MUTED)
        ax.text(x0 + 22, yy, val, fontsize=6.4 if lab != "Name" else 6.8, color=INK,
                fontweight=600 if lab in ("Part", "Name") else None)
    rx = TB[0] + 128
    rev, rdate = P.PART_REV.get(pd.pid, (P.REV, P.DATE))
    revised = pd.pid in P.PART_REV            # revised after the set revision: the one violet mark on the sheet
    for i, (lab, val) in enumerate([("Scale", scale_txt), ("Rev", rev), ("Date", rdate),
                                    ("Sheet", sheet_txt), ("Units", "mm")]):
        yy = y0 - i * 4.85
        ax.text(rx, yy, lab, fontsize=5, color=MUTED)
        hot = revised and lab == "Rev"
        ax.text(rx + 12, yy, val, fontsize=6.4, color=VIOLET if hot else INK, fontweight=600 if hot else None)
        if hot:
            tx, ty = rx + 17.5, yy + 1.1
            ax.add_patch(MPoly([(tx - 1.5, ty - 1.2), (tx + 1.5, ty - 1.2), (tx, ty + 1.4)], closed=True, fill=False,
                               lw=0.45, ec=VIOLET))
            ax.text(tx + 2.4, yy, f"revised after set rev {P.REV}", fontsize=4.2, color=VIOLET)
    _wordmark(ax, TB[0] + 2, TB[1] + 1.25)
    ax.text(TB[0] + 18.5, TB[1] + 1.4, "github.com/bmonte777/start-tracker-project  ·  drawn by Claude for Bruno",
            fontsize=4.6, color=MUTED)
    for xx in (TB[0] + 126,):
        ax.plot([xx, xx], [TB[1] + 4, TB[3]], color=INK, lw=0.3)
    ax.plot([TB[0], TB[2]], [TB[1] + 4, TB[1] + 4], color=INK, lw=0.3)


def _flow(ax, blocks, regions, fs, draw):
    """Flow titled numbered lists through regions [(x0, x1, y_top, y_bottom)] at font size fs. Returns True if it fits."""
    lh, cw = fs * 0.57, fs * 0.19                 # line height and mean character width, mm
    ri = 0
    x0, x1, y, yb = regions[0]
    for title, items in blocks:
        if not items:
            continue
        if y - 4.6 - lh < yb:                     # title would sit alone at the bottom: next region
            ri += 1
            if ri >= len(regions):
                return False
            x0, x1, y, yb = regions[ri]
        if draw:
            ax.text(x0, y, title, fontsize=6.5, fontweight="bold")
        y -= 4.6
        for i, d in enumerate(items, 1):
            lines = _wrap(d, int((x1 - x0 - 4) / cw))
            if y - lh * len(lines) < yb:
                ri += 1
                if ri >= len(regions):
                    return False
                x0, x1, y, yb = regions[ri]
            for j, line in enumerate(lines):
                if draw:
                    ax.text(x0 + (0 if j == 0 else 4), y, (f"{i}. " if j == 0 else "") + line, fontsize=fs)
                y -= lh
            y -= 0.8
        y -= 3
    return True


def _gdt_sheet(pd, scale_txt):
    """Page 2 of a drawing with GD&T: datums and tolerance frames (ISO 1101) on the left; how it is made, the tool
    (moulded parts) and the production (DFM) record on the right, flowed so that nothing reaches the title block."""
    fig = plt.figure(figsize=(A4[0] / 25.4, A4[1] / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, A4[0])
    ax.set_ylim(0, A4[1])
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((FRAME[0], FRAME[1]), FRAME[2] - FRAME[0], FRAME[3] - FRAME[1], fill=False, lw=0.7, ec=INK))
    ax.add_patch(Rectangle((TB[0], TB[1]), TB[2] - TB[0], TB[3] - TB[1], fill=False, lw=0.6, ec=INK))
    _title(ax, pd, scale_txt, "2 / 2 (GD&T)")
    x, y = 26.0, 192.0
    ax.text(x, y, "GEOMETRICAL TOLERANCES", fontsize=9, fontweight=600)
    ax.text(x, y - 4.6, "ISO 1101 tolerance frames, ISO 5459 datums, ISO 8015 independency. Features not toleranced here: "
            + (pd.tol or "general tolerance") + ".", fontsize=5.6, color=MUTED)
    xr = 158.0                                    # right column
    ax.plot([xr - 4, xr - 4], [TB[3] + 3, 178.0], color=LINE, lw=0.4)
    y -= 12
    ax.text(x, y, "DATUMS", fontsize=6.5, fontweight="bold")
    y -= 5.2
    for dl, _v, _p, _n, txt in pd.datums:
        ax.add_patch(Rectangle((x, y - 1.2), 4.0, 4.0, fill=False, ec=INK, lw=0.4))
        ax.text(x + 2.0, y + 0.8, dl, fontsize=6.2, ha="center", va="center", fontweight=600)
        ax.text(x + 6.5, y + 0.2, txt, fontsize=6.0)
        y -= 5.6
    y -= 3
    ax.text(x, y, "TOLERANCE FRAMES", fontsize=6.5, fontweight="bold")
    y -= 2
    for g in pd.gdt:
        lines = _wrap(g.get("feature", ""), 70)
        y -= 6.0
        _gdt_frame(ax, x, y, g)
        for j, line in enumerate(lines):
            ax.text(x + 48, y + 1.4 - 3.0 * j, line, fontsize=5.8)
        y -= 3.0 * (len(lines) - 1)
    y -= 9
    blocks = [("HOW IT IS MADE", list(getattr(pd, "make", None) or [])),
              ("THE TOOL (MOULDED PARTS)", list((getattr(pd, "mould", None) or {}).get("tool", []))),
              ("PRODUCTION REVISION: WHAT CHANGED FOR MANUFACTURE (DFM)", list(getattr(pd, "dfm", None) or []))]
    regions = [(xr, FRAME[2] - 3, 180.0, TB[3] + 3), (x, xr - 8, y, TB[3] + 3), (x, TB[0] - 3, TB[3] + 1, FRAME[1] + 3)]
    for fs in (5.6, 5.3, 5.0, 4.7, 4.4):
        if _flow(ax, blocks, regions, fs, False):
            _flow(ax, blocks, regions, fs, True)
            break
    else:
        raise ValueError(f"{pd.pid}: the GD&T sheet text does not fit; shorten the make / tool / DFM notes")
    return fig


def _first_angle_symbol(ax, x, y):
    ax.add_patch(MPoly([(x, y + 2), (x + 8, y + 0.5), (x + 8, y + 7.5), (x, y + 6)], closed=True, fill=False, lw=0.35))
    ax.add_patch(MCircle((x + 14, y + 4), 3.5, fill=False, lw=0.35))
    ax.add_patch(MCircle((x + 14, y + 4), 1.6, fill=False, lw=0.35))
    ax.plot([x - 1, x + 19], [y + 4, y + 4], color="k", lw=0.2, ls=(0, (4, 1, 1, 1)))
    ax.text(x - 1, y - 1.6, "ISO first angle", fontsize=4.4, color=MUTED)


def _wrap(t, n):
    words, lines, cur = t.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def _panel(ax, pd, d0, iso=None, dry=False):
    """Notes and feature table. dry=True: draw nothing, return the y where the full table would end."""
    if dry:
        class _Null:
            def text(self, *a, **k):
                pass

            def plot(self, *a, **k):
                pass
        ax = _Null()
    if iso is None:
        iso = len(pd.features) <= 9
    x, y = PANEL[0] + 2, PANEL[3] - 4
    ax.text(x, y, "NOTES", fontsize=6.5, fontweight="bold")
    y -= 4.2
    notes = list(pd.notes)
    m = P.MAT.get(pd.material, {})
    if pd.kind == "printed" and pd.material == "PA12-MJF":
        notes = ["MJF PA12 from JLC3DP (D29), natural grey, bead-blasted then dyed black. Minimum wall 2.0 mm.",
                 "No print orientation needed (powder bed). Bores marked 'ream': ordered 0.2 under, ream to size.",
                 "Heat-set inserts: Ruthex, soldering iron at 230 C."] + notes
    elif pd.kind == "printed":
        notes = [f"Print in {m.get('label', pd.material)}: {m.get('walls')} walls, {int(m.get('infill', 0) * 100)} % {m.get('pattern')}, "
                 f"layer {m.get('layer')} mm, {m.get('temps')}. Dry {m.get('dry')}.",
                 f"Print orientation: STL is supplied already turned (rotation {pd.print_rot} deg about X, Y, Z).",
                 "Bores marked 'ream': print 0.2 under and ream to size. Heat-set inserts: Ruthex, soldering iron at 230 C."] + notes
    elif pd.kind == "machined":
        notes = ["General tolerance ISO 2768-m. Fits as stated in the table (H7 / h9).",
                 "Threads ISO metric coarse, 6H. Break all sharp edges 0.2-0.5.", "Surface Ra 3.2 unless stated."] + notes
    elif pd.kind == "moulded":
        notes = [f"Injection-moulded in an aluminium tool (D88, D107): {m.get('label', pd.material)}. Shrinkage "
                 f"{m.get('shrink', '-')} is the moulder's to apply.",
                 "Draft 1 deg minimum on faces parallel to the draw, 2 deg on textured faces, unless stated. Inside corners "
                 "R0.5 min, ribs and bosses 60 % of the wall at most.",
                 "PL = parting line (chain line); G = gate; E = ejector pins (round, flush +0/-0.1). No gate vestige or "
                 "ejector mark on the A side or on a seal face."] + notes
    elif pd.kind == "die-cut":
        notes = [f"Die-cut (steel-rule or rotary die) from {m.get('label', pd.material)}. {m.get('finish', '')}.",
                 "Outline and holes +-0.3. Thickness 1.6 +-0.25: Rogers gives HT-800 1.6 as 1.60 +-0.51, so the converter selects or measures the sheet (the squeeze to 1.0 needs it). No splice; one piece, cut on the "
                 "liner (kiss-cut), supplied on sheets or a roll. DXF of the outline with the STEP."] + notes
    elif pd.kind == "turned":
        notes = ["General tolerance ISO 2768-m. Surface Ra 1.6.", "Threads ISO metric coarse, 6H."] + notes
    notes.append("Feature positions: from datum O, in the axes shown on each view. STEP file is the master geometry.")
    if pd.gdt:
        notes.append("Datums A-" + pd.datums[-1][0] + " are marked on the views; the tolerance frames are on the GD&T sheet (page 2).")
    for n in notes:
        for line in _wrap(n, 62):
            ax.text(x, y, line, fontsize=4.7)
            y -= 2.9
        y -= 0.8
    y -= 2
    ax.text(x, y, "FEATURES", fontsize=6.5, fontweight="bold")
    y -= 3.6
    hdr = ["Qty", "Type", "Size / fit", "X", "Y", "Z", "Dir", "Depth"]
    cx = [x, x + 5, x + 14, x + 36, x + 45, x + 54, x + 63, x + 71]
    for c, h in zip(cx, hdr):
        ax.text(c, y, h, fontsize=4.8, fontweight="bold")
    y -= 1.2
    ax.plot([PANEL[0] + 1, PANEL[2] - 1], [y, y], color="k", lw=0.25)
    y -= 2.8
    kinds = {"thru": "thru", "tap": "tap", "insert": "insert", "cbore": "c'bore", "bore": "bore", "pin": "spigot",
             "slot": "slot", "pocket": "pocket", "pad": "pad", "opening": "opening", "skirt": "skirt", "snap": "snap",
             "face": "face", "shell": "shell", "thread": "thread", "groove": "groove", "rib": "rib", "boss": "boss",
             "gate": "gate", "ejector": "ejector", "lifter": "lifter", "land": "land"}
    for f in pd.features:
        rowh = 3.0 + 2.2 * min(2, len(_wrap(f.note, 70))) if f.note else 3.0
        if not dry and y - rowh < PANEL[1] + (54 if iso else 4):
            ax.text(x, y, "... more in the STEP file", fontsize=4.5)
            break
        vals = [str(f.qty), kinds.get(f.kind, f.kind), f.size[:17], _fmt(f.pos[0] - d0[0]), _fmt(f.pos[1] - d0[1]),
                _fmt(f.pos[2] - d0[2]), f.axis, "thru" if f.depth is None else _fmt(f.depth)]
        for c, v in zip(cx, vals):
            ax.text(c, y, v, fontsize=4.5)
        y -= 2.5
        if f.note:
            for line in _wrap(f.note, 70)[:2]:
                ax.text(x + 5, y, line, fontsize=4.0, color="0.3")
                y -= 2.2
        y -= 0.5
    return y


def iso_image(pd, path, az=-50, el=28):
    from .render import tess, render
    s = pd.get()
    v, t = tess(s, 0.15, 0.3)
    col = tuple(min(1.0, c * 1.25 + 0.15) for c in pd.color)
    im, _ = render([(v, t, col, 0)], az, el, 560, 520, ssaa=2, margin=0.04)
    im.save(path)
    return path


def index_sheet(rows, fn):
    _fonts()
    plt.rcParams.update(_RC)
    fig = plt.figure(figsize=(A4[0] / 25.4, A4[1] / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, A4[0])
    ax.set_ylim(0, A4[1])
    ax.axis("off")
    ax.add_patch(Rectangle((FRAME[0], FRAME[1]), FRAME[2] - FRAME[0], FRAME[3] - FRAME[1], fill=False, lw=0.7, ec=INK))
    ax.text(26, 191.5, "Prototype P1 drawing set", fontsize=14, fontweight=600, color=INK)
    _wordmark(ax, 255, 192, size=9)
    ax.text(26, 186, f"Index sheet  ·  rev {P.REV}  ·  {P.DATE}  ·  ISO first-angle projection, dimensions in mm, "
                     "machined parts ISO 2768-m", fontsize=7, color=MUTED)
    hdr = ["Sheet", "Part", "Name", "Process", "Material", "Qty / head", "Scale"]
    cx = [26, 40, 58, 168, 192, 236, 258]
    y = 178
    for c, h in zip(cx, hdr):
        ax.text(c, y, h, fontsize=6.5, fontweight=600, color=MUTED)
    y -= 1.5
    ax.plot([24, 283], [y, y], color=INK, lw=0.4)
    y -= 4
    per_col = 40
    for i, r in enumerate(rows):
        if i == per_col:
            pass
        vals = [str(r[0]), r[1], r[2][:62], r[3], r[4][:22], str(r[5]), r[6]]
        for j, (c, v) in enumerate(zip(cx, vals)):
            hot = j == 1 and r[1] in P.PART_REV          # revised part: violet ID and its revision
            ax.text(c, y, v + (f"  rev {P.PART_REV[r[1]][0]}" if hot else ""), fontsize=5.6,
                    color=VIOLET if hot else INK, fontweight=600 if hot else None)
        y -= 3.85
    ax.text(26, 14, "Process key: machined = 6061-T6 CNC at JLCCNC; turned = stainless 304; printed = Bambu H2S (PAHT-CF / ASA / TPU / PETG) "
                    "with the settings on each sheet.", fontsize=5.5, color=MUTED)
    fig.savefig(fn)
    plt.close(fig)
