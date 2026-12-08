"""Canopus - Phase 8, deliverable 2 (D122): production revisions of the parts that do not touch the reducers.

One entry per part in PARTS: the production builder (the P1 builder with prod=True), the process it is made for (D88,
D107), the DFM changes against the P1 revision, the GD&T (ISO 1101 / 5459, drawn by stcad.drawings) and the notes.
The P1 drawing set in hardware/drawings/ is not touched: P1 is built to its own revisions.

Writes, per part, in hardware/production/drawings/:
  <ID>-rev-<R>.pdf / .png     A4 drawing in Turned (D118), with the GD&T block and the datum symbols
  <ID>-rev-<R>.step           master geometry
  <ID>-rev-<R>-iso.png        isometric picture
and hardware/production/drawings/dfm-parts.json (what changed, mass before and after, process).

usage: python3 tools/production/dfm_parts.py [ID ...]      (all parts in PARTS when no ID is given)
"""
import json
import math
import os
import shutil
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))
from build123d import export_step  # noqa: E402
from stcad import params as P  # noqa: E402
from stcad import parts_struct as S  # noqa: E402
from stcad import parts_mould as M  # noqa: E402
from stcad.core import PartDef  # noqa: E402

OUT = os.path.join(ROOT, "hardware", "production", "drawings")
DATE = "2026-12-08"

# ------------------------------------------------------------------------------------------------ ST-331 wedge top plate
_z0, _z1 = P.Z_UPPER_BOT, P.Z_UPPER_PLATE_TOP
_pins = [(P.WEDGE_PIN_R * math.cos(math.radians(a)), P.WEDGE_PIN_R * math.sin(math.radians(a))) for a in P.WEDGE_PIN_ANG]

ST331 = dict(
    id="ST-331", rev="D", p1_rev="C", name="Wedge top plate, production", material="6061",
    build=lambda: S.build_wedge_upper(prod=True), p1_build=lambda: S.build_wedge_upper(),
    process="CNC 6061-T6 at every volume (D88): 3-axis mill, four set-ups",
    finish="Bead-blasted, clear anodised 10 um; hinge bore and dowel holes masked or reamed after anodise",
    tol="ISO 2768-mK; GD&T as shown (ISO 8015)",
    dfm=[
        "Lightening pockets: every corner R3.2 minimum, so one 6 mm end mill cuts them at 6 mm depth (L/D 1). Rev C had "
        "sharp corners where the ribs meet; they could not be cut.",
        "Dowel holes 4 H7 through, not blind 6 deep: a blind press-fit hole traps air, and 8 mm of plate leaves no "
        "run-out for the reamer. The dowels still stand 4 mm proud.",
        "M5 side taps called out as 8 full thread on a 4.2 x 11 drill (rev C: 10, which a 11 mm drill cannot give).",
        "Set-ups and work-holding stated (notes 1-4), so every shop quotes the same plan.",
        "Unchanged: top face, dowel positions, centre hole, hinge axis, side taps. No other part changes; no stack-up row "
        "changes (S8 wedge dowels: E7 hole + slot in ST-303, pass).",
    ],
    notes=[
        "PRODUCTION REVISION D (P2 onward; D122). P1 is built to rev C (hardware/drawings/).",
        "Break all edges 0.3; no burr in the hinge bore. Set-ups and assembly: GD&T sheet (page 2).",
    ],
    make=[
        "Set-up 1: bottom face up, held on the +-Y sides in soft jaws: bottom face, 4 pockets, centre counterbore.",
        "Set-up 2: top face up on a sub-plate, located on the centre hole and a pocket rib, clamped through the centre hole: "
        "top face (A), dowel holes (B, C), outline, knuckle profile.",
        "Set-up 3: on the -X end, knuckle up: hinge bore 8 H7 (D), drilled and reamed in one pass through both lugs.",
        "Set-up 4: on each +-Y side: 2x M5 taps.",
        "After anodising: press the two dowels ST-333 from the top, 4.0 +-0.1 proud, Loctite 641.",
    ],
    datums=[
        ("A", "front", (-4.0, -P.WEDGE_W / 2, _z1), "Z", "top face, the head's seat"),
        ("B", "top", (_pins[0][0] + 2.0, _pins[0][1], _z1), "X", "dowel hole at 11.25 deg (axis)"),
        ("C", "top", (_pins[1][0] - 2.0, _pins[1][1], _z1), "-X", "dowel hole at 191.25 deg (axis)"),
        ("D", "front", (P.WEDGE_HINGE_X - 9.0, -P.WEDGE_W / 2, P.WEDGE_HINGE_Z), "-X", "hinge bore 8 H7 (axis)"),
    ],
    gdt=[
        dict(sym="flatness", tol="0.03", datums=[], feature="Top face A (the head stands on it)."),
        dict(sym="position", tol="0.05", dia=True, datums=["A"], feature="2x dowel holes 4 H7 (B, C) to each other, square to A."),
        dict(sym="position", tol="0.2", dia=True, datums=["A", "B", "C"], feature="Centre hole 10.2 and counterbore."),
        dict(sym="parallelism", tol="0.05", datums=["A"], feature="Hinge bore D over its 36.6 length (latitude zero)."),
        dict(sym="position", tol="0.1", dia=True, datums=["A", "B", "C"], feature="Hinge bore D: axis height and X."),
        dict(sym="position", tol="0.2", dia=True, datums=["A", "B", "C"], feature="4x M5 side taps (latitude arcs)."),
        dict(sym="parallelism", tol="0.05", datums=["A"], feature="Bottom face (rests on the ST-302 pads at latitude 0)."),
        dict(sym="profile", tol="0.3", datums=["A", "B", "C"], feature="Outline and knuckle; pockets: general tolerance."),
    ],
    color=(0.70, 0.71, 0.73),
)

# ------------------------------------------------------------------------------------------------ ST-302 wedge lower plate
_zb0, _zb1 = P.Z_BASE_TOP, P.Z_LOWER_TOP
_hx, _hz = P.WEDGE_HINGE_X, P.WEDGE_HINGE_Z

ST302 = dict(
    id="ST-302", rev="D", p1_rev="C", name="Wedge lower plate, production", material="6061",
    build=lambda: S.build_wedge_lower(prod=True), p1_build=lambda: S.build_wedge_lower(),
    process="CNC 6061-T6 at every volume (D88): 3-axis mill, four set-ups",
    finish="Bead-blasted, clear anodised 10 um; pivot and hinge bores masked or reamed after anodise",
    tol="ISO 2768-mK; GD&T as shown (ISO 8015)",
    dfm=[
        "Azimuth lock slots: true milled arc slots, 5.5 wide on R50, end centres at 25 +- 8 deg, full-round ends. Rev C "
        "made each slot from nine overlapping 5.5 holes 2 deg apart: nine drill cycles and a scalloped edge under the washer.",
        "Fine-adjust slot 6 x 10 with full-round ends R3, cut by one 6 mm end mill through 10 mm. Rev C had square inside "
        "corners, which no cutter can make.",
        "Lightening pockets: every corner R3.2 minimum (6 mm end mill, 8 mm deep, L/D 1.3); the material kept round the arc "
        "slots now follows the slot shape.",
        "Push-screw taps M5: 10 full thread from the tab face, then a 4.2 drill on into the slot. Rev C called 19 mm of "
        "thread: a long-reach tap and a broken-tap risk.",
        "The three rest pads are face-milled together in set-up 2 (one common zone, parallel to A within 0.05), not ground: "
        "no grinding operation.",
        "Azimuth scale laser-marked after anodising instead of engraved 0.2 deep: no engraving tool or set-up.",
        "Unchanged: underside, pivot bore, hinge axis, rest-pad height, clamp, tangent-screw and push-screw positions. No "
        "other part changes; no stack-up row changes.",
    ],
    notes=[
        "PRODUCTION REVISION D (P2 onward; D122). P1 is built to rev C (hardware/drawings/).",
        "Break all edges 0.3; no burr in the bores or the slots. Set-ups: GD&T sheet (page 2).",
    ],
    make=[
        "Set-up 1: underside up in soft jaws on the +-Y faces of the towers: underside (A), pivot bore 20 H7 (B) bored, "
        "12 through, four pockets, both arc slots through.",
        "Set-up 2: top up on a sub-plate, located on the pivot bore with a stepped pin and on one arc slot, clamped through "
        "the 12 hole: top face, the three rest pads face-milled together, fine-adjust slot, towers and hinge posts, "
        "tangent-screw tap M3.",
        "Set-up 3: on the -Y side, hinge posts at the spindle: hinge bore 8 H7 (C) drilled and reamed in one pass through "
        "both posts; clamp tap M5 through the -Y tower; push-screw tap from -Y.",
        "Set-up 4: on the +Y side: clamp tap M5 through the +Y tower; push-screw tap from +Y.",
        "After anodising: laser-mark the azimuth scale on the +X tab, +-10 deg every 1 deg, numbers every 5 deg.",
    ],
    datums=[
        ("A", "front", (20.0, -P.WEDGE_W / 2, _zb0), "-Z", "underside, turns on the base ST-301"),
        ("B", "top", (0.0, -10.05, _zb1), "-Y", "pivot bore 20 H7 (axis), from below"),
        ("C", "front", (_hx - 9.0, -P.WEDGE_W / 2, _hz), "-X", "hinge bore 8 H7 through both posts (axis)"),
    ],
    gdt=[
        dict(sym="flatness", tol="0.03", datums=[], feature="Underside A (turns on the base ST-301)."),
        dict(sym="perpendicularity", tol="0.02", dia=True, datums=["A"], feature="Pivot bore B, 20 H7, to A."),
        dict(sym="position", tol="0.1", dia=True, datums=["A", "B"], feature="Hinge bore C: axis height and distance from B."),
        dict(sym="parallelism", tol="0.05", datums=["A"], feature="Hinge bore C over its 80 length through both posts (latitude zero)."),
        dict(sym="parallelism", tol="0.05", datums=["A"], feature="3x rest pad tops, one common zone (CZ); they carry ST-331 at latitude 0."),
        dict(sym="position", tol="0.2", dia=True, datums=["A", "B", "C"], feature="2x azimuth lock arc slots (end centres)."),
        dict(sym="position", tol="0.2", dia=True, datums=["A", "B", "C"], feature="Clamp taps M5, tangent tap M3, push-screw taps M5, fine-adjust slot."),
        dict(sym="profile", tol="0.3", datums=["A", "B", "C"], feature="Outline, towers and posts; pockets: general tolerance."),
    ],
    color=(0.70, 0.71, 0.73),
)

# ------------------------------------------------------------------------------------------------ ST-305 latitude arc
_ya = P.WEDGE_W / 2                    # inner face (on the ST-331 side face)

ST305 = dict(
    id="ST-305", rev="D", p1_rev="C", name="Wedge latitude arc, production", material="6061", qty=2,
    build=lambda: S.build_arc(prod=True), p1_build=lambda: S.build_arc(),
    process="CNC 6061-T6 at every volume (D88): 2D profile from 6 mm plate, one set-up",
    finish="Bead-blasted, clear anodised 10 um",
    tol="ISO 2768-mK; GD&T as shown (ISO 8015)",
    dfm=[
        "One 2D profile from 6.0 mm 6061-T6 plate: both faces are the plate's own (6.0 +-0.1), so the part needs one "
        "set-up and no facing.",
        "Inside corners of the outline R2 (4 mm end mill through 6 mm, L/D 1.5). Rev C had sharp corners where the tab "
        "and the block meet the arc.",
        "Latitude scale laser-marked after anodising instead of engraved 0.2 deep.",
        "The CAD model is one solid with true arcs about the hinge axis. Rev C's file held three touching solids and a "
        "31-segment polygon for each arc, which quoting and CAM tools read as three parts and many short lines.",
        "Note corrected: the arcs bolt to the wedge top plate ST-331 (rev C said ST-303).",
        "Unchanged: outline radii about the hinge axis, the two holes, thickness. No other part changes; no stack-up row "
        "changes.",
    ],
    notes=[
        "PRODUCTION REVISION D (P2 onward; D122). P1 is built to rev C (hardware/drawings/).",
        "Same part on both sides: 2 per head. Break all edges 0.3.",
    ],
    make=[
        "Set-up 1: 6.0 mm plate on a vacuum table or held by tabs: profile (inside corners R2), 2x 5.5 holes; several "
        "parts per sheet.",
        "Deburr both faces, cut the tabs flush, bead-blast and anodise.",
        "Laser-mark the latitude scale on the outer face: 15-90 deg every 5 deg at R31 about the hinge axis, numbers every "
        "15 deg.",
    ],
    datums=[
        ("A", "top", (-40.0, _ya, 0.0), "-Y", "inner face, bolted to the ST-331 side face"),
        ("B", "front", (-46.0 - 2.75, _ya + 6.0, 26.0), "-X", "hole 5.5 at X -46 (axis)"),
        ("C", "front", (-34.0 + 2.75, _ya + 6.0, 26.0), "X", "hole 5.5 at X -34 (axis)"),
    ],
    gdt=[
        dict(sym="flatness", tol="0.05", datums=[], feature="Inner face A."),
        dict(sym="position", tol="0.2", dia=True, datums=["A"], feature="2x holes 5.5 (B, C) to each other, square to A."),
        dict(sym="parallelism", tol="0.1", datums=["A"], feature="Outer face (the clamp knob presses it)."),
        dict(sym="profile", tol="0.3", datums=["A", "B", "C"], feature="Outline: arc edges R22 / R36 about the hinge axis, tab."),
    ],
    color=(0.70, 0.71, 0.73),
)

# ================================================================================================ moulded covers (D107)
_ck = M.oring_for(M.perimeter(M.cover_cord()))
_inner_bb = M.cover_inner().bounding_box()
_sq = __import__("json").load(open(os.path.join(ROOT, "hardware", "production", "tolerances", "stackups.json")))["cases"]["FIX"]["S12b"]
MOULD_PROCESS = "Injection-moulded, aluminium tool, from 500 heads (D107); MJF PA12 from the same STEP at 100 heads (D88)"

# ------------------------------------------------------------------------------------------------ ST-319 top cover
ST319 = dict(
    id="ST-319", rev="D", p1_rev="C", name="Top cover with GNSS window, production", material="PC/ABS", kind="moulded",
    build=M.build_cover_prod, p1_build=lambda: __import__("stcad.parts_misc", fromlist=["x"]).build_cover(),
    process=MOULD_PROCESS, finish="Black; top face and sides textured MT-11010 or similar; groove and rim face polished",
    tol="ISO 20457 general tolerances (group agreed at the RFQ); GD&T as shown (ISO 8015)",
    opts=dict(views=("top", "front"), datum="bbox"), fit_skip=["ST-324"],
    dfm=[
        f"Seal (D98, D125): the 1.0 flat TPU gasket ST-324 is replaced by a 3.0 mm NBR 70 O-ring in a 4.2 x {M.CORD['depth']} "
        f"groove cut in a moulded 1.0 mm rim. The rim face is the hard stop, so the squeeze is set by the groove depth "
        f"alone: {_sq['squeeze_wc'][0]}-{_sq['squeeze_wc'][1]} % worst case (stack-up S12b-FIX, groove {_sq['depth']} +-"
        f"{_sq['depth_tol']}). D98's text says 2.15 deep; that gives 32.8 % at worst and is not used.",
        "The rim is the gasket's thickness, so the top face stays at Z 129 and no other part moves.",
        f"Screws: 12 M3 (rev C: 8), at most 34 mm apart along the cord (D98: 40), all outside the cord loop. The groove "
        f"bends round each screw pad (7.5 mm about the screw centre), elsewhere at least R6 (2 x cord). Groove centreline "
        f"{_ck['path_mm']:.0f} mm: a standard O-ring 3.0 x ID {_ck['id_range'][0]:.0f}-{_ck['id_range'][1]:.0f} fits it with 1-3 % "
        "stretch (spliced cord from the D98 reel for P2).",
        "Draft 2 deg on the textured sides, 1 deg on the rim walls, ribs and pockets; no undercut, no side action.",
        "Three ribs 1.5 x 2.5 (50 % of the 3.0 wall), root R0.5: they hold the 146 mm span flat against warp and screw load.",
        "Bubble-level pocket: a 0.8 boss under it, so its floor is 1.3 thick (rev C: 0.5, which fills last and short-shots).",
        "GNSS window 28 x 28 (rev C: 34 x 34) for the 25 x 25 patch: it clears the screw pads at the cord bends.",
        "Customer (D13): the cover still comes off with the 2 mm hex key; the O-ring is held in its groove by four spots of "
        "Loctite 406, so it stays in when the cover is lifted.",
    ],
    notes=["PRODUCTION REVISION D (P2 onward; D107, D125). P1 is built to rev C (printed ASA, flat gasket).",
           "O-ring 3.0 cs NBR 70 in the groove, four spots of Loctite 406 (one per side). Mating ledge and inserts: "
           "ST-310 rev D (see the interface list in hardware/production/drawings/README.md)."],
    make=["Mould; degate flush (tunnel gate on the long rib's -Y end, inside the head).",
          "Check the rim face flat on a surface plate with a 0.05 feeler between screw positions (first parts and 1 in 50).",
          "Press the O-ring into the groove, start at a straight run, no twist; four spots of Loctite 406.",
          "Stick the GNSS patch ST-512 centred in the window (its own adhesive); glue the bubble level ST-321 (clear silicone).",
          "QR label ST-803 at station S6 (D112)."],
    mould=dict(M.COVER_TOOL, tool=[
        "Single-cavity aluminium tool (7075-T6 or QC-10), cold runner; one tunnel gate into the -Y end of the long rib (G).",
        "Parting line round the rim face at Z 125 (PL): the cavity forms the top face and the 2 deg textured sides; the "
        "core forms the rim, groove, ribs, pockets and screw holes. Draw direction +Z; no side action, no lifter.",
        "Ejection: Ø4 pins on the rib nodes, the level boss and two rim pads (E), sleeves round the 12 screw holes; no "
        "pin in the groove or on the top face.",
        "Vents at the last-fill corners (X -152, Y +88 and X -90, Y +88). Groove insert polished SPI B-2 (cord seat Ra 0.8).",
        "Tool steel-safe on the groove depth: cut 2.20, raise to 2.27 +-0.08 after the first-shot measurement."]),
    datums=[("A", "front", (-143.0, P.BODY_Y_MIN, M.ZR), "-Z", "rim face, the hard stop on the body ledge"),
            ("B", "top", (M.COVER_PROD_SCREWS[0][0] - 1.7, M.COVER_PROD_SCREWS[0][1], M.ZT), "-X", "screw hole at X -145.3, Y -51.3 (axis)"),
            ("C", "top", (M.COVER_PROD_SCREWS[2][0] + 1.7, M.COVER_PROD_SCREWS[2][1], M.ZT), "X", "screw hole at X -96.7, Y -51.3 (axis)")],
    gdt=[dict(sym="flatness", tol="0.2", datums=[], feature="Rim face A overall (the screws pull it down)."),
         dict(sym="flatness", tol="0.05/40", datums=[], feature="Rim face A over any 40 mm between screws (face gap of S12b)."),
         dict(sym="profile", tol="0.1", datums=["A", "B", "C"], feature=f"Cord groove: width 4.2 +0.1/0; depth {M.CORD['depth']} +-{M.CORD['depth_tol']} to A."),
         dict(sym="position", tol="0.3", dia=True, datums=["A", "B", "C"], feature="12x screw holes 3.4 (to the body inserts)."),
         dict(sym="profile", tol="0.2", datums=["A", "B", "C"], feature="GNSS window floor: 1.5 +-0.1 skin."),
         dict(sym="profile", tol="0.3", datums=["A", "B", "C"], feature="Outline and sides."),
         dict(sym="profile", tol="0.4", datums=["A"], feature="Top face (cosmetic; warp limit)."),
         ],
    interfaces=[
        f"ST-310 rev D: flat ledge under the rim from the cover outline in to the rim's inner edge (at least 7.2 wide, "
        f"15.6 at the screw pads); the top opening becomes the area inside it, about {_inner_bb.size.X:.0f} x {_inner_bb.size.Y:.0f} "
        "(rev C: 56 x 140). Ledge flat 0.1, Ra 3.2 or better where the cord runs.",
        "ST-310 rev D: 12 M3 insert bosses at the new screw positions (the 8 of rev C go); the five at the X -152 end are "
        "short (Z 118.5-125), clear of the mainboard's top edge (Z 116).",
    ],
    extra=dict(oring=_ck, screws=M.COVER_PROD_SCREWS),
    color=(0.12, 0.12, 0.13),
)

# ------------------------------------------------------------------------------------------------ ST-315 bezel
ST315 = dict(
    id="ST-315", rev="E", p1_rev="C", name="Front bezel with OLED window, production", material="PC/ABS", kind="moulded",
    build=M.build_bezel_prod, p1_build=lambda: __import__("stcad.parts_misc", fromlist=["x"]).build_bezel(),
    process=MOULD_PROCESS, finish="Black; outer face and edge textured MT-11010 or similar; seal lands and rim face polished",
    tol="ISO 20457 general tolerances (group agreed at the RFQ); GD&T as shown (ISO 8015)",
    opts=dict(views=("left", "top"), datum="bbox"), fit_skip=["ST-327"],
    dfm=[
        "Rev E = rev D (sealed USB-C openings, gasket seal lands, plug recess; D105) plus the changes below.",
        "Seal (D126): die-cut closed-cell silicone foam 1.6 thick (Rogers BISCO HT-800 or equal) replaces the printed TPU "
        "gasket ST-327; a 1.0 x 1.0 rim on the edge of the inner face is the hard stop, so the foam is squeezed to 1.0 "
        "(37.5 %) and the bezel sits where rev D did. The foam seals round the six screw holes itself.",
        "Closing force: HT-800 needs 41-97 kPa at 25 % (Rogers); over the 1.7 cm2-per-cm gasket band that is about "
        "0.1-0.2 kN in all, so the six screws and the 3 mm bezel are enough.",
        "D99 45 deg chamfer behind the OLED window is now in the model (rev D drew a straight window).",
        "Mainboard bosses 6.0 OD (rev D: 7.0): wall 1.75 round the 2.5 hole, 58 % of the 3.0 wall, so no sink on the "
        "textured face; 1 deg draft.",
        "Edge draft 2 deg (textured); every opening is a shut-off in the draw direction: no side action.",
        "Foam band at the top and bottom of the opening is 2.5 wide (the end face has 4 mm there): the narrowest part, "
        "checked in the P2 IPX4 test and the IPX6 sample (D89).",
    ],
    notes=["PRODUCTION REVISION E (P2 onward; D105, D126). P1 is built to rev C (printed ASA, open USB-C, TPU gasket).",
           "Foam gasket ST-327 rev D: HT-800 1.6, PSA on the bezel side; outline 116 x 70 R5, opening 102 x 65 R1, "
           "six holes 3.4. Seal lands at the USB openings flat 0.05, no gate or ejector on them."],
    make=["Mould; degate (edge gate at the bottom edge on the parting line, hidden under the head).",
          "Glue the window ST-326 into its recess (clear silicone, 24 h).",
          "Fit the foam gasket inside the rim (PSA side to the bezel), holes on the screw holes.",
          "Fit the mainboard ST-501 rev B on the four bosses: M3x6 thread-forming, by hand to seated."],
    mould=dict(M.BEZEL_TOOL, tool=[
        "Single-cavity aluminium tool, cold runner; edge gate on the parting line at the bottom edge (G), vestige hidden.",
        "Parting line at the inner face plane (PL): the cavity forms the textured outer face and the 2 deg edge; the core "
        "forms the inner face, rim, bosses and seal lands. Draw direction -X; the window, button, USB, jack and LED openings "
        "are shut-offs. No side action.",
        "Ejection: four pins on the rim corners and four on the board-boss faces (E); none on the seal lands or the outer face.",
        "Seal-land inserts steel-safe: cut at 0.10, raised to 0.10-0.30 from the first P2 squeeze test (rev D note)."]),
    datums=[("A", "top", (M.XB1 + M.FOAM["t_fit"], M.YC + 20.0, M.BZ[1]), "X", "rim face, the hard stop on the body end face"),
            ("B", "left", (M.XB0, M.YC - 55.5 - 1.7, 58.0), "-Y", "screw hole at Y -40.5, Z 58 (axis)"),
            ("C", "left", (M.XB0, M.YC + 55.5 + 1.7, 58.0), "Y", "screw hole at Y +70.5, Z 58 (axis)")],
    gdt=[dict(sym="flatness", tol="0.1", datums=[], feature="Rim face A (foam squeeze 1.6 -> 1.0 everywhere)."),
         dict(sym="position", tol="0.3", dia=True, datums=["A", "B", "C"], feature="6x screw holes 3.4."),
         dict(sym="position", tol="0.1", dia=True, datums=["A", "B", "C"], feature="4x mainboard bosses (they place the sockets)."),
         dict(sym="perpendicularity", tol="0.1", dia=True, datums=["A"], feature="4x mainboard bosses, over their 6 mm."),
         dict(sym="position", tol="0.1", datums=["A", "B", "C"], feature="2x USB-C openings 9.14 x 3.36 (+0/-0.04, GCT)."),
         dict(sym="flatness", tol="0.05", datums=[], feature="2x USB seal lands (height 0.10-0.30 to the inner face)."),
         dict(sym="position", tol="0.2", dia=True, datums=["A", "B", "C"], feature="OLED window, buttons, jack, LED."),
         dict(sym="profile", tol="0.3", datums=["A", "B", "C"], feature="Outline and edge."),
         ],
    interfaces=["ST-310 rev D: end face flat 0.2 under the foam band; opening, inserts and screws as rev C."],
    color=(0.12, 0.12, 0.13),
)

# ------------------------------------------------------------------------------------------------ ST-317 tray
ST317 = dict(
    id="ST-317", rev="D", p1_rev="C", name="Battery bay tray, production", material="PA66-GF30", kind="moulded",
    build=M.build_tray_prod, p1_build=lambda: __import__("stcad.parts_misc", fromlist=["x"]).build_tray(),
    process=MOULD_PROCESS + "; family tool with the door ST-318", finish="Black, as from the tool",
    tol="ISO 20457 general tolerances (group agreed at the RFQ); GD&T as shown (ISO 8015)",
    dfm=[
        "Front-flange screw holes become 3.4 slots open to the top edge: formed by the core and cavity shut-off, so the "
        "tool needs no side action (rev C: two holes square to the draw).",
        "Floor and flange 2.0, rails 1.6 as rev C; rails drafted 1 deg (0.2 clear of the pack at the root, 0.5 at the top); "
        "inside corners R0.5.",
        "Screws to the door M3x6 ISO 7380 (rev C: M3x8, which ran to 0.1 mm under the door's outer face).",
        "Same outline as rev C: the bay, the rails in the body and the pack do not change.",
    ],
    notes=["PRODUCTION REVISION D (P2 onward; D107). P1 is built to rev C (printed ASA)."],
    make=["Mould (family tool with ST-318); degate.", "Screw to the door: 2x M3x6 ISO 7380 into its bosses, 2 mm key."],
    mould=dict(M.TRAY_TOOL, tool=[
        "Family tool with the door ST-318 (two cavities, balanced runner); PA66-GF30, dried to < 0.2 % moisture.",
        "Parting line at the floor underside (PL); draw direction +Z; rails, lip and flange in the core; the floor window "
        "and the two flange slots are shut-offs. No side action.",
        "Gate on the rear stop lip (G): glass fibres run along the rails. Ejection: six Ø4 pins on the floor underside (E)."]),
    datums=[("A", "front", (M.PX0 + 10.0, P.PACK_Y0, M.PZ0 - 2.0), "-Z", "floor underside (rests on the body rails)"),
            ("B", "top", ((M.PX0 + M.PX1) / 2 + 15.0, M.YD - 2.0, M.PZ0 + 18.0), "Y", "front-flange face (on the door bosses)"),
            ("C", "front", (M.PX0 - 1.8, P.PACK_Y0, M.PZ0 + 9.0), "-X", "-X rail outer face")],
    gdt=[dict(sym="flatness", tol="0.3", datums=[], feature="Floor underside A."),
         dict(sym="perpendicularity", tol="0.3", datums=["A"], feature="Front-flange face B."),
         dict(sym="position", tol="0.4", dia=True, datums=["A", "B", "C"], feature="2x screw slots 3.4 (to the door bosses)."),
         dict(sym="profile", tol="0.3", datums=["A", "B", "C"], feature="Rail inner faces (they guide the pack)."),
         dict(sym="profile", tol="0.5", datums=["A", "B", "C"], feature="Everything else."),
         ],
    interfaces=[],
    color=(0.30, 0.30, 0.32),
)

# ------------------------------------------------------------------------------------------------ ST-318 battery door
ST318 = dict(
    id="ST-318", rev="D", p1_rev="C", name="Battery door, production (Q105 pending)", material="PA66-GF30", kind="moulded",
    build=M.build_door_prod, p1_build=lambda: __import__("stcad.parts_misc", fromlist=["x"]).build_door(),
    process=MOULD_PROCESS + "; family tool with the tray ST-317", finish="Black; outer face and edges textured MT-11010 or similar",
    tol="ISO 20457 general tolerances (group agreed at the RFQ); GD&T as shown (ISO 8015)", fit_skip=["ST-325"],
    fit_expect={"ST-310": "groove under the body for the two bottom tongues (ST-310 rev D)"},
    dfm=[
        "D127's radial seal does not fit: under the opening the body has 3.5 mm including its 2 mm floor, so no sealing "
        "collar and groove can go round it, and the tray, fixed to the door, is wider than the bore of a plug ring could "
        "be. Carried on with Q105 (pending): the bezel's foam seal.",
        "Seal: die-cut HT-800 foam 1.6 (ST-325 rev D) inside a 1.0 x 1.0 hard-stop rim on the door edge, squeezed to 1.0 "
        "(37.5 %); about 0.1 kN closing force, which snap hooks can hold. Door 66 wide (rev C: 62) so the foam band is 3.5 "
        "wide at the sides.",
        "Hooks: the two top hooks now pass through the opening and catch behind its top edge (0.8 mm, 0.8 mm flex room "
        "above the pack); two bottom tongues hook into a groove under the body. Rev C's hook slots were in the body wall "
        "outside the gasket: a leak path. No tool, as before: tongues in first, swing up, press.",
        "Tray bosses 7 x 7 with M3x6 thread-forming holes leaving 1.0 to the outer face (rev C: M3x8 in a 2.9 hole in a 3.0 "
        "plate, 0.1 skin: sink marks or a break-through on the A side).",
        "Draft 2 deg on the textured outer face, edges and finger grip; hooks and tongues formed by four lifters (stated "
        "side actions); everything else opens in the draw.",
    ],
    notes=["PRODUCTION REVISION D (P2 onward; D107, Q105 pending). P1 is built to rev C (printed ASA, TPU gasket).",
           "Foam gasket ST-325 rev D: HT-800 1.6, PSA on the door side; outline 64 x 64 R3, opening 57 x 57 R2."],
    make=["Mould (family tool with ST-317); degate (edge gate at the bottom edge, hidden under the head).",
          "Fit the foam gasket inside the rim (PSA side to the door).",
          "Screw the tray ST-317 on: 2x M3x6 ISO 7380.",
          "Customer: tongues into the groove under the body, swing the door up, press until both top hooks click."],
    mould=dict(M.DOOR_TOOL, tool=[
        "Family tool with the tray ST-317; PA66-GF30. Edge gate on the parting line at the bottom edge (G).",
        "Parting line at the rim face (PL); draw direction +Y: the cavity forms the outer face, edges and grip (2 deg, "
        "textured); the core forms the rim, bosses, hooks and tongues.",
        "Four lifters: two for the top-hook lips, two for the bottom-tongue lips (the only side actions).",
        "Ejection: four Ø4 pins on the inner face and two on the tray bosses (E); none on the rim face."]),
    datums=[("A", "top", ((M.PX0 + M.PX1) / 2 + 15.0, M.YD - 1.0, M.DOOR_Z[1]), "-Y", "rim face, the hard stop on the body wall"),
            ("B", "front", (M.PX0 + 10.0 - 3.5, M.YD, M.PZ0 + 9.0), "-X", "tray screw hole at X -121 (axis)"),
            ("C", "front", (M.PX1 - 10.0 + 3.5, M.YD, M.PZ0 + 9.0), "X", "tray screw hole at X -91 (axis)")],
    gdt=[dict(sym="flatness", tol="0.15", datums=[], feature="Rim face A (foam squeeze 1.6 -> 1.0 everywhere)."),
         dict(sym="position", tol="0.2", datums=["A", "B", "C"], feature="2x top-hook lips and 2x tongue lips: catch height to A."),
         dict(sym="position", tol="0.3", dia=True, datums=["A"], feature="2x tray screw holes (B, C) to each other."),
         dict(sym="profile", tol="0.3", datums=["A", "B", "C"], feature="Outline and edges."),
         dict(sym="profile", tol="0.5", datums=["A"], feature="Outer face (cosmetic; warp limit)."),
         ],
    interfaces=["ST-310 rev D: +Y wall face flat 0.2 over the door area (66 x 66); a groove 1.2 deep x 12 wide x 3 long "
                "under the body for each bottom tongue; rev C's two hook slots above the opening go."],
    color=(0.12, 0.12, 0.13),
)

PARTS = [ST331, ST302, ST305, ST319, ST315, ST317, ST318]


def fit_check(e, shape):
    """Overlap of the production part with the P1 assembly at the home pose (wedge 0, az 0, alt 0, roll 0). The part it
    replaces and the parts in e["fit_skip"] (the gasket it replaces) are left out; hits with parts in e["fit_expect"]
    are reported as interface changes for that part's production revision, not as errors."""
    from stcad import assembly as A
    b0 = shape.bounding_box()
    hits = []
    for it in A.items():
        if it.pid == e["id"] or it.pid in e.get("fit_skip", ()) or it.name in e.get("fit_skip", ()):
            continue
        sh = A.placed(it, {})
        b = sh.bounding_box()
        if not (b.min.X < b0.max.X and b0.min.X < b.max.X and b.min.Y < b0.max.Y and b0.min.Y < b.max.Y
                and b.min.Z < b0.max.Z and b0.min.Z < b.max.Z):
            continue
        v = (shape & sh).volume
        if v > 0.5:
            hits.append(dict(part=it.pid, name=it.name, mm3=round(v, 1), expected=it.pid in e.get("fit_expect", {}),
                             why=e.get("fit_expect", {}).get(it.pid, "")))
    return hits


def build_one(e):
    from stcad import drawings as D
    pid, rev = e["id"], e["rev"]
    P.PART_REV[pid] = (rev, DATE)                       # this process only; the P1 set keeps its revision
    pd = PartDef(pid, e["name"], e.get("kind", "machined"), e["material"], e.get("qty", 1), e["build"], finish=e["finish"],
                 tol=e["tol"], notes=e["notes"], group=e.get("group", "3xx"), color=e["color"], datums=e["datums"], gdt=e["gdt"],
                 dfm=e["dfm"], make=e.get("make", []), mould=e.get("mould", {}))
    if "opts" in e:
        D.OPTS[pid] = e["opts"]
    shape = pd.get()
    pd.mass_kg = shape.volume / 1e6 * P.MAT[e["material"]]["rho"]
    m_p1 = e["p1_build"]().volume / 1e6 * P.MAT[e["material"]]["rho"]
    base = os.path.join(OUT, f"{pid}-rev-{rev}")
    export_step(shape, base + ".step")
    iso = D.iso_image(pd, base + "-iso.png")
    fn, _ = D.draw_part(pd, OUT, 1, 1, iso)
    shutil.move(fn, base + ".pdf")
    png = os.path.join(OUT, "png", f"{pid}.png")
    if os.path.exists(png):
        shutil.move(png, base + ".png")
    if os.path.exists(png[:-4] + "-2.png"):
        shutil.move(png[:-4] + "-2.png", base + "-2.png")
    bb = shape.bounding_box()
    fit = fit_check(e, shape) if e.get("fit", True) else []
    bad = [h for h in fit if not h["expected"]]
    for h in fit:
        print(f"   fit: {h['part']} {h['name']}: {h['mm3']} mm3" + (f" (interface: {h['why']})" if h["expected"] else "  <-- NOT EXPECTED"))
    print(f"{pid} rev {rev}: {pd.mass_kg * 1000:.1f} g (rev {e['p1_rev']} {m_p1 * 1000:.1f} g), {len(pd.features)} features, "
          f"{len(e['gdt'])} tolerance frames -> {base}.pdf")
    return dict(id=pid, rev=rev, p1_rev=e["p1_rev"], name=e["name"], process=e["process"], dfm=e["dfm"],
                mass_g=round(pd.mass_kg * 1000, 1), mass_p1_g=round(m_p1 * 1000, 1),
                size_mm=f"{bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}", gdt=len(e["gdt"]), datums=[d[0] for d in e["datums"]],
                files=[os.path.relpath(base + x, ROOT) for x in (".pdf", ".step", ".png", "-2.png")],
                fit=fit, fit_ok=not bad, interfaces=e.get("interfaces", []), extra=e.get("extra", {}))


def main():
    want = [a for a in sys.argv[1:] if not a.startswith("-")]
    os.makedirs(OUT, exist_ok=True)
    js = os.path.join(OUT, "dfm-parts.json")
    done = json.load(open(js)) if os.path.exists(js) else {}
    for e in PARTS:
        if want and e["id"] not in want:
            continue
        done[e["id"]] = build_one(e)
    json.dump(dict(sorted(done.items())), open(js, "w"), indent=1)


if __name__ == "__main__":
    main()
