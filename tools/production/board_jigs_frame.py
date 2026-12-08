"""ST-930 press frame for the board jigs ST-931 to ST-933 (Phase 8, deliverable 4; drawn 8 Dec 2026, rev B; rev C the same
day after Destaco's 603/608 data sheet: stud joint, lower upright).

Every insert set (nest -1, probe plate -2, pressure plate -3) drops into this one frame:

  ST-930-1  base plate, 6061: two guide posts, four M4 hex standoffs and two locating pillars carry the probe plate;
            a window under the probe plate lets the receptacle tails and wiring hang free.
  ST-930-2  platen, 6061: two flanged linear ball bushings (flange down) on the posts; the pressure plate hangs under it
            on four M4 hex standoffs and two locating pillars; the clamp plunger is coupled at its centre.
  ST-930-3  bridge, 6061: across the post tops; carries the straight-line (push-pull) toggle clamp, plunger down.
  ST-930-4  lower locating pillar x2 (probe plate on the base), 6061 turned.
  ST-930-5  upper locating pillar x2 (pressure plate under the platen), 6061 turned.
  ST-930-6  stop sleeve x2, over each post: the platen's bushing flanges land on them. They are the hard stop: one
            fixed closed height for every jig, because every pressure plate's top face is at Z_PP_TOP (board_jigs.py).
  ST-930-8  clamp upright, 6061: on the bridge; the clamp flange bolts to its face in vertical slots.
  ST-930-7  plunger coupling, 6061 turned: screwed to the platen. The 603-M plunger is tapped M8 inside (spindle not
            supplied), so an M8 stud joins them: screwed into the plunger with a jam nut, through the coupling's bore,
            held by a nut in a hex pocket underneath (lifts the platen) and a nut on top over a 2 mm polyurethane washer
            (pushes it), so the clamp goes over centre with the bushing flanges already on the stops (rev C, 8 Dec 2026).

Why a push-pull clamp and not the vertical hold-down DE201 of rev A (Q100, approved 8 Dec: D123): the 201-U holds 440 N and
reaches only 15.9 mm under its bar (Destaco catalogue MC-VHD 11-12), so it cannot drive a platen through the 30+ mm the
operator needs to lay a board on the tooling pins. A push-pull plunger both lowers and lifts the platen, so no return
springs are needed.

Coordinates: the jig frame of board_jigs.py: Z 0 = the board's front face resting on the nest islands (board
face-down), board centre at X 0, Y 0. +Y is the back of the frame (the operator stands at -Y).
"""
import math

# ------------------------------------------------------------------------------------------------ bought parts (sourced)
# Linear bushing, THK LMF12UU table (https://tech.thk.com/en/products/pdfs/en_a04_052.pdf, read 7 Dec 2026)
LMF12 = dict(bore=12.0, D=21.0, L=30.0, flange_d=42.0, flange_t=6.0, pcd=32.0, hole=4.5, mass_g=68)
# Shaft 12 h6, hardened and ground, both ends tapped M6 (cncshop.at cut to the millimetre; Dold Mechatronik standard
# lengths 100/150/200 with M6 x 20: https://www.dold-mechatronik.de/?a=44612, read 7 Dec 2026)
POST_D, POST_TAP = 12.0, "M6"
# INGUN receptacles (datasheets of 11/26, read 7 Dec 2026): length below the collar, derived from total length and
# collar height: KS-100 30 G 30.0 - 7.6 = 22.4; KS-050 30 E08 40.6 - 7.9 = 32.7.
TAIL = {"std": 22.4, "power": 22.4, "fine": 32.7}
WIRE_BEND = 5.0                    # solder cup + wire bend below a receptacle tail
# Straight-line toggle clamp Destaco 603-M (catalogue MC-SLA 5-6, 603/608 series, read 7 Dec 2026:
# https://s3.us-west-2.amazonaws.com/catsy.1004/603_608+Series+-+Catalog+Pages+-+EN+A4+-+3217.pdf): plunger travel
# 31.8 mm, holding capacity 2,670 N, plunger M8 thread, plunger 11.1 mm, flange 55 x 48 x 4.8 with 4 holes 6.8 mm on
# 36.6 (along the plunger) x 33.3 mm, plunger axis 24.6 mm above the flange face, overall length 121.2 mm, 0.38 kg.
# Checked 8 Dec 2026 against the 603/608 data sheet (MC-SLA-7/8, drawing in the extended position: L 121.2, L2 32.5 tip
# to body front, A6 21 body front to flange front, A1 55, A5 13 flange rear to body rear, A3 8.5 flange front to the
# front holes, L3 25.4 the plunger's internal M8 thread; https://cdn.shopify.com/s/files/1/0164/8138/6596/files/
# Destaco_603_608_Series_data_sheet_1.pdf) and https://www.destaco.com/603-M (L 4.77 in, H 3.43 in, M8, travel 1.25 in).
# The plunger is tapped (spindle 207203-M not supplied): an M8 stud joins it to the coupling ST-930-7. The handle swings
# 190 deg and drops past the flange plane to lock retracted (frame open), so the upright stops below the body's rear.
# Destaco's STEP (product page, CAD tab) could not be read automatically: check the handle path in it.
CLAMP = dict(model="Destaco 603-M", stroke=31.8, force=2670.0, thread="M8", thread_tap=6.8, plunger_d=11.1,
             flange=(55.0, 48.0, 4.8), holes=(36.6, 33.3), hole_d=6.8, axis_above_flange=24.6, length=121.2,
             tip_to_flange_front=53.5, flange_front_to_hole=8.5, flange_rear_to_body_rear=13.0, plunger_tap_depth=25.4)
STUD = dict(d=8.0, nut_af=13.0, nut_h=6.5, washer_t=2.0, eng_plunger=16.0)   # ISO 4032 M8 nuts, DIN 976-1 M8 stud
SLOT_TRAVEL = 5.0                  # +-mm of the clamp flange slots in the upright (the stud takes up the rest)

# ------------------------------------------------------------------------------------------------ frame geometry
POST_X = 100.0                     # posts at (+-POST_X, 0)
T_BASE, T_PLATEN, T_BRIDGE = 15.0, 12.0, 15.0
BASE = (280.0, 170.0)              # base plate X x Y
PLATEN = (250.0, 110.0)
BRIDGE = (250.0, 50.0)
POST_POCKET = 9.0                  # post seat in the base, 12 H7, and its M6 countersunk screw from below
LOWER_STANDOFF = 30.0              # M4 hex standoffs and lower pillars: base top to probe plate bottom
UPPER_SPACER = 25.0                # M4 hex standoffs and upper pillars: pressure plate top to platen underside
WINDOW = (112.0, 70.0)             # base window under the probe plate (tails and wiring)
FOOT_H = 20.0                      # rubber feet under the base
SLEEVE_OD = 30.0
COUPLING = dict(d=40.0, h=16.0)    # plunger coupling on the platen top
POCKET_H = 8.0                     # hex nut pocket under the coupling (nut 6.5 + 1.5 for the stud end)
CLEAR_TOP = 3.0                    # bridge underside above the highest moving part, open
LOAD_GAP_MIN = 15.0                # open: lowest moving point above the tallest back-side part of the board on its pins


def set_clamp(**kw):
    CLAMP.update(kw)


def geometry(z_pp_top, g_nest, t_probe):
    """All frame heights from the jig stack. z_pp_top: pressure plates' top face; g_nest: nest thickness below Z 0;
    t_probe: probe plate thickness. Returns a dict of Z levels (mm)."""
    S = CLAMP["stroke"]
    z = {}
    z["probe_bot"] = -g_nest - t_probe
    z["base_top"] = z["probe_bot"] - LOWER_STANDOFF
    z["base_bot"] = z["base_top"] - T_BASE
    z["platen_bot_closed"] = z_pp_top + UPPER_SPACER
    z["platen_top_closed"] = z["platen_bot_closed"] + T_PLATEN
    z["flange_bot_closed"] = z["platen_bot_closed"] - LMF12["flange_t"]          # flange under the platen
    z["sleeve_top"] = z["flange_bot_closed"]                                         # the hard stop
    z["bushing_top_closed"] = z["flange_bot_closed"] + LMF12["L"]
    z["coupling_top_closed"] = z["platen_top_closed"] + COUPLING["h"]
    hi_open = max(z["bushing_top_closed"], z["coupling_top_closed"]) + S
    z["post_bot"] = z["base_top"] - POST_POCKET
    z["post_len"] = 5.0 * math.ceil((hi_open + CLEAR_TOP - z["post_bot"]) / 5.0)       # posts cut to a round length
    z["bridge_bot"] = z["post_bot"] + z["post_len"]
    z["bridge_top"] = z["bridge_bot"] + T_BRIDGE
    z["clamp_axis_mid"] = z["bridge_top"] + Z_CLAMP_ABOVE_BRIDGE
    z["sleeve_len"] = z["sleeve_top"] - z["base_top"]
    z["stroke"] = S
    return {k: round(v, 2) for k, v in z.items()}


# ------------------------------------------------------------------------------------------------ parts
def build_base(Z, screws, dowels):
    from stcad.core import box, cyl, feat
    W, H = BASE
    zt, zb = Z["base_top"], Z["base_bot"]
    s = box(-W / 2, W / 2, -H / 2, H / 2, zb, zt)
    from build123d import Pos, RectangleRounded, extrude
    s -= Pos(0, 0, zb - 1) * extrude(RectangleRounded(WINDOW[0], WINDOW[1], 6.0), T_BASE + 2)
    feat("pocket", f"{WINDOW[0]:.0f} x {WINDOW[1]:.0f} R6", (0, 0, zt), "-Z", None, "window under the probe plate: receptacle tails and wiring", 1)
    for sx in (-1, 1):
        s -= cyl(POST_D / 2, POST_POCKET + 0.01, sx * POST_X, 0, zt - POST_POCKET)
        s -= cyl(3.3, T_BASE + 2, sx * POST_X, 0, zb - 1)
        s -= cyl(6.4, 3.4, sx * POST_X, 0, zb - 0.01)
    feat("bore", "12 H7", (POST_X, 0, zt), "-Z", POST_POCKET, "2x guide post seats; posts perpendicular to the top face 0.02", 2)
    feat("cbore", "6.6 / csk 12.6", (POST_X, 0, zb), "Z", None, "2x M6 x 25 ISO 10642 from below into the posts", 2)
    for x, y in screws:
        s -= cyl(2.25, T_BASE + 2, x, y, zb - 1)
        s -= cyl(4.4, 2.6, x, y, zb - 0.01)
    feat("cbore", "4.5 / csk 8.8", (screws[0][0], screws[0][1], zb), "Z", None, "4x M4 x 12 ISO 10642 into the 30 mm hex standoffs", 4)
    for x, y in dowels:
        s -= cyl(6.0, 2.0 + 0.01, x, y, zt - 2.0)
        s -= cyl(3.3, T_BASE + 2, x, y, zb - 1)
        s -= cyl(6.4, 3.4, x, y, zb - 0.01)
    feat("bore", "12 H7", (dowels[1][0], 0, zt), "-Z", 2.0, "2x lower pillar registers, M6 x 25 ISO 10642 from below", 2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            s -= cyl(2.5, 10, sx * (W / 2 - 12), sy * (H / 2 - 12), zb - 0.01)
    feat("tap", "M6", (W / 2 - 12, H / 2 - 12, zb), "Z", 10, "4x rubber feet, 30 x 20, M6 stud", 4)
    return s


def build_platen(Z, screws, dowels):
    from stcad.core import box, cyl, feat
    W, H = PLATEN
    zb, zt = Z["platen_bot_closed"], Z["platen_top_closed"]
    s = box(-W / 2, W / 2, -H / 2, H / 2, zb, zt)
    for sx in (-1, 1):
        s -= cyl(LMF12["D"] / 2, T_PLATEN + 2, sx * POST_X, 0, zb - 1)
        for k in range(4):
            a = math.radians(45 + 90 * k)
            s -= cyl(1.65, 10, sx * POST_X + LMF12["pcd"] / 2 * math.cos(a), LMF12["pcd"] / 2 * math.sin(a), zb - 0.01)
    feat("bore", "21 H7", (POST_X, 0, zb), "Z", None, "2x linear bushing LMF12UU, flange under the platen", 2)
    feat("tap", "M4", (POST_X + 11.3, 11.3, zb), "Z", 10, "8x on PCD 32 at 45 deg, bushing flange screws M4 x 10", 8)
    for x, y in screws:
        s -= cyl(2.25, T_PLATEN + 2, x, y, zb - 1)
    feat("thru", "4.5", (screws[0][0], screws[0][1], zt), "-Z", None, "4x M4 x 16 into the 25 mm hex standoffs", 4)
    for x, y in dowels:
        s -= cyl(3.3, T_PLATEN + 2, x, y, zb - 1)
        s -= cyl(5.5, 6.5, x, y, zt - 6.5)
        s -= cyl(6.0, 2.0 + 0.01, x, y, zb - 0.01)
    feat("cbore", "6.6 / 11 x 6.5", (dowels[1][0], 0, zt), "-Z", None, "2x M6 x 20 ISO 4762 into the upper pillars; 12 H7 x 2 registers below", 2)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        s -= cyl(2.1, 10, 15.0 * math.cos(a), 15.0 * math.sin(a), zt - 10 + 0.01)
    feat("tap", "M5", (10.6, 10.6, zt), "-Z", 10, "4x on PCD 30: plunger coupling ST-930-7", 4)
    return s


UPRIGHT = (80.0, 92.0, 12.0)        # clamp upright: width X, height Z, thickness Y; its front face at Y = axis offset
BRIDGE_Y = (-25.0, 40.0)           # bridge extends to the back under the upright
Z_CLAMP_ABOVE_BRIDGE = 60.0        # centre of the clamp's hole pattern above the bridge top (slots +-SLOT_TRAVEL)


def build_bridge(Z):
    from stcad.core import box, cyl, feat
    W = BRIDGE[0]
    zb, zt = Z["bridge_bot"], Z["bridge_top"]
    s = box(-W / 2, W / 2, BRIDGE_Y[0], BRIDGE_Y[1], zb, zt)
    for sx in (-1, 1):
        s -= cyl(3.3, T_BRIDGE + 2, sx * POST_X, 0, zb - 1)
        s -= cyl(6.4, 3.4, sx * POST_X, 0, zt - 3.4 + 0.01)
    feat("cbore", "6.6 / csk 12.6", (POST_X, 0, zt), "-Z", None, "2x M6 x 25 ISO 10642 into the post tops", 2)
    s -= cyl(10.0, T_BRIDGE + 2, 0, 0, zb - 1)
    feat("thru", "20", (0, 0, zt), "-Z", None, "plunger and coupling of the Destaco 603-M", 1)
    y_up = CLAMP["axis_above_flange"] + UPRIGHT[2] / 2
    for x in (-28.0, 0.0, 28.0):
        s -= cyl(3.3, T_BRIDGE + 2, x, y_up, zb - 1)
        s -= cyl(5.5, 6.5, x, y_up, zb - 0.01)
    feat("cbore", "6.6 / 11 x 6.5", (28.0, y_up, zb), "Z", None, "3x M6 x 30 ISO 4762 from below into the upright", 3)
    for sx in (-1, 1):
        s -= cyl(3.0, T_BRIDGE + 2, sx * 34.0, y_up, zb - 1)
    feat("ream", "6 H7", (34.0, y_up, zt), "-Z", None, "2x dowel ISO 8734 6 m6 x 20 to the upright", 2)
    return s


def build_upright():
    """Clamp upright ST-930-8: stands on the bridge, its front face (-Y) carries the clamp flange; the plunger axis falls on
    X 0, Y 0. Local frame: as fitted, Z from the bridge top (0) up."""
    from stcad.core import box, cyl, feat
    w, h, t = UPRIGHT
    y0 = CLAMP["axis_above_flange"]
    s = box(-w / 2, w / 2, y0, y0 + t, 0, h)
    for x in (-28.0, 0.0, 28.0):
        s -= cyl(2.5, 15, x, y0 + t / 2, -0.01)
    feat("tap", "M6", (28.0, y0 + t / 2, 0), "Z", 15, "3x from the bridge", 3)
    for sx in (-1, 1):
        s -= cyl(3.0, 12, sx * 34.0, y0 + t / 2, -0.01)
    feat("ream", "6 H7", (34.0, y0 + t / 2, 0), "Z", 12, "2x dowels from the bridge", 2)
    zc = Z_CLAMP_ABOVE_BRIDGE
    hx, hz = CLAMP["holes"][1] / 2, CLAMP["holes"][0] / 2
    from build123d import SlotCenterToCenter, Plane, extrude
    for sx in (-1, 1):
        for sz in (-1, 1):
            pl = Plane(origin=(sx * hx, y0 - 1, zc + sz * hz), x_dir=(0, 0, 1), z_dir=(0, 1, 0))
            s -= extrude(pl * SlotCenterToCenter(2 * SLOT_TRAVEL, 6.6), t + 2)
    feat("slot", f"6.6 x {2 * SLOT_TRAVEL + 6.6:.1f}", (hx, y0, zc + hz), "Y", None, f"4x vertical slots, +-{SLOT_TRAVEL:.0f}: Destaco 603-M flange, M6 x 16 + nut; "
         "set so the clamp locks over centre with the flanges on the stop sleeves", 4)
    return s


def build_pillar(length):
    from stcad.core import cyl, feat
    s = cyl(6.0, length, 0, 0, 0) + cyl(2.995, 5.0, 0, 0, length)
    s += cyl(6.0, 2.0, 0, 0, -2.0)
    s -= cyl(2.5, 12, 0, 0, -2.01)
    feat("pin", "6 g6", (0, 0, length), "Z", 5.0, "spigot into the plate's 6 H7 dowel hole", 1)
    feat("pin", "12 h7", (0, 0, 0), "-Z", 2.0, "register in the 12 H7 counterbore", 1)
    feat("tap", "M6", (0, 0, -2), "Z", 12, "screw from the base / platen", 1)
    return s


def build_sleeve(length):
    from stcad.core import cyl, feat
    s = cyl(SLEEVE_OD / 2, length, 0, 0, 0) - cyl(6.4, length + 2, 0, 0, -1)
    feat("bore", "12.8", (0, 0, 0), "Z", None, "slides over the 12 mm post", 1)
    feat("face", f"{length:.2f} +-0.02", (0, 0, length), "Z", None, "both ends faced, parallel within 0.02; the two sleeves to the same length within 0.02", 1)
    return s


def build_coupling():
    from stcad.core import cyl, feat
    d, h = COUPLING["d"], COUPLING["h"]
    s = cyl(d / 2, 6.0, 0, 0, 0) + cyl(12.0, h - 6.0, 0, 0, 6.0)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        s -= cyl(2.75, 7, 15.0 * math.cos(a), 15.0 * math.sin(a), -0.5)
    feat("thru", "5.5", (10.6, 10.6, 6), "-Z", None, "4x M5 x 10 ISO 4762 to the platen", 4)
    s -= cyl(4.25, h + 2, 0, 0, -1)
    feat("thru", "8.5", (0, 0, h), "-Z", None, "M8 stud to the clamp plunger; M8 nut on top over a 2 mm PU 90A washer (push)", 1)
    from build123d import Pos, RegularPolygon, extrude
    s -= Pos(0, 0, -0.01) * extrude(RegularPolygon((STUD["nut_af"] + 0.2) / math.sqrt(3), 6), POCKET_H + 0.01)
    feat("pocket", f"hex {STUD['nut_af'] + 0.2:.1f} AF x {POCKET_H:.1f}", (0, 0, 0), "Z", POCKET_H,
         "M8 ISO 4032 nut held from turning (lifts the platen); stud end stays 1 mm clear of the platen", 1)
    return s


# ------------------------------------------------------------------------------------------------ checks
def bought_solids(Z, screws, dowels, open_=True):
    """Display-only solids of the bought parts (posts, bushings, hex standoffs, clamp outline) for the assembly picture."""
    from stcad.core import cyl, box
    S = Z["stroke"] if open_ else 0.0
    out = []
    for sx in (-1, 1):
        out.append((cyl(POST_D / 2, Z["post_len"], sx * POST_X, 0, Z["post_bot"]), (0.82, 0.83, 0.85)))
        f0 = Z["flange_bot_closed"] + S
        out.append((cyl(LMF12["flange_d"] / 2, LMF12["flange_t"], sx * POST_X, 0, f0) + cyl(LMF12["D"] / 2, LMF12["L"], sx * POST_X, 0, f0),
                    (0.35, 0.36, 0.38)))
    for x, y in screws:
        out.append((cyl(3.5, LOWER_STANDOFF, x, y, Z["base_top"]), (0.78, 0.66, 0.35)))
        out.append((cyl(3.5, UPPER_SPACER, x, y, Z["platen_bot_closed"] - UPPER_SPACER + S), (0.78, 0.66, 0.35)))
    zc = Z["clamp_axis_mid"]
    L = CLAMP["length"]
    body = box(-14, 14, -14, CLAMP["axis_above_flange"] - CLAMP["flange"][2], zc - 10, zc + L - 40)
    body += box(-CLAMP["flange"][1] / 2, CLAMP["flange"][1] / 2, CLAMP["axis_above_flange"] - CLAMP["flange"][2],
                CLAMP["axis_above_flange"], zc - CLAMP["flange"][0] / 2, zc + CLAMP["flange"][0] / 2)
    out.append((body, (0.36, 0.25, 0.62)))          # Turned accent violet: the bought clamp
    z_tip = Z["coupling_top_closed"] + S
    out.append((cyl(CLAMP["plunger_d"] / 2, zc - 10 - z_tip, 0, 0, z_tip), (0.85, 0.85, 0.86)))
    return out


def checks(Z, plans, probes_cls, h_free, stroke_w, board_t, z_press_fn, t_press_fn, z_pp_top, screws, dowels):
    """Closed and open position of the frame with every insert set. Returns {name: {ok, ...}}."""
    out = {}
    S = Z["stroke"]
    # 1 closed height: the pressure plate face lands where board_jigs.py drew it, for every jig
    rows = []
    for pl in plans:
        zp = z_press_fn(pl)
        face = Z["platen_bot_closed"] - UPPER_SPACER - t_press_fn(pl)
        rows.append(dict(jig=pl["jig"]["id"], face_mm=round(face, 2), drawn_mm=zp, ok=abs(face - zp) < 1e-6))
    out["closed_height"] = dict(ok=all(r["ok"] for r in rows), jigs=rows, z_pp_top=z_pp_top)
    # 2 probes: compressed exactly the working stroke when closed, below full stroke. Bottom probes: collar on the probe
    #   plate top (-G, G = h_free - stroke_w), board face at 0. Top probes: collar on the boss face, G above the board's
    #   back face when the pressure plate face is where it was drawn; the frame moves it by (face - drawn).
    g = h_free - stroke_w
    rows = []
    for pl in plans:
        d_face = Z["platen_bot_closed"] - UPPER_SPACER - t_press_fn(pl) - z_press_fn(pl)
        for p in pl["probes"]:
            c = probes_cls[p["cls"]]
            comp = (h_free - g) if p["side"] == "bot" else h_free - (g + d_face)
            rows.append(dict(jig=pl["jig"]["id"], probe=f"{p['ref']}.{p['pad']}", side=p["side"], compressed=round(comp, 3),
                             full=c["stroke_max"], ok=abs(comp - stroke_w) < 1e-6 and comp < c["stroke_max"]))
    out["probe_stroke"] = dict(ok=all(r["ok"] for r in rows), n=len(rows), working=stroke_w,
                               bad=[r for r in rows if not r["ok"]][:5])
    # 3 opening: lowest moving point (top probe tips, fingers) above the tallest back-side part of a board lifted 3 mm on
    #   its pins (the operator lowers it onto them)
    rows = []
    for pl in plans:
        hb = max([q["h"] for q in pl["parts_b"]] + [0.0])
        top_board = board_t + hb + 3.0
        tops = [p for p in pl["probes"] if p["side"] == "top"]
        low_closed = min([board_t - stroke_w] * bool(tops) + [board_t])           # top probe tip free, or finger face
        gap = low_closed + S - top_board
        rows.append(dict(jig=pl["jig"]["id"], gap_mm=round(gap, 1), ok=gap >= LOAD_GAP_MIN))
    out["loading_gap"] = dict(ok=all(r["ok"] for r in rows), jigs=rows, min_mm=LOAD_GAP_MIN, stroke=S)
    # 4 receptacle tails: under the probe plate inside the base window; above the pressure plate under the platen
    rows = []
    for pl in plans:
        for p in pl["probes"]:
            if p["side"] == "bot":
                z_end = (Z["probe_bot"] + 10.0) - TAIL[p["cls"]] - WIRE_BEND
                inside = abs(p["x"]) < WINDOW[0] / 2 - 2 and abs(p["y"]) < WINDOW[1] / 2 - 2
                room = z_end - (Z["base_bot"] - FOOT_H + 5.0) if inside else z_end - Z["base_top"]
            else:
                z_end = board_t + (h_free - stroke_w) + TAIL[p["cls"]] + WIRE_BEND           # collar at the boss face
                room = Z["platen_bot_closed"] - z_end
            rows.append(dict(jig=pl["jig"]["id"], probe=f"{p['ref']}.{p['pad']}", room_mm=round(room, 1), ok=room >= 1.0))
    bad = [r for r in rows if not r["ok"]]
    out["receptacle_tails"] = dict(ok=not bad, n=len(rows), least_mm=min(r["room_mm"] for r in rows), hits=bad[:6])
    # 5 the frame meets the plates' shared pattern: standoffs and pillars on the plates' screw and dowel positions, on
    #   base material (outside the window) and inside the platen
    pts = list(screws) + list(dowels)
    out["pattern"] = dict(ok=all(abs(x) < PLATEN[0] / 2 - 8 and abs(y) < PLATEN[1] / 2 - 8 for x, y in pts)
                          and all(abs(x) > WINDOW[0] / 2 + 7 or abs(y) > WINDOW[1] / 2 + 7 for x, y in pts), screws=screws, dowels=dowels)
    # 6 clamp: force against the probes, stroke
    f_need = 0.0
    for pl in plans:
        f = sum(probes_cls[p["cls"]]["f_w"] for p in pl["probes"])
        f_need = max(f_need, f)
    out["clamp"] = dict(ok=CLAMP["force"] >= 3 * f_need and S >= 30.0, model=CLAMP["model"], stroke=S,
                        holding_N=CLAMP["force"], probes_N=round(f_need, 1))
    # 8 clamp reach (rev C, data sheet 8 Dec 2026): plunger tip, extended = frame closed, sits above the coupling with room
    #   for the jam nut, the top nut and the washer; the stud is a stock length; the upright stops below the clamp
    #   body's rear so the handle can drop past the flange plane when it locks open.
    zc = Z["clamp_axis_mid"]
    z_tip = zc - (CLAMP["tip_to_flange_front"] + CLAMP["flange_front_to_hole"] + CLAMP["holes"][0] / 2)
    gap = z_tip - Z["coupling_top_closed"]
    need = 2 * STUD["nut_h"] + STUD["washer_t"] + 2.0
    stud_min = STUD["eng_plunger"] + gap + COUPLING["h"] - POCKET_H + STUD["nut_h"]
    stud = 5 * math.ceil(stud_min / 5.0)
    eng = STUD["eng_plunger"] + (stud - stud_min)
    body_rear = zc - CLAMP["flange_front_to_hole"] - CLAMP["holes"][0] / 2 + CLAMP["flange"][0] + CLAMP["flange_rear_to_body_rear"]
    up_top = Z["bridge_top"] + UPRIGHT[1]
    slot_top = zc + CLAMP["holes"][0] / 2 + SLOT_TRAVEL + 3.3
    out["clamp_reach"] = dict(ok=gap - SLOT_TRAVEL >= need and eng <= CLAMP["plunger_tap_depth"] - 1.0
                              and body_rear - up_top >= 5.0 and up_top - slot_top >= 4.0,
                              tip_above_coupling_mm=round(gap, 1), needs_mm=need, stud=f"M8 x {stud} DIN 976-1",
                              stud_in_plunger_mm=round(eng, 1), handle_clear_mm=round(body_rear - up_top, 1),
                              wall_above_slots_mm=round(up_top - slot_top, 1))
    # 7 posts: the bushings stay on the posts, open
    eng_open = Z["bridge_bot"] - (Z["flange_bot_closed"] + S)
    out["bushing_on_post"] = dict(ok=eng_open >= LMF12["L"], length_left_mm=round(eng_open, 1))
    return out
