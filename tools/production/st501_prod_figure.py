"""Figure: ST-501 rev A (P0/P1, GT-USB-7051A) and rev B (production, GCT USB4725, D105) around the two USB-C sockets.

Canopus "Turned" style (D118): front-face copper gunmetal, inner-face copper titanium, inner layer 2 bronze, vias white
rings, front-face courtyards dotted grey; the parts moved for rev B and the sockets in violet.

Reads the .kicad_pcb files directly (a small S-expression reader below), so it needs only matplotlib, not KiCad.
    python3 tools/production/st501_prod_figure.py [out.png]
"""
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "style"))
import turned as T  # noqa: E402

plt = T.mpl()
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

EL = os.path.join(ROOT, "hardware", "electronics")
COL = {"F.Cu": T.DAY["gunmetal"], "In2.Cu": T.DAY["warn"], "B.Cu": T.DAY["titanium"]}
HOT, MUTED = T.DAY["accent"], T.DAY["muted"]
WIN = (-47.0, -21.5, -14.0, -8.5)


# ------------------------------------------------------------------ KiCad file reader
def sexp(text):
    """Parse an S-expression into nested lists of strings."""
    stack, cur, i, n = [], [], 0, len(text)
    while i < n:
        c = text[i]
        if c == "(":
            stack.append(cur); cur = []; i += 1
        elif c == ")":
            done = cur; cur = stack.pop(); cur.append(done); i += 1
        elif c == '"':
            j = i + 1
            while text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            cur.append(text[i + 1:j]); i = j + 1
        elif c.isspace():
            i += 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in '()"':
                j += 1
            cur.append(text[i:j]); i = j
    return cur[0]


def get(node, key):
    for x in node[1:]:
        if isinstance(x, list) and x and x[0] == key:
            return x
    return None


def every(node, key):
    return [x for x in node[1:] if isinstance(x, list) and x and x[0] == key]


def xy(node, key):
    v = get(node, key)
    return (float(v[1]), float(v[2]), float(v[3]) if len(v) > 3 else 0.0) if v else None


def rot(u, v, deg):
    """KiCad rotation (y down, positive angle counter-clockwise on screen)."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return u * c + v * s, -u * s + v * c


def load(path):
    b = sexp(open(path, encoding="utf-8").read())
    tracks = [(xy(s, "start"), xy(s, "end"), float(get(s, "width")[1]), get(s, "layer")[1]) for s in every(b, "segment")]
    vias = [(xy(v, "at"), float(get(v, "size")[1])) for v in every(b, "via")]
    fps = []
    for f in every(b, "footprint"):
        fx, fy, fr = xy(f, "at")
        ref = next(p[2] for p in every(f, "property") if p[1] == "Reference")
        pads = []
        for p in every(f, "pad"):
            px, py, pa = xy(p, "at")
            w, h = float(get(p, "size")[1]), float(get(p, "size")[2])
            u, v = rot(px, py, fr)
            layers = get(p, "layers")[1:]
            pads.append(dict(x=fx + u, y=fy + v, a=pa, w=w, h=h, shape=p[3], layers=layers))
        crt = []
        for g in [x for x in f[1:] if isinstance(x, list) and x and str(x[0]).startswith("fp_")]:
            lay = get(g, "layer")
            if not lay or lay[1] != "F.CrtYd":
                continue
            pts = [xy(g, k) for k in ("start", "end", "center", "mid")]
            pts = [q for q in pts if q]
            if g[0] == "fp_poly":
                pts = [(float(q[1]), float(q[2]), 0) for q in every(get(g, "pts"), "xy")]
            if g[0] == "fp_circle":
                (cx, cy, _), (ex, ey, _) = xy(g, "center"), xy(g, "end")
                r = math.hypot(ex - cx, ey - cy)
                pts = [(cx - r, cy - r, 0), (cx + r, cy + r, 0)]
            for (u, v, _) in pts:
                a, c = rot(u, v, fr)
                crt.append((fx + a, fy + c))
        fps.append(dict(ref=ref, x=fx, y=fy, flipped=get(f, "layer")[1] == "B.Cu", pads=pads, crt=crt))
    return tracks, vias, fps


def pad_outline(p):
    w, h = p["w"], p["h"]
    if p["shape"] == "circle":
        return None
    if p["shape"] == "oval" or (p["shape"] == "roundrect" and min(w, h) < 0.6):
        r = min(w, h) / 2
        k = 8
        if w >= h:
            cs = [((w / 2 - r), 0, -90, 90), (-(w / 2 - r), 0, 90, 270)]
        else:
            cs = [(0, (h / 2 - r), 0, 180), (0, -(h / 2 - r), 180, 360)]
        loc = []
        for cx, cy, a0, a1 in cs:
            for i in range(k + 1):
                t = math.radians(a0 + (a1 - a0) * i / k)
                loc.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    else:
        loc = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    out = []
    for u, v in loc:
        a, c = rot(u, v, p["a"])
        out.append((p["x"] + a, p["y"] + c))
    return out


# ------------------------------------------------------------------ drawing
def draw(ax, path, title, moved=()):
    tracks, vias, fps = load(path)
    X = lambda x: x - 100  # noqa: E731
    Y = lambda y: 100 - y  # noqa: E731
    x0, y0, x1, y1 = WIN
    k = 72 * 7.2 / (x1 - x0)
    for L in ("B.Cu", "In2.Cu", "F.Cu"):
        for (sx, sy, _), (ex, ey, _), w, lay in tracks:
            if lay == L:
                ax.plot([X(sx), X(ex)], [Y(sy), Y(ey)], color=COL[L], lw=w * k, solid_capstyle="round", alpha=0.7)
        if L == "In2.Cu":
            continue
        for f in fps:
            for p in f["pads"]:
                if not (L in p["layers"] or "*.Cu" in p["layers"]):
                    continue
                o = pad_outline(p)
                if o is None:
                    ax.add_patch(Circle((X(p["x"]), Y(p["y"])), p["w"] / 2, fc=COL[L], ec="none", alpha=0.35))
                else:
                    ax.add_patch(Polygon([(X(a), Y(b)) for a, b in o], closed=True, fc=COL[L], ec="none", alpha=0.35))
    for (vx, vy, _), d in vias:
        ax.add_patch(Circle((X(vx), Y(vy)), d / 2, fc=T.FIG["bg"], ec=T.DAY["gunmetal"], lw=0.5))
    for f in fps:
        if f["crt"]:
            xs, ys = [X(a) for a, _ in f["crt"]], [Y(b) for _, b in f["crt"]]
            r = (min(xs), min(ys), max(xs), max(ys))
            if r[2] > x0 and r[0] < x1 and r[3] > y0 and r[1] < y1:
                hot = f["ref"] in moved or f["ref"] in ("J3", "J4")
                ax.add_patch(Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], fill=False, ec=HOT if hot else MUTED,
                                       lw=1.3 if hot else 0.6, ls="-" if hot else ":"))
                ax.text((r[0] + r[2]) / 2, r[3] + 0.15, f["ref"], fontsize=6.5, ha="center", color=HOT if hot else T.DAY["ink"],
                        weight=600 if hot else 400, clip_on=not hot)
        if f["flipped"] and f["ref"] in moved:
            ax.add_patch(Circle((X(f["x"]), Y(f["y"])), 1.05, fill=False, ec=HOT, lw=1.3, ls="--"))
            ax.text(X(f["x"]), Y(f["y"]) + 1.25, f["ref"] + " (inner face)", fontsize=6.5, ha="center", color=HOT, weight=600)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=10)
    ax.grid(True, lw=0.3)
    ax.set_axisbelow(True)


def main(out):
    fig, axs = plt.subplots(2, 1, figsize=(10.5, 10.0))
    draw(axs[0], os.path.join(EL, "mainboard", "st-501.kicad_pcb"), "ST-501 rev A (P0, P1): GT-USB-7051A, open")
    draw(axs[1], os.path.join(EL, "mainboard-prod", "st-501-prod.kicad_pcb"),
         "ST-501 rev B (production, D105): GCT USB4725-03-C, IP67; moved parts in violet",
         moved=("D4", "R21", "TP12", "TP15", "TP20", "TP21"))
    fig.text(0.01, 0.012, "Seen from the front (bezel side), mm from the board centre. Dark grey: front face, light grey: inner "
             "face, bronze: inner layer 2, rings: vias. TP21 and TP15 moved north, out of this window.", fontsize=8,
             color=MUTED)
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    fig.savefig(out, dpi=170)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs", "img", "08-st501-prod-usbc.png"))
