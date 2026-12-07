"""Canopus - Phase 8, deliverable 10: the shipping box and its foam insert, from the head CAD.

The head ships in its park pose (alt 0, roll 0; the pose search of 7 Dec: other poses save under 7 % of volume) with
the pack inside it, standing on its base plate. The wedge stands on edge in the free corner beside the body; the
accessories (hex keys, USB-C cable, shutter cable) lie in a pocket beside the arm; the quick-start card lies on top.

Foam: polyethylene, Ethafoam 220 class (37 kg/m3, 65 kPa at 25 % compression: Sealed Air data via Polyformes,
https://poly.gwp.co.uk/?p=951147, search result read 7 Dec 2026). Layers, bottom to top:
  L0 50 mm solid (bottom cushion), L1 5 mm sheet (cut out round the base plate, so the body's flat underside also
  bears), L2-L5 50 mm and L6 45 mm with cavities, L7 50 mm solid lid (top cushion).
Cavities are the union of every part's outline in that layer's height, 2 mm larger, built so the head lowers in:
the bottom tray (L1-L4) is cut to everything at or below each layer's top; the lid tray (L5, L6) to everything at or
above each layer's bottom, and lifts off first.

Cushion check (the energy method: Polymers 2025, 17, 2292, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12431602/,
eq. 10-15): for a flat drop on each of the six faces, from DROP_H, the foam between the head and the box wall must take
m g h with its plateau stress (dynamic factor 1.3 on the 25 % value) without passing 60 % strain, and the peak
deceleration sigma_plateau A / (m g) must stay below the assumed fragility (50 g; a drop test on the P2 box confirms it).

Writes hardware/production/packaging/: foam/L*.dxf (one per layer, for the cutter), foam-insert.step, foam-layers.pdf
(A4 sheets), img/packaging-*.png, packaging.json (read by the cost model and the print script).

usage: python3 tools/production/box_and_foam.py      (about 1 min)
"""
import json
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))
sys.path.insert(0, os.path.join(ROOT, "tools", "style"))
import turned as T  # noqa: E402  (Canopus "Turned" look, D118: Instrument Sans, gunmetal / violet, red cut lines)
plt = T.mpl()
plt.rcParams["pdf.fonttype"] = 42   # embed Instrument Sans as TrueType in the PDF sheets
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from shapely.geometry import box as sbox, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

OUT = os.path.join(ROOT, "hardware", "production", "packaging")
DATE = "2026-12-07"
USD_EUR = round(1 / 1.0801, 4)
G0 = 9.81

# ------------------------------------------------------------------------------------------------ box and foam
BOX = dict(name="RAJA CAD4535AES", inner=(450.0, 350.0, 350.0), wall="double wall (BC), AFCO", rated_kg=None,
           price_eur=(4.59, 4.08, 3.55), url="https://www.rajapack.pt/caixas-cartao-contentores-caixas-postais/caixas-cartao-caixas-americanas/"
           "caixas-cartao-canelado-duplo/caixa-cartao-canelado-duplo-raja-45x35x35cm_skuCAD4535AES.html", read=DATE,
           basis="page, excl. VAT, tiers 100+ / 400+ / 800+", outer_add=15.0, mass_kg=1.0)
LAYERS = [("L0", 50.0, "solid"), ("L1", 5.0, "bottom"), ("L2", 50.0, "bottom"), ("L3", 50.0, "bottom"), ("L4", 50.0, "bottom"),
          ("L5", 50.0, "lid"), ("L6", 45.0, "lid"), ("L7", 50.0, "solid")]
CL = 2.0                         # cavity clearance round the parts
FOAM = dict(name="PE foam, Ethafoam 220 class", rho=37.0, sigma25_kpa=65.0, dyn=1.3, eps_max=0.60,
            source="Sealed Air Ethafoam 220 typical data via Polyformes (search result, 7 Dec 2026): 37 kg/m3, 65 kPa at 25 %")
DROP_H = 1.0                     # m, design drop height (the parcel is handled as a single 9 kg piece)
FRAGILITY_G = 50.0               # assumed; confirmed by the P2 drop test
WEDGE_POCKET = (140.0, 49.0, 121.0)          # wedge on edge: 137 x 46 x 118 + clearance (x, y, z)
ACC_POCKET = (110.0, 40.0, 95.0)             # hex keys, USB-C cable 1 m, shutter cable, in a bag
CARD = (105.0, 148.0)                        # A6 quick-start card, under the lid


def head_rects():
    """(name, pid, x0, x1, y0, y1, z0, z1) of every head item in the park pose, without the wedge; and the mass."""
    from stcad import assembly as A
    pose = dict(wedge=0, az=0, alt=0, roll=0)
    rows, m = [], 0.0
    for it in A.items():
        if it.wedge:
            continue
        bb = A.placed(it, pose).bounding_box()
        rows.append((it.name, it.pid, bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z))
        m += it.kg() or 0.0
    w = [it for it in A.items() if it.wedge]
    wm = sum(it.kg() or 0.0 for it in w)
    return rows, m, wm


def layout(rows):
    """Place the head in the box: centred in x and y, base plate on L0. Returns shifted rects and the layer z table."""
    X0 = min(r[2] for r in rows); X1 = max(r[3] for r in rows)
    Y0 = min(r[4] for r in rows); Y1 = max(r[5] for r in rows)
    Z0 = min(r[6] for r in rows)
    W, D, H = BOX["inner"]
    dx = W / 2 - (X0 + X1) / 2
    dy = D / 2 - (Y0 + Y1) / 2
    dz = LAYERS[0][1] - Z0
    out = [(r[0], r[1], r[2] + dx, r[3] + dx, r[4] + dy, r[5] + dy, r[6] + dz, r[7] + dz) for r in rows]
    z = 0.0
    lay = []
    for name, t, kind in LAYERS:
        lay.append(dict(name=name, z0=z, z1=z + t, t=t, kind=kind))
        z += t
    assert abs(z - H) < 1e-6, z
    return out, lay, (dx, dy, dz)


def footprint(rects, zlo, zhi):
    polys = [sbox(r[2] - CL, r[4] - CL, r[3] + CL, r[5] + CL) for r in rects if r[7] > zlo + 1e-6 and r[6] < zhi - 1e-6]
    return unary_union(polys) if polys else Polygon()


def cavities(rects, lay, m):
    """Cavity polygon per layer, plus the wedge and accessory pockets placed in the free corners."""
    W, D, H = BOX["inner"]
    top = max(r[7] for r in rects)
    head_all = footprint(rects, 0, H)
    for L in lay:
        if L["kind"] == "solid":
            L["cav"] = Polygon()
        elif L["kind"] == "bottom":
            L["cav"] = footprint(rects, 0, L["z1"])          # everything below this layer's top passes through it
        else:
            L["cav"] = footprint(rects, L["z0"], H)          # the lid comes down over everything above its bottom
    global BEARING
    BEARING = choose_bearing(rects, lay, m)
    # wedge pocket: on edge, in the free strip on -y beside the body; through L2-L4 (bottom tray), standing on L1
    hx0, hy0, hx1, hy1 = head_all.bounds
    wx, wy, wz = WEDGE_POCKET
    best = None
    zone = footprint(rects, LAYERS[0][1] + LAYERS[1][1], LAYERS[0][1] + LAYERS[1][1] + wz)
    for y0 in range(25, int(D / 2)):                         # at least 25 mm of foam to the box wall, 15 mm to the head
        for x0 in range(25, int(W - 25 - wx)):
            cand = sbox(x0, y0, x0 + wx, y0 + wy)
            if not cand.intersects(zone.buffer(15.0)):
                best = cand
                break
        if best is not None:
            break
    pockets = {}
    if best is not None:
        pockets["wedge"] = dict(poly=best, z0=lay[2]["z0"], z1=lay[2]["z0"] + wz, layers=[L["name"] for L in lay
                                                                                    if L["z0"] < lay[2]["z0"] + wz and L["z1"] > lay[2]["z0"]])
    ax, ay, az = ACC_POCKET
    zone = footprint(rects, lay[2]["z0"], lay[2]["z0"] + az)
    acc = None
    for x0 in [W - 6 - ax - k for k in range(0, int(W))]:
        cand = sbox(x0, D - 6 - ay, x0 + ax, D - 6)
        if x0 < 6:
            break
        if not cand.intersects(zone.buffer(4.0)):
            acc = cand
            break
    if acc is not None:
        pockets["accessories"] = dict(poly=acc, z0=lay[2]["z0"], z1=lay[2]["z0"] + az,
                                      layers=[L["name"] for L in lay if L["z0"] < lay[2]["z0"] + az and L["z1"] > lay[2]["z0"]])
    # wedge: the pocket runs through L2-L4 (to z 205); the L4 slug, trimmed to the gap, goes back on top of the wedge
    pockets["wedge"]["filler_mm"] = round(lay[4]["z1"] - pockets["wedge"]["z1"], 1)
    # card: lies on the lid L7 under the box flaps, face up (no recess: die-cut layers are cut through)
    cx0, cy0 = W / 2 - CARD[0] / 2, D / 2 - CARD[1] / 2
    pockets["card"] = dict(poly=sbox(cx0, cy0, cx0 + CARD[0], cy0 + CARD[1]), z0=H, z1=H, layers=[])
    for L in lay:
        cav = L["cav"]
        for k, p in pockets.items():
            if k != "card" and L["name"] in p["layers"]:
                cav = cav.union(p["poly"])
        L["cut"] = cav
    return pockets, top


def wall_contact(rects, lay, axis, sign, per_layer=False):
    """Area (m2) of head faces that lie on the cavity walls facing the box wall in direction (axis, sign), and the
    thinnest foam there (m). Bbox faces: a part's face counts where it is on the outline of its layer's cavity."""
    W, D, H = BOX["inner"]
    area, tmin = 0.0, 1e9
    contrib = {}
    for L in lay:
        if L["kind"] == "solid":
            continue
        a_before = area
        cav = L["cav"]
        if cav.is_empty:
            continue
        geoms = list(cav.geoms) if hasattr(cav, "geoms") else [cav]
        for g in geoms:
            xs, ys = g.exterior.coords.xy
            pts = list(zip(xs, ys))
            for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
                if axis == "x" and abs(x1 - x0) < 1e-6:
                    # exterior is counter-clockwise: an edge going -y faces +x... check the side by a probe point
                    mx, my = x0, (y0 + y1) / 2
                    out = (mx + sign * 0.5, my)
                    if not g.contains(_pt(*out)) and g.buffer(0.01).contains(_pt(mx - sign * 0.5, my)):
                        span = abs(y1 - y0)
                        h = _height_on_wall(rects, L, "x", mx - sign * CL, (min(y0, y1), max(y0, y1)))
                        area += span * h
                        if h > 0:
                            tmin = min(tmin, (W - mx) if sign > 0 else mx)
                if axis == "y" and abs(y1 - y0) < 1e-6:
                    mx, my = (x0 + x1) / 2, y0
                    out = (mx, my + sign * 0.5)
                    if not g.contains(_pt(*out)) and g.buffer(0.01).contains(_pt(mx, my - sign * 0.5)):
                        span = abs(x1 - x0)
                        h = _height_on_wall(rects, L, "y", my - sign * CL, (min(x0, x1), max(x0, x1)))
                        area += span * h
                        if h > 0:
                            tmin = min(tmin, (D - my) if sign > 0 else my)
        contrib[L["name"]] = (area - a_before) * 1e-6
    if per_layer:
        return contrib, tmin * 1e-3
    return area * 1e-6, tmin * 1e-3


def _pt(x, y):
    from shapely.geometry import Point
    return Point(x, y)


def _height_on_wall(rects, L, axis, at, span):
    """Height within layer L over which some part's face lies at the wall coordinate `at` (within 0.5 mm)."""
    z0, z1 = L["z0"], L["z1"]
    best = 0.0
    for r in rects:
        face = (r[3] if at > r[2] else r[2]) if axis == "x" else (r[5] if at > r[4] else r[4])
        lo, hi = (r[4], r[5]) if axis == "x" else (r[2], r[3])
        if abs(face - at) <= 0.5 and hi > span[0] and lo < span[1]:
            best = max(best, max(0.0, min(z1, r[7]) - max(z0, r[6])))
    return best


RELIEF = 8.0                     # mm: a layer that should not bear on one side is cut back this far there


def choose_bearing(rects, lay, m):
    """For each side, pick the layers that bear, so the contact area sits between the least that does not bottom out
    and the most that stays under the fragility; one lower and one upper layer at least (the head must not tip).
    The other layers are relieved on that side."""
    from shapely import affinity
    sp = FOAM["sigma25_kpa"] * 1e3 * FOAM["dyn"]
    a_max = 0.92 * FRAGILITY_G * m * G0 / sp
    plan = {}
    for ax_, sg, key in (("x", 1, "+x"), ("x", -1, "-x"), ("y", 1, "+y"), ("y", -1, "-y")):
        contrib, t = wall_contact(rects, lay, ax_, sg, per_layer=True)
        a_min = 1.10 * m * G0 * DROP_H / (t * sp * FOAM["eps_max"])
        names = [n for n, a in contrib.items() if a > 0]
        lower = {"L1", "L2", "L3"}
        upper = {"L4", "L5", "L6"}
        best = None
        for mask in range(1, 1 << len(names)):
            sub = [names[i] for i in range(len(names)) if mask >> i & 1]
            a = sum(contrib[n] for n in sub)
            if not (a_min <= a <= a_max):
                continue
            spread = bool(lower & set(sub)) and bool(upper & set(sub))
            score = (not spread, abs(a - (a_min + a_max) / 2))
            if best is None or score < best[0]:
                best = (score, sub, a)
        plan[key] = dict(bearing=best[1] if best else names, area_m2=round(best[2] if best else sum(contrib.values()), 4),
                         a_min=round(a_min, 4), a_max=round(a_max, 4), contrib={k: round(v, 4) for k, v in contrib.items()})
    for L in lay:
        if L["kind"] == "solid" or L["cav"].is_empty:
            continue
        cav = L["cav"]
        for key, pl in plan.items():
            if L["name"] in pl["bearing"] or L["name"] not in pl["contrib"]:
                continue
            dx, dy = {"+x": (RELIEF, 0), "-x": (-RELIEF, 0), "+y": (0, RELIEF), "-y": (0, -RELIEF)}[key]
            cav = cav.union(affinity.translate(L["cav"], dx, dy))
        L["cav"] = cav
    return plan


def cushion(m, area, t):
    """Energy method: strain needed to absorb m g h at the dynamic plateau stress, and the peak deceleration."""
    sp = FOAM["sigma25_kpa"] * 1e3 * FOAM["dyn"]
    if area <= 0 or t <= 0:
        return dict(area_m2=0, t_mm=round(t * 1e3, 1), ok=False)
    eps = m * G0 * DROP_H / (area * t * sp)
    g = sp * area / (m * G0)
    return dict(area_m2=round(area, 4), t_mm=round(t * 1e3, 1), static_kpa=round(m * G0 / area / 1e3, 2),
                strain=round(eps, 3), peak_g=round(g, 1), ok=eps <= FOAM["eps_max"] and g <= FRAGILITY_G)


def checks(rects, lay, m, top):
    W, D, H = BOX["inner"]
    res = {}
    # bottom: the base plate (on L0, 45 mm under it) and the body's underside (on L1, 50 mm under it)
    base = [r for r in rects if r[1] == "ST-303"][0]
    body = [r for r in rects if r[1] == "ST-310"][0]
    a_base = (base[3] - base[2]) * (base[5] - base[4]) * 1e-6
    a_body = (body[3] - body[2]) * (body[5] - body[4]) * 1e-6 - a_base
    res["bottom"] = cushion(m, a_base + a_body, LAYERS[0][1] * 1e-3)
    res["bottom"]["note"] = (f"base plate {a_base * 1e4:.0f} cm2 on L0 + body underside {a_body * 1e4:.0f} cm2 on L1 "
                             f"(it sits {body[6] - lay[1]['z1']:.1f} mm above L1: the base plate sinks that far first)")
    # top: the parts within 25 mm of the top bear on the lid once the 2 mm gap closes
    tops = [r for r in rects if r[7] > top - 25]
    a_top = unary_union([sbox(r[2], r[4], r[3], r[5]) for r in tops if r[7] > top - 12]).area * 1e-6
    res["top"] = cushion(m, a_top, (H - top) * 1e-3 + 0.0)
    res["top"]["note"] = "tower top and the parts within 12 mm of it, on the lid L7"
    for ax_, sg, key in (("x", 1, "+x"), ("x", -1, "-x"), ("y", 1, "+y"), ("y", -1, "-y")):
        a, t = wall_contact(rects, lay, ax_, sg)
        res[key] = cushion(m, a, t)
    return res


def write_dxf(lay, pockets, path_dir):
    import ezdxf
    os.makedirs(path_dir, exist_ok=True)
    W, D, H = BOX["inner"]
    for L in lay:
        doc = ezdxf.new("R2010")
        doc.units = ezdxf.units.MM
        msp = doc.modelspace()
        doc.layers.add("OUTLINE", color=7)
        doc.layers.add("CUT", color=1)
        doc.layers.add("RECESS_2MM", color=5)
        msp.add_lwpolyline([(0, 0), (W - 1, 0), (W - 1, D - 1), (0, D - 1)], close=True, dxfattribs={"layer": "OUTLINE"})
        cut = L["cut"]
        geoms = [] if cut.is_empty else (list(cut.geoms) if hasattr(cut, "geoms") else [cut])
        for g in geoms:
            msp.add_lwpolyline([(x - 0.5, y - 0.5) for x, y in g.exterior.coords], close=True, dxfattribs={"layer": "CUT"})
            for hole in g.interiors:
                msp.add_lwpolyline([(x - 0.5, y - 0.5) for x, y in hole.coords], close=True, dxfattribs={"layer": "CUT"})
        msp.add_text(f"Canopus foam {L['name']} {L['t']:.0f} mm PE 37 kg/m3 rev A", height=6,
                     dxfattribs={"layer": "OUTLINE"}).set_placement((8, 8))
        doc.saveas(os.path.join(path_dir, f"{L['name']}.dxf"))


def foam_solid(lay, pockets):
    from build123d import Pos, extrude, Box, Align, Polygon as BPoly
    W, D, H = BOX["inner"]
    parts = []
    for L in lay:
        blk = Pos(W / 2 - 0.5, D / 2 - 0.5, L["z0"]) * Box(W - 1, D - 1, L["t"], align=(Align.CENTER, Align.CENTER, Align.MIN))
        cut = L["cut"]
        geoms = [] if cut.is_empty else (list(cut.geoms) if hasattr(cut, "geoms") else [cut])
        for g in geoms:
            from shapely.geometry.polygon import orient
            pts = [(x, y) for x, y in list(orient(g, 1.0).exterior.coords)[:-1]]      # counter-clockwise: face normal +z
            prism = Pos(0, 0, L["z0"] - 1) * extrude(BPoly(*pts, align=None), L["t"] + 2, dir=(0, 0, 1))
            blk = blk - prism
        parts.append((L["name"], blk))
    return parts


def sheets(lay, pockets, rects, chk, path):
    W, D, H = BOX["inner"]
    with PdfPages(path) as pdf:
        for L in lay:
            fig = plt.figure(figsize=(11.69, 8.27))
            ax = fig.add_axes([0.06, 0.12, 0.62, 0.78])
            ax.add_patch(plt.Rectangle((0, 0), W - 1, D - 1, fill=True, fc=T.DAY["bg"], ec=T.DAY["gunmetal"], lw=1.2))
            cut = L["cut"]
            geoms = [] if cut.is_empty else (list(cut.geoms) if hasattr(cut, "geoms") else [cut])
            for g in geoms:
                xs, ys = g.exterior.xy
                ax.fill([x - 0.5 for x in xs], [y - 0.5 for y in ys], fc="white", ec=T.DAY["bad"], lw=1.0)
            if L["name"] == "L7":
                xs, ys = pockets["card"]["poly"].exterior.xy
                ax.plot(xs, ys, color=T.DAY["accent"], lw=0.9, ls="--")
                ax.text(W / 2, D / 2, "quick-start card\nlies here, face up\n(not cut)", ha="center", va="center", fontsize=8, color=T.DAY["accent"])
            for k, p in pockets.items():
                if k != "card" and L["name"] in p["layers"]:
                    cx, cy = p["poly"].centroid.x, p["poly"].centroid.y
                    ax.text(cx, cy, k, ha="center", va="center", fontsize=7, color=T.DAY["bad"])
            ax.set_xlim(-15, W + 15)
            ax.set_ylim(-15, D + 15)
            ax.set_aspect("equal")
            ax.set_xticks(range(0, int(W) + 1, 50))
            ax.set_yticks(range(0, int(D) + 1, 50))
            ax.grid(True, color=T.DAY["line"], lw=0.5, alpha=0.6)
            ax.spines[["top", "right"]].set_visible(True)
            ax.set_xlabel("x, mm (from the box's front-left inside corner)")
            ax.set_title(f"Foam layer {L['name']}: {L['t']:.0f} mm, z {L['z0']:.0f} to {L['z1']:.0f} mm "
                         f"({ {'solid': 'solid', 'bottom': 'bottom tray', 'lid': 'lid tray'}[L['kind']] })", fontsize=12, loc="left", fontweight=600)
            tx = fig.add_axes([0.70, 0.12, 0.28, 0.78])
            tx.axis("off")
            area = (W - 1) * (D - 1) - (0 if cut.is_empty else cut.area)
            lines = [("Part", "Canopus foam insert, layer " + L["name"]), ("Material", FOAM["name"] + ", 37 kg/m3"),
                     ("Size", f"{W - 1:.0f} x {D - 1:.0f} x {L['t']:.0f} mm"), ("Cut", "through, red outlines (DXF layer CUT)"),
                     ("Foam left", f"{area / 100:.0f} cm2 ({area / ((W - 1) * (D - 1)) * 100:.0f} %)"),
                     ("Tolerance", "outline +0 / -1 mm; cut-outs +1 / -0 mm"),
                     ("Glue", "bottom tray L0-L4 laminated; lid tray L5-L7 laminated; hot-melt or flame-bonded"),
                     ("Source", "tools/production/box_and_foam.py, rev A, " + DATE)]
            y = 0.98
            for k, v in lines:
                tx.text(0, y, k, fontsize=8, color=T.DAY["muted"], va="top")
                tx.text(0.28, y, v, fontsize=8, va="top", wrap=True)
                y -= 0.065
            if L["name"] == "L0":
                y -= 0.02
                tx.text(0, y, "Cushion check, 1 m flat drops", fontsize=9, weight=600, va="top")
                y -= 0.05
                for k, c in chk.items():
                    tx.text(0, y, f"{k:>7}: {c.get('static_kpa', '-')} kPa, strain {c.get('strain', '-')}, "
                                  f"{c.get('peak_g', '-')} g, {c['t_mm']} mm  {'ok' if c['ok'] else 'CHECK'}", fontsize=7.5,
                            family=["JetBrains Mono", "DejaVu Sans Mono"], va="top", color=T.DAY["ink"] if c["ok"] else T.DAY["bad"])
                    y -= 0.04
            fig.text(0.06, 0.04, "Canopus - github.com/bmonte777/start-tracker-project - hardware/production/packaging - "
                                 "drawn by Claude for Bruno", fontsize=7, color=T.DAY["muted"])
            pdf.savefig(fig)
            plt.close(fig)


def render_views(parts, rects, wedge_poly, path_open, path_box):
    from build123d import Pos
    from stcad.render import tess, render
    from stcad import assembly as A
    items = []
    W, D, H = BOX["inner"]
    for name, blk in parts:
        lift = 0.0 if name in ("L0", "L1", "L2", "L3", "L4") else 330.0
        v, t = tess(Pos(0, 0, lift) * blk, 0.5, 0.6)
        items.append((v, t, (0.62, 0.66, 0.72), 0))
    pose = dict(wedge=0, az=0, alt=0, roll=0)
    _, _, sh = LAYOUT
    for it in A.items():
        if it.wedge:
            continue
        s = Pos(*sh) * A.placed(it, pose)
        v, t = tess(s, 0.4, 0.5)
        items.append((v, t, tuple(min(1.0, c * 1.1 + 0.05) for c in it.color), 0))
    im, _ = render(items, -60, 38, 900, 820, ssaa=2, margin=0.03)
    im.save(path_open)


LAYOUT = None
BEARING = None


def main():
    global LAYOUT
    os.makedirs(os.path.join(OUT, "foam"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
    rows, m_head, m_wedge = head_rects()
    rects, lay, shift = layout(rows)
    LAYOUT = (rects, lay, shift)
    pockets, top = cavities(rects, lay, m_head)
    assert "wedge" in pockets and "accessories" in pockets, pockets.keys()
    W, D, H = BOX["inner"]
    chk = checks(rects, lay, m_head, top)
    write_dxf(lay, pockets, os.path.join(OUT, "foam"))
    sheets(lay, pockets, rects, chk, os.path.join(OUT, "foam-layers.pdf"))
    parts = foam_solid(lay, pockets)
    from build123d import Compound, export_step
    export_step(Compound(children=[p for _, p in parts]), os.path.join(OUT, "foam-insert.step"))
    vol = sum(p.volume for _, p in parts) * 1e-9
    block = W * D * H * 1e-9
    m_foam = vol * FOAM["rho"]
    render_views(parts, rects, pockets["wedge"]["poly"], os.path.join(OUT, "img", "packaging-open.png"), None)
    o = BOX["outer_add"]
    outer = tuple(round(v + o, 0) for v in BOX["inner"])
    m_acc = 0.25                                         # hex keys, cables, card: est
    gross = m_head + m_wedge + m_foam + BOX["mass_kg"] + m_acc
    dim_kg = outer[0] * outer[1] * outer[2] / 5e6
    summary = dict(date=DATE, rev="A", box=dict(BOX, outer_mm=outer), layers=[dict(name=L["name"], t=L["t"], z0=L["z0"], z1=L["z1"],
                   kind=L["kind"], foam_cm2=round(((W - 1) * (D - 1) - (0 if L["cut"].is_empty else L["cut"].area)) / 100, 0))
                   for L in lay], foam=dict(FOAM, volume_m3=round(vol, 4), block_m3=round(block, 4), mass_kg=round(m_foam, 2)),
                   head_kg=round(m_head, 3), wedge_kg=round(m_wedge, 3), gross_kg=round(gross, 2), dim_weight_kg_5000=round(dim_kg, 1),
                   head_shift_mm=[round(v, 2) for v in shift], head_top_mm=round(top, 1), drop_m=DROP_H, fragility_g=FRAGILITY_G,
                   cushion=chk, bearing=BEARING, relief_mm=RELIEF, pockets={k: dict(bounds=[round(v, 1) for v in p["poly"].bounds], z0=p["z0"], z1=p["z1"], layers=p["layers"])
                                         for k, p in pockets.items()})
    json.dump(summary, open(os.path.join(OUT, "packaging.json"), "w"), indent=1)
    print(f"packaging: box {BOX['name']} {W:.0f} x {D:.0f} x {H:.0f} inside, outer about {outer}; head {m_head:.2f} kg, "
          f"wedge {m_wedge:.2f} kg, foam {vol * 1000:.1f} L = {m_foam:.2f} kg; gross {gross:.2f} kg, dim weight {dim_kg:.1f} kg")
    for k, c in chk.items():
        print(f"  {k:>6}: {c}")
    for k, p in pockets.items():
        print(f"  pocket {k}: {[round(v) for v in p['poly'].bounds]} z {p['z0']:.0f}-{p['z1']:.0f} {p['layers']}")
    bad = [k for k, c in chk.items() if not c["ok"]]
    if bad:
        print("CUSHION CHECK FAILED:", bad)


if __name__ == "__main__":
    main()
