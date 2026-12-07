"""Canopus - Phase 8, deliverable 4 (rest): read the boards' pads, test points and component courtyards from the KiCad files.

Used by tools/production/board_jigs.py. Coordinates are returned in the JIG frame: the board lies face-down (F side
down onto the bottom probes), so a point at KiCad (x, y) on the board sits at (x - cx, y - cy) in the jig, seen from
above; F-side parts hang below Z = 0 (into the nest), B-side parts stand above the board's top face (Z = 1.6).
"""
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "hardware", "electronics", "tools"))
import kisx  # noqa: E402

BOARD_T = 1.6

# Component heights above the board (mm), by footprint name; datasheet maximums rounded up. A footprint not matched
# here gets DEFAULT_H and is listed in the output, so a new part is noticed.
HEIGHTS = [
    ("MountingHole", 0.0), ("TestPoint", 0.0), ("WirePad", 0.0), ("TabPad", 0.0), ("NetTie", 0.0), ("Tag-Connect", 0.0),
    ("R_0402", 0.40), ("C_0402", 0.55), ("L_0402", 0.55), ("R_0603", 0.55), ("C_0603", 0.90), ("L_0603", 0.90),
    ("LED_0603", 0.80), ("R_0805", 0.60), ("C_0805", 1.35), ("L_0805", 1.00), ("R_1206", 0.65), ("C_1206", 1.80),
    ("CP_Elec_6.3x5.8", 6.0), ("CP_Elec_6.3x7.7", 7.9), ("MWSA0603S", 3.0), ("SWPA5040S", 4.0),
    ("SOT-23", 1.15), ("TSOT-23", 1.00), ("SOT-583", 0.60), ("SOD-323", 1.10), ("SOD-523", 0.70), ("D_SMB", 2.45),
    ("VQFN", 1.00), ("QFN", 1.00), ("WQFN", 0.80), ("DFN", 1.00), ("WSON", 0.80), ("SON-8", 0.90), ("LGA", 1.00),
    ("SOIC-8", 1.75), ("SOIC-4", 2.30), ("TSSOP", 1.20), ("Crystal_SMD_3225", 0.80), ("MS621F", 2.20),
    ("ESP32-S3-WROOM", 3.25), ("ublox_MAX", 2.50), ("U.FL", 1.25), ("SM03B-GHS", 4.25), ("SM04B-GHS", 4.25),
    ("BM15B-GHS", 4.25), ("B4B-PH-SM4", 6.10), ("USB_C_Receptacle_GCT_USB4725", 6.75), ("PinHeader_1x04", 8.50),
    ("TS-1187A", 1.70), ("Fuse_Littelfuse_ITV4030", 1.80),
]
DEFAULT_H = 3.0


def height(fp_name):
    for key, h in HEIGHTS:
        if key in fp_name:
            return h
    return None


def _rot(x, y, deg):
    """KiCad rotation (degrees, counter-clockwise as drawn, y axis down)."""
    a = math.radians(deg)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def _outline(root):
    xs, ys, circles, lxs, lys = [], [], [], [], []
    for g in root:
        if not (isinstance(g, list) and g and g[0] in ("gr_line", "gr_rect", "gr_arc", "gr_circle", "gr_poly")):
            continue
        lay = kisx.find(g, "layer")
        if not lay or lay[1] != "Edge.Cuts":
            continue
        if g[0] == "gr_circle":
            c, e = kisx.find(g, "center"), kisx.find(g, "end")
            cx, cy, ex, ey = float(c[1]), float(c[2]), float(e[1]), float(e[2])
            r = math.hypot(ex - cx, ey - cy)
            circles.append((cx, cy, r))
            xs += [cx - r, cx + r]
            ys += [cy - r, cy + r]
            continue
        for k in ("start", "end", "mid"):
            p = kisx.find(g, k)
            if p:
                lxs.append(float(p[1]))
                lys.append(float(p[2]))
    if lxs:              # an outline of lines: circles are cut-outs inside it (ST-501: the 9 mm shutter-jack hole, D55)
        return min(lxs), max(lxs), min(lys), max(lys), circles, False
    return min(xs), max(xs), min(ys), max(ys), circles, True


def read_board(path):
    """Board outline, every footprint (side, courtyard box, height) and every copper pad, in the jig frame."""
    root = kisx.parse(open(path, encoding="utf-8").read())
    x0, x1, y0, y1, circles, is_round = _outline(root)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    board = dict(path=os.path.relpath(path, ROOT), w=round(x1 - x0, 3), h=round(y1 - y0, 3),
                 round_d=round(2 * circles[0][2], 3) if is_round else None, centre_kicad=(cx, cy),
                 cutouts=[(round(c[0] - cx, 3), round(c[1] - cy, 3), round(2 * c[2], 3)) for c in circles] if not is_round else [])
    parts, pads, unknown = [], [], []
    for fp in kisx.findall(root, "footprint"):
        name = fp[1]
        side = "F" if kisx.find(fp, "layer")[1] == "F.Cu" else "B"
        at = kisx.find(fp, "at")
        fx, fy, fr = float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0
        ref = next(p[2] for p in kisx.findall(fp, "property") if p[1] == "Reference")
        # courtyard box in board coordinates (rotated corners)
        pts = []
        for g in fp:
            if isinstance(g, list) and g and g[0] in ("fp_line", "fp_rect", "fp_circle", "fp_poly", "fp_arc"):
                L = kisx.find(g, "layer")
                if L and "CrtYd" in L[1]:
                    if g[0] == "fp_circle":
                        c, e = kisx.find(g, "center"), kisx.find(g, "end")
                        r = math.hypot(float(e[1]) - float(c[1]), float(e[2]) - float(c[2]))
                        pts += [(float(c[1]) + dx * r, float(c[2]) + dy * r) for dx, dy in ((-1, -1), (1, 1))]
                    for k in ("start", "end", "mid"):
                        p = kisx.find(g, k)
                        if p:
                            pts.append((float(p[1]), float(p[2])))
                    poly = kisx.find(g, "pts")
                    if poly:
                        pts += [(float(q[1]), float(q[2])) for q in poly[1:] if isinstance(q, list) and q[0] == "xy"]
        bb = None
        if pts:
            ab = [_rot(px, py, fr) for px, py in pts]
            bb = (min(p[0] for p in ab) + fx - cx, max(p[0] for p in ab) + fx - cx,
                  min(p[1] for p in ab) + fy - cy, max(p[1] for p in ab) + fy - cy)
        h = height(name)
        if h is None:
            h = DEFAULT_H
            unknown.append((ref, name))
        parts.append(dict(ref=ref, fp=name, side=side, x=fx - cx, y=fy - cy, rot=fr, bbox=bb, h=h))
        for p in kisx.findall(fp, "pad"):
            pa, sz = kisx.find(p, "at"), kisx.find(p, "size")
            net = kisx.find(p, "net")
            px, py = _rot(float(pa[1]), float(pa[2]), fr)
            w, hh = float(sz[1]), float(sz[2])
            prot = float(pa[3]) if len(pa) > 3 else fr
            if abs(math.sin(math.radians(prot - fr))) > 0.7:
                w, hh = hh, w
            if abs(math.sin(math.radians(fr))) > 0.7:
                w, hh = hh, w
            pads.append(dict(ref=ref, pad=p[1], kind=p[2], side=side, x=round(fx + px - cx, 3), y=round(fy + py - cy, 3),
                             w=w, h=hh, net=(net[2] if net and len(net) > 2 else "")))
    holes = [p for p in parts if p["fp"].startswith("ST:MountingHole")]
    return dict(board=board, parts=parts, pads=pads, holes=holes, unknown_heights=unknown)


def pad(data, ref, num="1"):
    for p in data["pads"]:
        if p["ref"] == ref and p["pad"] == num:
            return p
    raise KeyError(f"{ref}.{num}")
