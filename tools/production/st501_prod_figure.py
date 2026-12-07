"""Figure: ST-501 rev A (P0/P1, GT-USB-7051A) and rev B (production, GCT USB4725, D105) around the two USB-C sockets.
Front face copper red, inner face blue, inner layer 2 green, vias orange, front-face courtyards black.
Needs KiCad 9's Python (pcbnew) and matplotlib.  python3 tools/production/st501_prod_figure.py
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402
import pcbnew  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EL = os.path.join(ROOT, "hardware", "electronics")
COL = {"F.Cu": "#d62728", "In2.Cu": "#2ca02c", "B.Cu": "#1f77b4"}
WIN = (-47.0, -21.5, -14.0, -8.5)


def draw(ax, path, title, moved=()):
    b = pcbnew.LoadBoard(path)
    X = lambda v: pcbnew.ToMM(v.x) - 100  # noqa: E731
    Y = lambda v: 100 - pcbnew.ToMM(v.y)  # noqa: E731
    x0, y0, x1, y1 = WIN
    k = 72 * 7.2 / (x1 - x0)
    for L in ("B.Cu", "In2.Cu", "F.Cu"):
        lid = b.GetLayerID(L)
        for t in b.GetTracks():
            if t.GetClass() != "PCB_VIA" and t.GetLayerName() == L:
                ax.plot([X(t.GetStart()), X(t.GetEnd())], [Y(t.GetStart()), Y(t.GetEnd())], color=COL[L], lw=pcbnew.ToMM(t.GetWidth()) * k,
                        solid_capstyle="round", alpha=0.75)
        for f in b.GetFootprints():
            for p in f.Pads():
                if not p.IsOnLayer(lid) or L == "In2.Cu":
                    continue
                poly = pcbnew.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(poly, lid, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
                for i in range(poly.OutlineCount()):
                    o = poly.Outline(i)
                    ax.add_patch(Polygon([(X(o.CPoint(j)), Y(o.CPoint(j))) for j in range(o.PointCount())], closed=True,
                                         fc=COL[L], ec="none", alpha=0.45))
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            ax.add_patch(Circle((X(t.GetPosition()), Y(t.GetPosition())), pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)) / 2, fc="#ff9f1c", ec="k", lw=0.3))
    for f in b.GetFootprints():
        c = f.GetCourtyard(pcbnew.F_CrtYd)
        if c.OutlineCount():
            bb = c.BBox()
            r = (X(bb.GetOrigin()), Y(bb.GetEnd()), X(bb.GetEnd()), Y(bb.GetOrigin()))
            if r[2] > x0 and r[0] < x1 and r[3] > y0 and r[1] < y1:
                hot = f.GetReference() in moved or f.GetReference() in ("J3", "J4")
                ax.add_patch(Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], fill=False, ec="#7a1fa2" if hot else "k",
                                       lw=1.2 if hot else 0.5, ls="-" if hot else ":"))
                ax.text((r[0] + r[2]) / 2, r[3] + 0.15, f.GetReference(), fontsize=6.5, ha="center", color="#7a1fa2" if hot else "k")
        if f.IsFlipped() and f.GetReference() in moved:
            p = f.GetPosition()
            ax.add_patch(Circle((X(p), Y(p)), 1.05, fill=False, ec="#7a1fa2", lw=1.2, ls="--"))
            ax.text(X(p), Y(p) + 1.25, f.GetReference() + " (inner face)", fontsize=6.5, ha="center", color="#7a1fa2")
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=10)
    ax.tick_params(labelsize=7)
    ax.grid(True, lw=0.2)


def main(out):
    fig, axs = plt.subplots(2, 1, figsize=(10.5, 9.6))
    draw(axs[0], os.path.join(EL, "mainboard", "st-501.kicad_pcb"), "ST-501 rev A (P0, P1): GT-USB-7051A, open")
    draw(axs[1], os.path.join(EL, "mainboard-prod", "st-501-prod.kicad_pcb"),
         "ST-501 rev B (production, D105): GCT USB4725-03-C, IP67 — moved parts in purple",
         moved=("D4", "R21", "TP12", "TP15", "TP20", "TP21"))
    fig.text(0.5, 0.01, "Seen from the front (bezel side), mm from the board centre. Red: front face, blue: inner face, green: inner layer 2, "
             "orange: vias. TP21 and TP15 moved north, out of this window.", ha="center", fontsize=7.5)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(out, dpi=170)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs", "img", "08-st501-prod-usbc.png"))
