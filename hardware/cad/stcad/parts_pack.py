"""Production revisions of the battery pack ST-050 (Phase 8 deliverable 2, D88, D107, D109, D122).

Moulded from 500 heads (D107), MJF from the same STEP at 100 (D88). The pack keeps its outline (50 x 50 x 103, now with
R2 vertical edges and 0.5 deg draft, never wider than P1), the blade connector position and the ST-602 board ribs (D58).
The customer swaps the pack but never opens it (D13); the factory can, with a 2.5 mm key.

Seal (Q106, pending): D98's 3.0 mm cord needs a land 7.2 wide (1.5 + 4.2 + 1.5). The pack's long walls are 2.4 thick
with the cells 0.65 mm inside them, and any land wider than the wall is an undercut for both shells (it hangs over the
cells), so the cord would need four 100 mm lifters. The shells are sealed like the bezel and door instead (D126, D128):
die-cut 1.6 mm closed-cell silicone foam ST-610 rev D on the lower shell's wall top, squeezed to 1.0 by a 0.8 x 1.0
hard-stop rim on the upper shell's outer edge. The foam seals round the four screws itself (as the bezel's).

The split moves up 2.5 mm (Z 77.5 -> 80.0) so the blade connector sits in a closed window in the lower shell, bonded and
sealed with neutral-cure RTV silicone; two posts behind it take the mating force.

Light pipe (Q107, pending): rev C's TPU lip printed on a PETG pipe cannot be moulded onto clear PC without a two-shot
tool. Rev D: clear PC pipe, no lip; the window is sealed from outside by a die-cut polyester overlay ST-613 (0.15 mm
hardcoated PET Autotex V150 + 0.06 mm 3M 467MP adhesive) in a 0.3 mm recess, with a clear window over the pipe. The finger presses the
overlay, the overlay presses the pipe, the pipe presses the gauge button 0.3 mm in (D59 travel unchanged).
"""
import math

from build123d import Pos, Rot, Plane, extrude, Circle, Rectangle, RectangleRounded, offset

from . import params as P
from .core import cyl, box, feat
from .parts_misc import PX0, PX1, PZ0, PK_Y1, PK_CX, PK_CZ, PK_W, PK_BOSS, PK_YB, _board_rib

DRAFT = 0.5                          # deg, side walls (outline kept: the shells only get smaller away from the split)
Y0, Y1 = P.PACK_Y0, PK_Y1            # -18, 85
CY = (Y0 + Y1) / 2
ZTOP = PZ0 + P.PACK["H"]             # 103
ZS = PK_CZ + 2.0                     # split: lower shell land (Z 80; P1 77.5)
FOAM = dict(t=1.6, t_fit=1.0, rim_w=0.8)
ZU = ZS + FOAM["t_fit"]              # upper shell face inside the rim (Z 81)
R_OUT, R_IN = 2.0, 1.0
FLOOR = PZ0 + PK_W                   # 55.4
ROOF = ZTOP - PK_W                   # 100.6
CONN = dict(x=(PK_CX - 10.1, PK_CX + 10.1), z=(PK_CZ - 8.5 - 0.1, PK_CZ - 0.5 + 0.1))   # window 20.2 x 8.2 (connector 20 x 8)
POSTS_X = ((PK_CX - 10.0, PK_CX - 7.5), (PK_CX + 7.5, PK_CX + 10.0))
LP_Z = PZ0 + 38.0                    # light pipe centre (P1)
LP_WIN = (PX0 + 10, PX1 - 10, LP_Z - 4.0, LP_Z + 4.0)
OVL = (PK_CX - 19.0, PK_CX + 19.0, LP_Z - 8.0, LP_Z + 8.0, 0.30)   # overlay recess 38 x 16 x 0.3
PAD_Y = Y1 - PK_W - 0.4              # 82.2: flat pad on the +Y wall inside, the pipe flange seats on it
LP_FRONT = Y1 - OVL[4]               # 84.7: pipe front face, under the overlay
LP_END = PK_YB + P.BATT_BOARD["T"] + 2.0   # 78.0: as P1 (D59)
CELL_C = [(-11.1, -11.1), (11.1, -11.1), (-11.1, 11.1), (11.1, 11.1)]


def outline():
    return RectangleRounded(P.PACK["W"], P.PACK["L"], R_OUT)


def inner():
    return RectangleRounded(P.PACK["W"] - 2 * PK_W, P.PACK["L"] - 2 * PK_W, R_IN)


def _ext(face, z0, h, down, taper=DRAFT):
    """Face centred on the pack axis, extruded from z0 up (down=False) or down by h, shrinking by `taper` deg."""
    pl = Plane(origin=(PK_CX, CY, z0), x_dir=(1, 0, 0), z_dir=(0, 0, -1 if down else 1))
    return extrude(pl * face, h, taper=taper)


# ============================================================================== ST-605 lower shell, rev D
def build_pack_lower_prod():
    s = _ext(outline(), ZS, ZS - PZ0, True)
    s -= _ext(inner(), ZS + 0.01, ZS + 0.01 - FLOOR, True)
    feat("land", "wall top 2.4", (PX0 + 1.2, CY, ZS), "Z", None,
         "seal land: foam ST-610 rev D on the inner 1.6, the upper shell's rim stops on the outer 0.8; flat 0.15")
    for (x, y) in PK_BOSS:
        s += cyl(3.5, ZS - PZ0 - 0.2, x, y, PZ0 + 0.2)
        s -= cyl(P.CLEAR["M3"] / 2, ZS - PZ0 + 2, x, y, PZ0 - 1)
        s -= cyl(3.0, 3.0, x, y, PZ0 - 0.01)
    feat("cbore", "3.4 / 6 x 3", (PK_BOSS[0][0], PK_BOSS[0][1], PZ0), "Z", None,
         "4x M3x30 ISO 4762 into the upper shell's inserts; boss cored by the counterbore", 4)
    s -= box(CONN["x"][0], CONN["x"][1], Y0 - 1, Y0 + PK_W + 1, CONN["z"][0], CONN["z"][1])
    feat("opening", "20.2 x 8.2", (PK_CX, Y0, (CONN["z"][0] + CONN["z"][1]) / 2), "Y", None,
         "blade connector ST-608 window, closed above (P1: notch open to the split); connector bonded with RTV silicone")
    for (x0, x1) in POSTS_X:
        s += box(x0, x1, Y0 + PK_W + 9.6, Y0 + PK_W + 11.8, FLOOR - 0.01, CONN["z"][1] - 2.6)
    feat("rib", "2.5 x 2.2", (POSTS_X[0][0], Y0 + PK_W + 9.6, FLOOR), "Z", CONN["z"][1] - 2.6 - FLOOR,
         "2x posts behind the connector: take the mating force; 0.2 clear of the cell holder", 2)
    s -= box(PX0 + 6, PX1 - 6, Y0 + 20, Y1 - 20, PZ0 - 0.01, PZ0 + 0.6)
    feat("pocket", "38 x 63", (PK_CX, CY, PZ0), "Z", 0.6, "label recess, pack serial CANPK (D112)")
    s += _board_rib(PK_CZ - P.BATT_BOARD["H"] / 2, True)
    feat("slot", "1.7 x 7", (PK_CX, PK_YB + 0.8, PK_CZ - P.BATT_BOARD["H"] / 2), "Z", 2.0,
         "grooved rib: bottom edge of the battery board ST-602 (D58, unchanged)")
    return s


LOWER_TOOL = dict(
    parting=("Z", ZS),
    gates=[(PX1, CY, ZS - 1.0, "front")],
    ejectors=[(PK_CX + dx, y, FLOOR, "Z") for dx in (-8.0, 8.0) for y in (10.0, 40.0, 62.0)]
    + [(PK_CX, PK_YB + 0.8, PK_CZ - P.BATT_BOARD["H"] / 2 + 2.0, "Z")],
)


# ============================================================================== ST-612 upper shell, rev D
def build_pack_upper_prod():
    s = _ext(outline(), ZU, ZTOP - ZU, False)
    s += Pos(PK_CX, CY, ZS) * extrude(outline() - offset(outline(), -FOAM["rim_w"]), FOAM["t_fit"] + 0.01)
    feat("land", "rim 0.8 x 1.0", (PX0 + 0.4, CY, ZS), "-Z", FOAM["t_fit"],
         "hard-stop rim on the lower shell's land; foam 1.6 -> 1.0 inside it")
    s -= _ext(inner(), ZU - 0.01, ROOF - ZU + 0.01, False)
    for (x, y) in PK_BOSS:
        s += cyl(3.5, ROOF - ZU + 0.5, x, y, ZU)
        s -= cyl(P.INSERT["M3"][0] / 2, P.INSERT["M3"][1], x, y, ZU - 0.01)
    feat("insert", "M3", (PK_BOSS[0][0], PK_BOSS[0][1], ZU), "Z", P.INSERT["M3"][1],
         "4x brass inserts M3, ultrasonic (moulded) or heat-set (MJF); boss faces seal on the foam pads", 4)
    s += box(LP_WIN[0] - 2.5, LP_WIN[1] + 2.5, PAD_Y, Y1 - PK_W + 0.3, LP_WIN[2] - 2.6, LP_WIN[3] + 2.6)
    feat("pad", "35 x 13.2", (PK_CX, PAD_Y, LP_Z), "-Y", 0.4, "flat seat for the light-pipe flange round the window")
    s -= box(LP_WIN[0], LP_WIN[1], PAD_Y - 0.5, Y1 + 1, LP_WIN[2], LP_WIN[3])
    feat("opening", "30 x 8", (PK_CX, Y1, LP_Z), "-Y", None, "light pipe ST-611 rev D window")
    s -= box(OVL[0], OVL[1], Y1 - OVL[4], Y1 + 1, OVL[2], OVL[3])
    feat("pocket", "38 x 16", (PK_CX, Y1, LP_Z), "-Y", OVL[4], "overlay ST-613 recess: the 0.21 overlay sits 0.09 under the face")
    s -= Pos(PK_CX, 44, ZTOP - 0.4) * extrude(RectangleRounded(30, 40, 3), 0.5)
    feat("pocket", "30 x 40", (PK_CX, 44, ZTOP), "-Z", 0.4, "recess on the top (as P1)")
    s += _board_rib(PK_CZ + P.BATT_BOARD["H"] / 2, False)
    feat("slot", "1.7 x 7", (PK_CX, PK_YB + 0.8, PK_CZ + P.BATT_BOARD["H"] / 2), "-Z", 2.0,
         "grooved rib: top edge of the battery board ST-602 (D58, unchanged)")
    return s


UPPER_TOOL = dict(
    parting=("Z", ZS),
    gates=[(PX1, CY, ZS + 1.5, "front")],
    ejectors=[(PK_CX + dx, y, ROOF, "-Z") for dx in (-8.0, 8.0) for y in (10.0, 40.0, 62.0)]
    + [(PK_CX, PK_YB + 0.8, PK_CZ + P.BATT_BOARD["H"] / 2 - 2.0, "-Z")],
)


# ============================================================================== ST-610 pack seal, rev D (die-cut foam)
def foam_610_face():
    band = offset(outline(), -FOAM["rim_w"]) - inner()
    for (x, y) in PK_BOSS:
        band += Pos(x - PK_CX, y - CY) * Circle(3.5)
    band = band & offset(outline(), -FOAM["rim_w"])
    for (x, y) in PK_BOSS:
        band -= Pos(x - PK_CX, y - CY) * Circle(1.8)
    return band


def build_pack_foam(t=FOAM["t"]):
    s = Pos(PK_CX, CY, ZS) * extrude(foam_610_face(), t)
    feat("land", "1.6 -> 1.0", (PX0 + 1.6, CY, ZS), "Z", t,
         "die-cut HT-800 1.6; band 1.6 wide on the wall top, pads 7 round the screws, holes 3.6; PSA on the lower shell")
    return s


# ============================================================================== ST-606 cell holder, rev D (local, as P1)
HOLD = dict(w_back=44.6, w_front=43.0, chamfer=1.5, t=3.0, floor=1.0, pocket=21.9, window=16.0)


def _sq(w, c):
    h = w / 2
    from build123d import Polygon
    return Polygon((-h + c, -h), (h - c, -h), (h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c), (-h, -h + c), align=None)


def build_cell_holder_prod():
    """Local frame as P1: XZ plate, centre of the 2 x 2 cells at the origin, back face Y 0, pockets open toward +Y."""
    pl = Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    s = extrude(pl * _sq(HOLD["w_back"], HOLD["chamfer"]), HOLD["floor"])
    s += Pos(0, HOLD["floor"] - 0.01, 0) * extrude(pl * _sq(HOLD["w_front"], HOLD["chamfer"]), HOLD["t"] - HOLD["floor"] + 0.01)
    for (dx, dz) in CELL_C:
        s -= cyl(HOLD["pocket"] / 2, HOLD["t"], dx, HOLD["floor"], dz, "Y")
        s -= cyl(HOLD["window"] / 2, HOLD["t"] + 2, dx, -1, dz, "Y")
    feat("pocket", "21.9", (11.1, HOLD["floor"], 11.1), "Y", HOLD["t"] - HOLD["floor"],
         "4x cell pockets, 1 deg draft; open to the edge where the wall would be under 0.8", 4)
    feat("opening", "16", (11.1, 0, 11.1), "Y", None, "4x windows for the nickel strip (D60 notches kept)", 4)
    for sx in (-1, 1):
        s -= box(min(sx * 19.5, sx * 23.0), max(sx * 19.5, sx * 23.0), -1, HOLD["t"] + 1, -3, 3)
    feat("slot", "6 x 3.5", (21.0, 1.5, 0), "X", None, "2x wire passage at mid-height (D60)", 2)
    return s


HOLDER_TOOL = dict(
    parting=("Y", 0.0),
    gates=[(HOLD["w_back"] / 2, 0.5, 15.0, "front")],
    ejectors=[(0.0, HOLD["t"], 0.0, "Y"), (0.0, HOLD["t"], 20.0, "Y"), (0.0, HOLD["t"], -20.0, "Y"),
              (20.0, HOLD["t"], 0.0, "Y"), (-20.0, HOLD["t"], 0.0, "Y")],
)


# ============================================================================== ST-611 light pipe, rev D (world)
def build_light_pipe_prod():
    s = box(PK_CX - 14.6, PK_CX + 14.6, LP_END, LP_FRONT, LP_Z - 3.6, LP_Z + 3.6)
    feat("pad", "29.2 x 7.2", (PK_CX, LP_FRONT, LP_Z), "Y", LP_FRONT - LP_END,
         "clear PC; slides 0.3 in the 30 x 8 window; front face polished, flush under the overlay")
    s += box(PK_CX - 16.6, PK_CX + 16.6, PAD_Y - 1.0, PAD_Y, LP_Z - 5.6, LP_Z + 5.6)
    feat("flange", "33.2 x 11.2 x 1.0", (PK_CX, PAD_Y, LP_Z), "Y", 1.0, "seats on the flat pad inside the wall; no lip (rev C: TPU)")
    s += box(PK_CX - 2.5, PK_CX + 2.5, LP_END - 0.2, LP_END, LP_Z - 2.5, LP_Z + 2.5)
    feat("boss", "5 x 5 x 0.2", (PK_CX, LP_END - 0.2, LP_Z), "-Y", 0.2, "flat boss 0.3 over the gauge button SW1 (D59)")
    return s


PIPE_TOOL = dict(
    parting=("Y", PAD_Y),
    gates=[(PK_CX + 16.6, PAD_Y - 0.5, LP_Z, "top")],
    ejectors=[(PK_CX - 15.6, PAD_Y - 1.0, LP_Z, "-Y"), (PK_CX + 15.6, PAD_Y - 1.0, LP_Z, "-Y")],
)


# ============================================================================== ST-613 window overlay (new, die-cut)
def build_overlay():
    pl = Plane(origin=(0, Y1 - 0.05, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    f = Pos(PK_CX, -LP_Z) * RectangleRounded(OVL[1] - OVL[0] - 0.4, OVL[3] - OVL[2] - 0.4, 1.0)
    s = extrude(pl * f, 0.21)
    feat("land", "37.6 x 15.6 x 0.21", (PK_CX, Y1, LP_Z), "-Y", 0.21,
         "hardcoated PET 0.15 (Autotex V150) + 0.06 acrylic PSA (3M 467MP); clear window 30 x 8 over the pipe")
    return s


# ============================================================================== flat die-cut foam gaskets (deliverable 2)
def flat_gasket(outer, opening, holes, t=FOAM["t"]):
    """Gasket sketched flat in XY, Z 0..t: outer/opening as (w, h, r), holes as [(x, y, d)]."""
    f = RectangleRounded(*outer) - RectangleRounded(*opening)
    for (x, y, d) in holes:
        f -= Pos(x, y) * Circle(d / 2)
    return extrude(f, t)


def build_bezel_foam():
    """ST-327 rev D: inside the bezel's 1.0 rim (D126). Y along the bezel, Z up -> sketched as X, Y."""
    s = flat_gasket((116.0, 70.0, 5.0), (102.0, 65.0, 1.0), [(y, z, 3.4) for y in (-55.5, 55.5) for z in (-28.0, 0.0, 28.0)])
    feat("land", "116 x 70", (0, 0, 0), "Z", FOAM["t"], "die-cut HT-800 1.6; opening 102 x 65; 6 holes 3.4 on the bezel screws")
    return s


def build_door_foam():
    """ST-325 rev D: inside the door's 1.0 rim (D128)."""
    s = flat_gasket((64.0, 64.0, 3.0), (57.0, 57.0, 2.0), [])
    feat("land", "64 x 64", (0, 0, 0), "Z", FOAM["t"], "die-cut HT-800 1.6; opening 57 x 57 R2; band 3.5 wide")
    return s
