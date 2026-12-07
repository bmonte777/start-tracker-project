"""Canopus - Phase 8, deliverable 7: assembly and test fixtures ST-9xx for the line plan (D92, D108, D109).

Fixtures (all in hardware/production/fixtures/):
  ST-901  Cartridge assembly nest, size 17 (azimuth, altitude)      6061, JLCCNC     S2
  ST-902  Cartridge assembly nest, size 14 (roll)                   6061, JLCCNC     S2
  ST-903  Test-stand base plate, 3/8"-16 stud and wedge dowels       6061, JLCCNC     S5 (x2)
  ST-904  Payload dummy rail, Arca-type dovetail                    6061, JLCCNC     S5 / type tests
  ST-905  Payload dummy mass, 3.8 kg                                304, JLCCNC      S5 / type tests
  ST-911  Insert-press nest, body ST-310, top face up               MJF PA12, JLC3DP S1
  ST-912  Insert-press nest, body ST-310, bezel face up             MJF PA12, JLC3DP S1
  ST-913  Insert-press nest, tower ST-311, wall face up             MJF PA12, JLC3DP S1
  ST-921  Pack welding nest (cell group upright, either end)        MJF PA12, JLC3DP S1
  ST-922  Pack blade adapter (EV2400 SMBus + load leads)            specification only (needs the ST-609 part number)

The nests are cut from the product CAD itself: the part, in its nest orientation, is swept upward through the block in
2 mm steps and moved +/-0.4 mm sideways, so every pocket has vertical walls (3-axis millable, no undercut) and
0.4 mm side clearance, and the part rests on its own lowest surface. Re-run when the part changes.

Writes, per fixture: step/<id>.step, stl/<id>.stl (printed ones), drawings/<id>.pdf (A4, same layout as the P1 set),
iso/<id>.png; plus fixtures.csv, fixtures.json (read by the cost model) and a fit check (fit-check.json).

usage: python3 tools/production/fixtures.py      (about 2 min; needs build123d, matplotlib)
"""
import csv
import json
import math
import os
import shutil
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
from build123d import Pos, Rot, Polygon, extrude, export_step, export_stl, Plane, RectangleRounded, SlotOverall  # noqa: E402

from stcad import params as P  # noqa: E402
from stcad import parts_struct, parts_misc, parts_cart  # noqa: E402,F401  (register the product parts)
from stcad.core import REGISTRY, PartDef, box, cyl, feat, polar  # noqa: E402
from stcad import drawings as D  # noqa: E402

OUT = os.path.join(ROOT, "hardware", "production", "fixtures")
REV = ("A", "2026-12-07")
MJF_USD_G = 0.275                     # JLC3DP MJF PA12, USD per gram (same basis as the cost model)
USD_EUR = round(1 / 1.0801, 4)        # ECB 4 Dec 2026, as the cost model
STEP_Z, SIDE = 2.0, 0.4               # sweep step and side clearance of the nests


def sweep_nest(part, depth, margin, base, extra_cuts=()):
    """Block around the part's lowest `depth` mm, minus the part swept upward (vertical walls) and moved +/-SIDE."""
    bb = part.bounding_box()
    z0 = bb.min.Z
    blk = box(bb.min.X - margin, bb.max.X + margin, bb.min.Y - margin, bb.max.Y + margin, z0 - base, z0 + depth)
    n = blk
    for k in range(int(depth / STEP_Z) + 1):
        n = n - Pos(0, 0, k * STEP_Z) * part
    for dx, dy in ((SIDE, 0), (-SIDE, 0), (0, SIDE), (0, -SIDE)):
        n = n - Pos(dx, dy, 0) * part
    for c in extra_cuts:
        n = n - c
    return n, z0


# ---------------------------------------------------------------------------------------- ST-901 / ST-902
def _cart_nest_raw(size):
    """Housing ST-211 / ST-210 front face up: it rests on the rear face of its flange; the motor-bridge walls hang in
    the pocket with 1.5 mm under them. Through holes under every screw and insert of the flange and wall tops, so no
    pin of the nest stands in a hole and the screw tips pass; the flange opening is cleared for the stub and tube."""
    hid = "ST-211" if size == 17 else "ST-210"
    h = Rot(180, 0, 0) * REGISTRY[hid].get()                 # (x, y, z) -> (x, -y, -z): front face up
    c, r = P.CART[size], P.RED[size]
    depth = c["z_motor_plate"] - (r["L_body"] + 6.0) + 3.0  # walls + 3 mm of the flange edge
    n, z0 = sweep_nest(h, depth, 14.0, 10.0)
    yb = P.BELT_C + 25.0
    n -= box(-33.0, 33.0, -yb - 1.0, -7.0, z0 - 1.5, z0 + 0.05)        # relief: the walls must not carry
    holes = [(x, -y) for (x, y) in polar(r["n_hole"], r["pcd_hole"] / 2, 360 / r["n_hole"] / 2)]          # reducer screws
    holes += [(34 * math.cos(math.radians(a)), -34 * math.sin(math.radians(a))) for a in (200, 340)]       # cover posts
    holes += [(sx * 29, -(P.BELT_C + dy)) for sx in (-1, 1) for dy in (-12, 12)]                          # wall tops
    for (x, y) in holes:
        n -= cyl(3.0, 200, x, y, z0 - 50)
    n -= cyl(r["pcd_hole"] / 2 - 5.5 - 1.0, 200, 0, 0, z0 - 50)
    return n, z0, len(holes)


def _cart_nest(size):
    hid = "ST-211" if size == 17 else "ST-210"
    r = P.RED[size]
    n, z0, nh = _cart_nest_raw(size)
    bb = n.bounding_box()
    zb = bb.min.Z
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (bb.max.X - 9.0), (bb.max.Y - 9.0) if sy > 0 else (bb.min.Y + 9.0)
            n -= cyl(P.CLEAR["M5"] / 2, 60, x, y, zb - 1)
            n -= cyl(P.CBORE["M5"][0] / 2, P.CBORE["M5"][1], x, y, bb.max.Z - P.CBORE["M5"][1] + 0.01)
    feat("pocket", f"{hid} sweep", (0, 0, z0), "-Z", round(bb.max.Z - z0, 1), f"housing {hid} swept up, +0.4 side clearance; flange rests "
         f"on the pocket floor; walls 1.5 clear")
    feat("thru", f"{r['pcd_hole'] - 13:.0f}", (0, 0, zb), "Z", None, "flange opening: reducer stub, encoder tube, push-out")
    feat("thru", "6", (0, 0, zb), "Z", None, f"{nh}x under the flange screws, cover posts and wall-top inserts", nh)
    feat("cbore", "5.5 / 9x5.4", (bb.max.X - 9.0, bb.max.Y - 9.0, bb.max.Z), "-Z", None, "4x M5 to the bench or press bed", 4)
    return n


def build_st901():
    return _cart_nest(17)


def build_st902():
    return _cart_nest(14)


# ---------------------------------------------------------------------------------------- ST-903 test-stand plate
def build_st903():
    s = box(-100, 100, -100, 100, 0, 10)
    s -= cyl(8.4, 12, 0, 0, -1)
    feat("tap", "3/8-16 UNC", (0, 0, 10), "-Z", None, "thru; double-ended 3/8in-16 stud (SmallRig 1065) into the head socket")
    for a in P.WEDGE_PIN_ANG:
        x, y = P.WEDGE_PIN_R * math.cos(math.radians(a)), P.WEDGE_PIN_R * math.sin(math.radians(a))
        s -= cyl(1.99, 8, x, y, 10 - 8 + 0.01)
    x, y = P.WEDGE_PIN_R * math.cos(math.radians(P.WEDGE_PIN_ANG[0])), P.WEDGE_PIN_R * math.sin(math.radians(P.WEDGE_PIN_ANG[0]))
    feat("pin", "4 H7 / dowel 4 m6 x 12", (round(x, 1), round(y, 1), 10), "-Z", 8.0,
         f"2x at R{P.WEDGE_PIN_R:.0f}, {P.WEDGE_PIN_ANG[0]:.2f} / {P.WEDGE_PIN_ANG[1]:.2f} deg; pins stand 4 mm; same as the wedge top plate ST-331", 2)
    for (x, y) in polar(4, 85 * math.sqrt(2), 45):
        s -= cyl(P.TAP["M5"] / 2, 8, x, y, -0.01)
    feat("tap", "M5 x 8", (85, 85, 0), "Z", 8.0, "4x from below at (+/-85, +/-85): rubber feet", 4)
    for (x, y) in ((70, -85), (-70, -85)):
        s -= cyl(P.TAP["M5"] / 2, 8, x, y, 10 - 8 + 0.01)
    feat("tap", "M5 x 8", (70, -85, 10), "-Z", 8.0, "2x on top at (+/-70, -85): USB load and shutter-tester bracket", 2)
    s -= Pos(0, 60, 9.6) * extrude(RectangleRounded(60, 14, 3), 0.5)
    feat("pocket", "60 x 14 x 0.4", (0, 60, 10), "-Z", 0.4, "engraved field: stand number")
    return s


# ---------------------------------------------------------------------------------------- ST-904 / ST-905 payload dummy
RAIL_L = 160.0


def build_st904():
    """Arca-type rail: 38 wide, 45 deg dovetail (38 mm / 45 deg: RRS dovetail standard), 10 thick, along X."""
    prof = Polygon((-19.0, 10.0), (19.0, 10.0), (19.0, 6.5), (15.5, 3.0), (15.5, 0.0), (-15.5, 0.0), (-15.5, 3.0),
                   (-19.0, 6.5), align=None)
    s = Plane.YZ * extrude(prof, RAIL_L / 2, both=True)
    s -= Pos(0, 0, -0.01) * extrude(SlotOverall(100.0, P.CLEAR["M5"]), 12)
    feat("slot", "5.5 x 100", (0, 0, 0), "Z", None, "M5 slot on the centre line: the mass ST-905 slides +/-30 mm")
    s -= Pos(0, 0, 10 - 1.0) * extrude(SlotOverall(110.0, 10.0), 1.1)
    feat("pocket", "10 x 110 x 1", (0, 0, 10), "-Z", 1.0, "counterbore slot for the M5 heads (screws from the top)")
    for x in (-RAIL_L / 2 + 6, RAIL_L / 2 - 6):
        s -= cyl(P.TAP["M5"] / 2, 8, x, 0, -0.01)
    feat("tap", "M5 x 8", (RAIL_L / 2 - 6, 0, 0), "Z", 8.0, "2x safety-stop screws M5x10 from below (stop the rail in the clamp)", 2)
    for x in range(-60, 61, 10):
        s -= Pos(x, -17.5, 9.7) * extrude(RectangleRounded(0.6, 3.0 if x % 30 else 5.0, 0.25), 0.4)
    feat("pocket", "scale", (0, -17.5, 10), "-Z", 0.3, "engraved scale, 10 mm steps, 0 at the middle (offset of the mass)")
    return s


MASS_DIM = (100.0, 80.0, 60.0)


def build_st905():
    lx, ly, lz = MASS_DIM
    s = box(-lx / 2, lx / 2, -ly / 2, ly / 2, 0, lz)
    for x in (-20.0, 20.0):
        s -= cyl(P.TAP["M5"] / 2, 12, x, 0, -0.01)
    feat("tap", "M5 x 12", (20, 0, 0), "Z", 12.0, "2x at X +/-20: M5x16 through the rail slot", 2)
    return s


# ---------------------------------------------------------------------------------------- ST-911 / 912 / 913 insert nests
def _light(n, part_z0, rect, z_floor_top, t_floor=3.0):
    """Cut a pocket from below into the nest floor, leaving t_floor under the part (saves MJF powder)."""
    x0, x1, y0, y1 = rect
    return n - box(x0, x1, y0, y1, z_floor_top - 50, part_z0 - t_floor)


def build_st911():
    body = REGISTRY["ST-310"].get()
    n, z0 = sweep_nest(body, 12.0, 8.0, 6.0)
    bb = body.bounding_box()
    n = _light(n, z0, (bb.min.X + 30, bb.max.X - 30, bb.min.Y + 30, bb.max.Y - 30), z0 - 6.0)
    n -= box(bb.min.X + 20, bb.max.X - 20, bb.min.Y + 20, bb.max.Y - 20, z0 + 1.0, z0 + 30)   # pins in floor holes: 1 mm stubs
    feat("pocket", "ST-310 sweep", (bb.min.X, bb.min.Y, z0), "-Z", 12.0, "body floor down, top face up: 8 M3 cover + 4 M5 tower inserts")
    return n


def build_st912():
    body = Rot(0, 90, 0) * REGISTRY["ST-310"].get()          # -X (bezel face) up; rests on the R64 front
    n, z0 = sweep_nest(body, 25.0, 8.0, 6.0)
    bb = body.bounding_box()
    n = _light(n, z0, ((bb.min.X + bb.max.X) / 2 - 25, (bb.min.X + bb.max.X) / 2 + 25, bb.min.Y + 30, bb.max.Y - 30), z0 - 6.0)
    feat("pocket", "ST-310 sweep", (bb.min.X, bb.min.Y, z0), "-Z", 25.0, "body on its R64 front, bezel face up: 6 M3 bezel inserts")
    return n


def build_st913():
    tower = Rot(0, -90, 0) * REGISTRY["ST-311"].get()        # +X (payload-side wall) up
    n, z0 = sweep_nest(tower, 20.0, 8.0, 6.0)
    bb = tower.bounding_box()
    n = _light(n, z0, (bb.min.X + 30, bb.max.X - 30, bb.min.Y + 30, bb.max.Y - 30), z0 - 6.0)
    feat("pocket", "ST-311 sweep", (0, 0, z0), "-Z", 20.0, "tower lying on its -X side, payload-side wall up: bumper and wall inserts")
    return n


# ---------------------------------------------------------------------------------------- ST-921 pack welding nest
GROUP_H = 2 * 3.0 + P.CELL_L - 2 * 2.0          # holder 3 mm each end, cells sit 2 mm into each holder pocket


def cell_group():
    """Two end holders ST-606 and four cells, cell axes vertical, bottom holder face at z = 0."""
    hold = REGISTRY["ST-606"].get()
    lo = Rot(90, 0, 0) * hold                                  # holder Y 0..3 -> Z 0..3, pockets open upward
    hi = Pos(0, 0, GROUP_H) * Rot(-90, 0, 0) * hold           # mirrored: Z GROUP_H-3..GROUP_H, pockets open down
    g = lo + hi
    for (dx, dz) in [(-11.1, -11.1), (11.1, -11.1), (-11.1, 11.1), (11.1, 11.1)]:
        g += cyl(P.CELL_D / 2, P.CELL_L, dx, dz, 1.0)
    return g


def build_st921():
    s = box(-38, 38, -38, 38, 0, 16)
    s -= box(-22.7, 22.7, -22.7, 22.7, 4, 17)
    feat("pocket", "45.4 sq x 12", (0, 0, 16), "-Z", 12.0, "cell group upright on its holder; 0.2 clearance to the 45 mm holder")
    s -= box(-20, 20, -20, 20, 3, 4.01)
    feat("pocket", "40 sq x 1", (0, 0, 4), "-Z", 1.0, "relief under the welded strips of the lower end")
    for sx in (-1, 1):
        s -= box(min(sx * 20, sx * 39), max(sx * 20, sx * 39), -5, 5, 4, 17)
    feat("slot", "10 wide", (38, 0, 16), "X", None, "2x side slots: wire passages and board tabs, fingers to lift the group", 2)
    for (x, y) in polar(4, 31 * math.sqrt(2), 45):
        s -= cyl(P.CLEAR["M5"] / 2, 20, x, y, -1)
    feat("thru", "5.5", (31, 31, 0), "Z", None, "4x M5 to the bench", 4)
    s -= Pos(-30, 0, 15.6) * extrude(RectangleRounded(6, 30, 1), 0.5)
    feat("pocket", "polarity mark", (-30, 0, 16), "-Z", 0.4, "engraved '+' side: positive ends up for the series strip (one end), see build plan")
    return s


# ---------------------------------------------------------------------------------------- definitions
FIX = [
    # pid, name, kind, material, qty, build, station, process, est USD each (machined) or None (MJF by weight), notes
    ("ST-901", "Cartridge assembly nest, size 17", "machined", "6061", 1, build_st901, "S2", "JLCCNC, 3-axis",
     75.0, ["Holds housing ST-211 front face up for the component set, crossed-roller bearing and reducer screws.",
            "Pocket cut from the P1 housing; re-cut from the CNC housing drawing (deliverable 2) before ordering."]),
    ("ST-902", "Cartridge assembly nest, size 14", "machined", "6061", 1, build_st902, "S2", "JLCCNC, 3-axis",
     70.0, ["As ST-901 for housing ST-210 (roll)."]),
    ("ST-903", "Test-stand base plate", "machined", "6061", 2, build_st903, "S5", "JLCCNC, 3-axis",
     40.0, ["The head drops onto two dowels exactly as on the wedge and is held by the 3/8in-16 stud.",
            "Dowel pins ISO 8734 4 m6 x 12, pressed, 4 mm standing."]),
    ("ST-904", "Payload dummy rail (Arca-type)", "machined", "6061", 1, build_st904, "S5, type tests", "JLCCNC, 3-axis",
     30.0, ["Dovetail 38 wide, 45 deg (RRS dovetail standard); check it in the head's clamp ST-314 before ordering two."]),
    ("ST-905", "Payload dummy mass", "machined", "304", 1, build_st905, "S5, type tests", "JLCCNC (or a local steel block)",
     45.0, ["304 stainless 100 x 80 x 60, 3.81 kg; with the rail about 3.96 kg (P3 class, D40); offset +/-30 mm = up to 1.2 N.m."]),
    ("ST-911", "Insert-press nest, body, top face up", "printed", "PA12-MJF", 1, build_st911, "S1", "JLC3DP MJF PA12",
     None, ["Pocket = body ST-310 swept up, 0.4 side clearance; the body rests on its floor."]),
    ("ST-912", "Insert-press nest, body, bezel face up", "printed", "PA12-MJF", 1, build_st912, "S1", "JLC3DP MJF PA12",
     None, ["Body stands on its R64 front in the pocket, bezel face up."]),
    ("ST-913", "Insert-press nest, tower, wall face up", "printed", "PA12-MJF", 1, build_st913, "S1", "JLC3DP MJF PA12",
     None, ["Tower lies on its -X side; payload-side wall up."]),
    ("ST-921", "Pack welding nest", "printed", "PA12-MJF", 1, build_st921, "S1", "JLC3DP MJF PA12",
     None, ["Cell group (two ST-606 holders, four cells) upright; flip for the other end. Pack build plan step 3."]),
]
SPEC_ONLY = [("ST-922", "Pack blade adapter", "S1",
              "One head-side blade connector ST-609 in a printed holder; SMBus (SMBC, SMBD, GND) to the EV2400 and PACK+/- to "
              "4 mm sockets for the charger rack and the USB load. Drawn when ST-609 has a part number (Amphenol class, est).",
              15.0)]


def main():
    for pid in ("ST-211", "ST-210", "ST-310", "ST-311", "ST-606"):
        REGISTRY[pid].get()          # build the product parts first: a nested get() would stop this fixture's feat() records
    os.makedirs(OUT, exist_ok=True)
    for d in ("step", "stl", "drawings", "iso"):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    defs, rows = {}, []
    for pid, name, kind, mat, qty, fn, st, proc, usd, notes in FIX:
        P.PART_REV[pid] = REV
        pd = PartDef(pid, name, kind, mat, qty, fn, finish="Edges broken; machined faces as cut" if kind == "machined" else "",
                     tol="ISO 2768-m; pockets +0.4 side clearance as modelled" if kind == "machined" else "",
                     notes=[f"Fixture for station {st}. Process: {proc}."] + notes, group="9xx",
                     color=(0.55, 0.57, 0.6) if kind == "machined" else (0.25, 0.25, 0.27))
        defs[pid] = pd
    total_usd = 0.0
    n_sheets = len(defs)
    for i, (pid, name, kind, mat, qty, fn, st, proc, usd, notes) in enumerate(FIX, 1):
        pd = defs[pid]
        shape = pd.get()
        vol = shape.volume / 1000.0
        mass = vol * P.MAT[mat]["rho"] / 1000.0
        pd.mass_kg = mass
        price = usd if usd is not None else mass * 1000 * MJF_USD_G
        total_usd += price * qty
        export_step(shape, os.path.join(OUT, "step", f"{pid}.step"))
        if kind == "printed":
            export_stl(shape, os.path.join(OUT, "stl", f"{pid}.stl"))
        iso = D.iso_image(pd, os.path.join(OUT, "iso", f"{pid}.png"))
        fn_pdf, _ = D.draw_part(pd, os.path.join(OUT, "drawings"), i, n_sheets, iso)
        dst = os.path.join(OUT, "drawings", f"{pid}.pdf")
        if os.path.abspath(fn_pdf) != dst:
            shutil.move(fn_pdf, dst)
        bb = shape.bounding_box()
        rows.append(dict(id=pid, name=name, station=st, qty=qty, material=P.MAT[mat]["label"], process=proc,
                         size_mm=f"{bb.size.X:.0f} x {bb.size.Y:.0f} x {bb.size.Z:.0f}", mass_kg=round(mass, 3),
                         unit_usd=round(price, 2), unit_basis="MJF g x USD 0.275" if usd is None else "est (JLCCNC instant quote to confirm)",
                         line_eur=round(price * qty * USD_EUR, 2), features=len(pd.features)))
    for pid, name, st, spec, usd in SPEC_ONLY:
        total_usd += usd
        rows.append(dict(id=pid, name=name, station=st, qty=1, material="—", process="specification", size_mm="—", mass_kg="",
                         unit_usd=usd, unit_basis="est", line_eur=round(usd * USD_EUR, 2), features=0, spec=spec))
    with open(os.path.join(OUT, "fixtures.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "name", "station", "qty", "material", "process", "size_mm", "mass_kg", "unit_usd",
                                          "unit_basis", "line_eur", "features", "spec"])
        w.writeheader()
        w.writerows(rows)
    fc = fit_check_simple(defs)
    json.dump(fc, open(os.path.join(OUT, "fit-check.json"), "w"), indent=1)
    summary = dict(date=REV[1], rev=REV[0], total_usd=round(total_usd, 2), total_eur=round(total_usd * USD_EUR, 2),
                   usd_eur=USD_EUR, rows=rows, fit_check=fc)
    json.dump(summary, open(os.path.join(OUT, "fixtures.json"), "w"), indent=1)
    bad = [k for k, v in fc.items() if v["interference_mm3"] > 1.0 or not v["rests"]]
    print(f"fixtures: {len(rows)} lines, USD {total_usd:,.2f} = EUR {total_usd * USD_EUR:,.2f}; fit check "
          f"{'ok' if not bad else 'FAILED ' + str(bad)}")
    for r in rows:
        print(f"  {r['id']} {r['name']:<42} {r['size_mm']:>16} {r['mass_kg']!s:>7} kg  USD {r['unit_usd']:>8} x{r['qty']}")
    if bad:
        sys.exit(1)


def fit_check_simple(defs):
    """Rebuild each nest without the final translation and test the product part in place."""
    out = {}
    cases = [
        ("ST-901", Rot(180, 0, 0) * REGISTRY["ST-211"].get(), lambda p: _cart_nest_raw(17)[0]),
        ("ST-902", Rot(180, 0, 0) * REGISTRY["ST-210"].get(), lambda p: _cart_nest_raw(14)[0]),
        ("ST-911", REGISTRY["ST-310"].get(), lambda p: sweep_nest(p, 12.0, 8.0, 6.0)[0]),
        ("ST-912", Rot(0, 90, 0) * REGISTRY["ST-310"].get(), lambda p: sweep_nest(p, 25.0, 8.0, 6.0)[0]),
        ("ST-913", Rot(0, -90, 0) * REGISTRY["ST-311"].get(), lambda p: sweep_nest(p, 20.0, 8.0, 6.0)[0]),
        ("ST-921", Pos(0, 0, 4.0) * cell_group(), lambda p: defs["ST-921"].get()),
    ]
    for pid, part, mk in cases:
        nest = mk(part)
        inter = (nest & part).volume
        rest = (nest & (Pos(0, 0, -0.1) * part)).volume
        out[pid] = dict(interference_mm3=round(inter, 3), rests=rest > 0.5, contact_mm3_lowered_0p1=round(rest, 2))
    return out


if __name__ == "__main__":
    main()
