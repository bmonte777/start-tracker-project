"""Production revisions of the moulded covers (Phase 8 deliverable 2, D88, D107, D122, D124-D127).

Injection-moulded in aluminium tools from 500 heads (D107); MJF PA12 from the same STEP at 100 heads. The P1 builders
in parts_misc.py are not touched: P1 is built to its own revisions.

Seals (D98, D125-D127): 3.0 mm NBR 70 cord in a 4.2 wide groove, 2.27 +-0.08 deep (stack-up S12b-FIX: squeeze 16.1-28.9 %
worst case; D98's text says 2.15, which gives 32.8 % at worst and fails), cut into a 1.0 mm moulded rim that is the hard
stop. The rim is the thickness of the flat gasket it replaces, so outer faces do not move. Screws sit outside the cord
loop; the groove bends round each screw pad with a bend radius of at least 6 mm (2 x cord).
Bezel (D126): die-cut closed-cell silicone foam 1.6 mm squeezed to 1.0 by a hard-stop rim on its edge.
Battery door: D127's radial seal does not fit (see ST-318 below); foam gasket as the bezel, Q105 pending.
"""
import math

from build123d import Pos, Rot, extrude, Circle, Rectangle, RectangleRounded, offset

from . import params as P
from .core import cyl, box, feat
from .parts_misc import (G, XB0, XB1, BZ, BY, YC, BOARD_ZC, BOARD_X, BTN_Y, BTN_Z, USB_A, USB_B, JACK, LED, BEZEL_SCREWS,
                         BOARD_HOLES, USB_PROD_OPEN, USB_PROD_LAND, USB_PROD_LAND_H, USB_PROD_RECESS, PX0, PX1, PZ0, YD)
from .parts_struct import COVER_X, plate_yz, plate_xz

CORD = dict(cs=3.0, w=4.2, depth=2.27, depth_tol=0.08, wall=1.5, bend=6.0)
DRAFT_TEX, DRAFT = 2.0, 1.0          # deg: textured A-side faces, other faces parallel to the draw


def _rounded(face, r_open, r_close):
    """Convex corners at least r_open, concave corners at least r_close."""
    f = offset(offset(face, -r_open), r_open)
    return offset(offset(f, r_close), -r_close)


def cord_region(outline, screws, inset=3.6, r_screw=7.5, r_bend=CORD["bend"]):
    """2D region whose boundary is the cord centreline: the outline inset by `inset`, bitten round every screw (radius
    r_screw about the screw centre, so the cord bends at r_screw there) and rounded to r_bend elsewhere."""
    reg = offset(outline, -inset)
    for (x, y) in screws:
        reg -= Pos(x, y) * Circle(r_screw)
    return _rounded(reg, 8.0, r_bend)


def perimeter(face):
    return sum(f.outer_wire().length for f in face.faces())


def oring_for(length):
    """Standard O-ring for a groove centreline of `length`: cross-section 3.0, stretched 1-3 % on fitting."""
    d_mean = length / math.pi
    lo, hi = d_mean / 1.03 - CORD["cs"], d_mean / 1.01 - CORD["cs"]
    return dict(path_mm=round(length, 1), id_range=(round(lo, 1), round(hi, 1)), id_nominal=round((lo + hi) / 2))


# ============================================================================== ST-319 top cover, rev D (D125)
ZR = P.Z_BODY_TOP                    # rim face = hard stop on the body ledge (Z 125)
ZP = ZR + G                          # plate underside (Z 126, as P1)
ZT = ZP + 3.0                        # top face (Z 129, as P1)
_cx0, _cx1 = -152.0 + 12.0, COVER_X[1] + 3 - 12.0          # outline corner centres (R12)
_cy0, _cy1 = P.BODY_Y_MIN + 12.0, P.BODY_Y_MAX - 12.0
_k = 7.5 / math.sqrt(2)
COVER_PROD_SCREWS = [(_cx0 - _k, _cy0 - _k), (-121.0, P.BODY_Y_MIN + 4.5), (_cx1 + _k, _cy0 - _k),
                     (COVER_X[1] - 1.5, -17.5), (COVER_X[1] - 1.5, 15.0), (COVER_X[1] - 1.5, 47.5),
                     (_cx1 + _k, _cy1 + _k), (-121.0, P.BODY_Y_MAX - 4.5), (_cx0 - _k, _cy1 + _k),
                     (-147.5, 47.5), (-147.5, 15.0), (-147.5, -17.5)]
GNSS_C, GNSS_S = (-121.0, 40.0), 28.0        # patch 25 x 25 (ST-512): pocket 28 x 28 (P1: 34 x 34 at -120)
LEVEL = (-138.0, 62.0)


def cover_outline():
    return Pos((P.BODY_X_MIN + COVER_X[1] + 3) / 2, (P.BODY_Y_MIN + P.BODY_Y_MAX) / 2) * \
        RectangleRounded(COVER_X[1] + 3 - P.BODY_X_MIN, P.BODY_Y_MAX - P.BODY_Y_MIN, 12)


def cover_cord():
    return cord_region(cover_outline(), COVER_PROD_SCREWS)


def cover_inner():
    """Underside area inside the rim (over the body opening)."""
    return offset(cover_cord(), -(CORD["w"] / 2 + CORD["wall"]))


def build_cover_prod():
    f = cover_outline()
    R = cover_cord()
    inner = cover_inner()
    s = Pos(0, 0, ZR) * extrude(f, ZT - ZR, taper=DRAFT_TEX)                 # sides in the cavity, textured: 2 deg
    s -= Pos(0, 0, ZR - 0.01) * extrude(inner, G + 0.01, taper=DRAFT)          # recess inside the rim, 1 deg walls
    feat("land", "rim 1.0", (P.BODY_X_MIN, -20, ZR), "-Z", G, "hard-stop rim on the body ledge (replaces gasket ST-324); "
         "flat 0.05 per 40, no draft-side sink")
    groove = offset(R, CORD["w"] / 2) - offset(R, -CORD["w"] / 2)
    s -= Pos(0, 0, ZR - 0.01) * extrude(groove, CORD["depth"] + 0.01)
    feat("groove", f"{CORD['w']} x {CORD['depth']}", (P.BODY_X_MIN + 3.6, 15, ZR), "-Z", CORD["depth"],
         f"cord groove +-{CORD['depth_tol']} deep, walls 0-0.5 deg; O-ring 3.0 cs, length {perimeter(R):.0f} on the centreline")
    # ribs: 1.5 wide (50 % of the 3.0 wall), 2.5 deep, 1 deg draft, joined to the rim wall
    ribs = (Pos(-121.0, -12.0) * Rectangle(1.5, 70.0) + Pos(-121.0, -25.0) * Rectangle(46.0, 1.5)
            + Pos(-121.0, 5.0) * Rectangle(46.0, 1.5))
    ribs = ribs & offset(inner, 0.3)
    s += Pos(0, 0, ZP + 0.01) * Rot(180, 0, 0) * extrude(Rot(180, 0, 0) * ribs, 2.5 + 0.01, taper=DRAFT)
    feat("rib", "1.5 x 2.5", (-121, -12, ZP), "-Z", 2.5, "3 ribs, root R0.5, 1 deg draft; gate on the -Y end of the long rib", 3)
    # GNSS window: 1.5 skin over the patch (25 x 25)
    s -= Pos(GNSS_C[0], GNSS_C[1], ZP - 0.01) * extrude(RectangleRounded(GNSS_S, GNSS_S, 3), 1.5 + 0.01, taper=DRAFT)
    feat("pocket", f"{GNSS_S:.0f} x {GNSS_S:.0f}", (GNSS_C[0], GNSS_C[1], ZP), "Z", 1.5,
         "GNSS window, 1.5 skin; patch ST-512 25 x 25 stuck underneath (P1: 34 x 34)")
    # QR label recess, top
    s -= Pos(-120, -20, ZT - 0.5) * extrude(RectangleRounded(26, 26, 2), 0.6)
    feat("pocket", "26 x 26", (-120, -20, ZT), "-Z", 0.5, "QR label recess (ST-803)")
    # bubble level: pocket from the top, boss below so the floor skin is 1.3 (P1: 0.5)
    s += Pos(LEVEL[0], LEVEL[1], ZP + 0.01) * Rot(180, 0, 0) * extrude(Circle(7.0), 0.8 + 0.01, taper=DRAFT)
    s -= cyl(6.1, 2.6, LEVEL[0], LEVEL[1], ZT - 2.5)
    feat("pocket", "12.2", (LEVEL[0], LEVEL[1], ZT), "-Z", 2.5, "bubble level ST-321, glued; 0.8 boss below (floor 1.3)")
    for (x, y) in COVER_PROD_SCREWS:
        s -= cyl(P.CLEAR["M3"] / 2, ZT - ZR + 2, x, y, ZR - 1)
    feat("thru", "3.4", COVER_PROD_SCREWS[0] + (ZT,), "-Z", None, "12x M3x10 ISO 7380, outside the cord; cored, ejector sleeves", 12)
    return s


COVER_TOOL = dict(
    parting=("Z", ZR),
    gates=[(-121.0, -47.0, ZP - 1.2, "top")],
    ejectors=[(-121.0, -25.0, ZP - 2.5, "-Z"), (-121.0, 5.0, ZP - 2.5, "-Z"), (-121.0, 22.0, ZP - 2.5, "-Z"),
              (-138.0, -25.0, ZP - 2.5, "-Z"), (-104.0, -25.0, ZP - 2.5, "-Z"), (LEVEL[0], LEVEL[1], ZP - 0.8, "-Z"),
              (-104.0, 70.0, ZR, "-Z"), (-121.0, 77.0, ZR, "-Z")],
)


# ============================================================================== ST-315 bezel, rev E (D126)
FOAM = dict(t=1.6, t_fit=1.0, rim_w=1.0)
BOSS_OD = 6.0                        # mainboard bosses: wall 1.75 round a 2.5 hole (58 % of the 3.0 wall; rev D: 7.0)


def bezel_outline():
    return Pos(YC, (BZ[0] + BZ[1]) / 2) * RectangleRounded(2 * BY, BZ[1] - BZ[0], 6)


def build_bezel_prod():
    """Rev D (sealed USB-C, D105) plus: hard-stop rim 1.0 x 1.0 on the inner-face edge with the foam gasket inside it
    (D126), 2 deg draft on the textured edge, D99 45 deg chamfer behind the OLED window, mainboard bosses 6.0 OD."""
    from build123d import Plane
    from .parts_misc import build_bezel
    s = build_bezel(prod=True)
    f = bezel_outline()
    # drafted edge: the outline shrinks 2 deg toward the outer face (cavity side)
    pl = Plane(origin=(XB1 + 0.01, 0, 0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0))
    env = extrude(pl * (Pos(-YC, (BZ[0] + BZ[1]) / 2) * RectangleRounded(2 * BY, BZ[1] - BZ[0], 6)), 3.2, taper=DRAFT_TEX)
    s -= plate_yz(offset(f, 4.0), XB0 - 0.1, 3.1) - env
    # D99: 45 deg chamfer through the bezel behind the window (limiting edge 2 mm from the glass)
    plw = Plane(origin=(XB0 + 1.2 - 0.01, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    s -= extrude(plw * (Pos(YC, BOARD_ZC + 16) * Rectangle(34, 18)), 3.0 - 1.2 + 0.02, taper=-45)
    feat("opening", "34 x 18 + 45 deg", (XB0, YC, BOARD_ZC + 16), "X", None,
         "OLED window: recess 38.4 x 22.4 x 1.2 for ST-326, 45 deg chamfer to the inner face (D99)")
    # mainboard bosses 7.0 -> 6.0 OD, 1 deg draft
    for (y, z) in BOARD_HOLES:
        s -= cyl(3.6, BOARD_X - XB1 + 0.5, XB1 + 0.001, y, z, "X")
        plb = Plane(origin=(XB1 - 0.01, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
        s += extrude(plb * (Pos(y, z) * Circle(BOSS_OD / 2)), BOARD_X - XB1 + 0.01, taper=DRAFT)
        s -= cyl(1.25, 6.5, BOARD_X - 5.5, y, z, "X")
    feat("boss", f"{BOSS_OD} / 2.5", (BOARD_X, YC + 46, BOARD_ZC + 26), "-X", 5.5,
         "4x mainboard bosses, M3x6 thread-forming; 1 deg draft (rev D: 7.0 OD)", 4)
    # hard-stop rim on the inner face edge: 1.0 tall (the foam's fitted thickness), 1.0 wide
    rim = f - offset(f, -FOAM["rim_w"])
    s += plate_yz(rim, XB1 - 0.01, FOAM["t_fit"] + 0.01)
    feat("land", "rim 1.0 x 1.0", (XB1 + FOAM["t_fit"], YC, BZ[1] - 0.5), "X", FOAM["t_fit"],
         "hard-stop rim on the body end face; foam gasket 1.6 -> 1.0 inside it (D126)")
    return s


BEZEL_TOOL = dict(
    parting=("X", XB1),
    gates=[(XB1 + 0.5, YC, BZ[0] + 0.5, "left")],
    ejectors=[(XB1 + 1.0, YC - 58.5 + 0.5, z, "X") for z in (60.0, 112.0)]
    + [(XB1 + 1.0, YC + 58.5 - 0.5, z, "X") for z in (60.0, 112.0)]
    + [(BOARD_X, y, z, "X") for (y, z) in BOARD_HOLES],
)


# ============================================================================== ST-317 tray, rev D
def build_tray_prod():
    """P1 tray in PA66-GF30: floor and flange 2.0, rails 1.6 (as P1) with 1 deg draft (0.2 clear of the pack at the root,
    0.5 at the top), R0.5 inside corners, and the two front-flange holes as slots open to the top edge: no side action."""
    w = 2.0
    s = box(PX0 - 1.8, PX1 + 1.8, P.PACK_Y0 - 2, YD - 2, PZ0 - w, PZ0)                  # floor
    for xc in (PX0 - 1.0, PX1 + 1.0):                                                    # rails 1.6 at the root
        s += Pos(xc, (P.PACK_Y0 - 2 + YD - 6) / 2, PZ0 - 0.01) * extrude(Rectangle(1.6, YD - 6 - P.PACK_Y0 + 2), 18.01, taper=DRAFT)
    feat("rib", "1.6 x 18", (PX0 - 1.0, 40, PZ0), "Z", 18.0, "2x side rails, 1 deg draft, root R0.5; 0.2 clear of the pack", 2)
    s += box(PX0 - 1.8, PX1 + 1.8, YD - 4, YD - 2, PZ0 - w, PZ0 + 18)                   # front flange
    s += box(PX0 - 1.8, PX1 + 1.8, P.PACK_Y0 - 2, P.PACK_Y0, PZ0, PZ0 + 4)             # rear stop lip
    for x in (PX0 + 10, PX1 - 10):
        s -= box(x - 1.7, x + 1.7, YD - 5, YD - 1, PZ0 + 9, PZ0 + 19)
        s -= cyl(1.7, 6, x, YD - 5, PZ0 + 9, "Y")
    feat("slot", "3.4 U", (PX0 + 10, YD - 2, PZ0 + 9), "-Y", None, "2x screw slots open to the top edge (P1: holes); M3x6 to the door", 2)
    s -= Pos((PX0 + PX1) / 2, 40, PZ0 - w - 0.1) * extrude(RectangleRounded(30, 60, 6), w + 0.2)
    feat("opening", "30 x 60 R6", ((PX0 + PX1) / 2, 40, PZ0 - w), "Z", None, "floor window (weight); shut-off")
    return s


TRAY_TOOL = dict(
    parting=("Z", PZ0 - 2.0),
    gates=[((PX0 + PX1) / 2, P.PACK_Y0 - 1, PZ0 + 2.0, "top")],
    ejectors=[(PX0 + 5, 0.0, PZ0 - 2.0, "-Z"), (PX1 - 5, 0.0, PZ0 - 2.0, "-Z"), (PX0 + 5, 70.0, PZ0 - 2.0, "-Z"),
              (PX1 - 5, 70.0, PZ0 - 2.0, "-Z"), ((PX0 + PX1) / 2, 80.0, PZ0 - 2.0, "-Z"), ((PX0 + PX1) / 2, 0.0, PZ0 - 2.0, "-Z")],
)


# ============================================================================== ST-318 battery door, rev D (Q105 pending)
# D127 (radial seal) does not fit: below the opening the body has 3.5 mm including its floor wall, so no sealing collar
# and groove can go round it, and the tray, fixed to the door, is wider than a plug ring's bore can be. Carried on with
# Q105 (pending): the bezel's foam gasket (D126) on a hard-stop rim, held by two top hooks inside the opening and two
# bottom tongues (P1: two hooks through slots outside the gasket).
DOOR_W, DOOR_Z = 66.0, (PZ0 - 7.0, PZ0 + P.PACK["H"] + 9.0)     # P1: 62 wide
DOOR_OPEN_TOP = PZ0 + P.PACK["H"] + 3.0                         # body opening top edge (Z 106)
DOOR_HOOKS_X = (PX0 + 8, PX1 - 8)
HOOK_Z = (PZ0 + P.PACK["H"] + 1.3, PZ0 + P.PACK["H"] + 2.8, DOOR_OPEN_TOP + 0.8)   # arm 104.3-105.8, lip to 106.8
DOOR_TONGUE_X = ((PX0 + PX1) / 2 - 18, (PX0 + PX1) / 2 + 18)
TONGUE_Z = (P.Z_BODY_BOT - 1.5, P.Z_BODY_BOT - 0.2, P.Z_BODY_BOT + 1.2)           # under the body, lip 1.2 into its groove


def door_outline():
    xc = (PX0 + PX1) / 2
    return Pos(xc, (DOOR_Z[0] + DOOR_Z[1]) / 2) * RectangleRounded(DOOR_W, DOOR_Z[1] - DOOR_Z[0], 4)


def build_door_prod():
    """Door plate 66 x 66 x 3 (P1 62 x 66), outer face and edges in the cavity (2 deg, textured), finger grip; on the inner
    face a 1.0 x 1.0 hard-stop rim with the foam gasket inside it; two top hooks and two bottom tongues,
    formed by lifters; tray bosses with a 1.0 skin to the outer face. Hooks: two top hooks pass through the opening itself
    and catch behind its top edge; two bottom tongues hook into a groove under the body. No slot in the body wall is
    outside the gasket (P1's hook slots were: a leak path)."""
    from build123d import Plane
    xc = (PX0 + PX1) / 2
    f = door_outline()
    pl = Plane(origin=(0, YD - 1.0, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    # Plane with z_dir +Y: sketch v maps to -Z, so mirror the sketch in v
    fm = Pos(xc, -(DOOR_Z[0] + DOOR_Z[1]) / 2) * RectangleRounded(DOOR_W, DOOR_Z[1] - DOOR_Z[0], 4)
    s = extrude(pl * fm, 4.0, taper=DRAFT_TEX)                                       # rim face Y YD-1 to outer face YD+3
    s -= plate_xz(offset(f, -1.0), YD, 1.01)                                         # inside the rim: inner face at YD
    feat("land", "rim 1.0 x 1.0", (xc, YD - 1.0, DOOR_Z[1] - 0.5), "-Y", 1.0,
         "hard-stop rim on the body wall; foam gasket 1.6 -> 1.0 inside it (Q105, as D126)")
    plg = Plane(origin=(0, YD + 3.0 - 0.01, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    s += extrude(plg * (Pos(xc, -(PZ0 + 24)) * RectangleRounded(28, 12, 2)), 4.01, taper=DRAFT_TEX)      # finger grip
    feat("pad", "28 x 12", (xc, YD + 3, PZ0 + 24), "Y", 4.0, "finger grip, 2 deg, textured")
    yw = P.BODY_Y_MAX - P.BODY_WALL                                                  # body wall inner face (Y 86)
    for x in DOOR_HOOKS_X:                                                           # top hooks inside the opening, lips up
        s += box(x - 3.5, x + 3.5, yw - 2.0, YD + 0.5, HOOK_Z[0], HOOK_Z[1])
        s += box(x - 3.5, x + 3.5, yw - 2.0, yw - 0.5, HOOK_Z[0], HOOK_Z[2])
    feat("snap", "7 x 1.5", (DOOR_HOOKS_X[0], YD, HOOK_Z[0]), "-Y", YD - yw + 2.0,
         f"2x top hooks through the opening, lip {HOOK_Z[2] - DOOR_OPEN_TOP:.1f} behind its top edge; 0.8 flex above the pack; lifters", 2)
    for x in DOOR_TONGUE_X:                                                          # bottom tongues under the body, lips up
        s += box(x - 5.0, x + 5.0, yw - 2.5, YD + 0.5, TONGUE_Z[0], TONGUE_Z[1])
        s += box(x - 5.0, x + 5.0, yw - 2.5, yw - 1.0, TONGUE_Z[0], TONGUE_Z[2])
    feat("snap", "10 x 1.3", (DOOR_TONGUE_X[0], YD, TONGUE_Z[0]), "-Y", YD - yw + 2.5,
         "2x bottom tongues: hook up into a 1.2 deep groove under the body (ST-310 rev D); fit them first, then swing the door up; lifters", 2)
    for x in (PX0 + 10, PX1 - 10):
        s += box(x - 3.5, x + 3.5, YD - 2.0, YD + 0.5, PZ0 + 5.5, PZ0 + 12.5)
        s -= cyl(1.25, 4.0, x, YD - 2.01, PZ0 + 9, "Y")
    feat("boss", "7 sq / 2.5", (PX0 + 10, YD, PZ0 + 9), "-Y", 4.0,
         "2x tray screw bosses, M3x6 thread-forming, 1.0 skin to the outer face (rev C: M3x8 in a 2.9 hole, 0.1 skin)", 2)
    return s


DOOR_TOOL = dict(
    parting=("Y", YD - 1.0),
    gates=[((PX0 + PX1) / 2, YD + 1.0, DOOR_Z[0], "front")],
    ejectors=[((PX0 + PX1) / 2 - 20, YD, PZ0 + 40, "-Y"), ((PX0 + PX1) / 2 + 20, YD, PZ0 + 40, "-Y"),
              ((PX0 + PX1) / 2 - 20, YD, PZ0 + 25, "-Y"), ((PX0 + PX1) / 2 + 20, YD, PZ0 + 25, "-Y"),
              (PX0 + 10, YD - 2.0, PZ0 + 13.5, "-Y"), (PX1 - 10, YD - 2.0, PZ0 + 13.5, "-Y")],
    lifters=4,
)
