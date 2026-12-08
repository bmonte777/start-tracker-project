"""Canopus - Phase 8, deliverable 4 (rest): pogo-pin test and programming jigs for the three boards.

  ST-931  ST-501 rev B mainboard jig: clamshell. 16 probes from below on the front face (rails, ground, BOOTSEL);
          17 from above on the back face: battery input J1, the two Tag-Connect pad sets J5 (ESP32 UART, EN, IO0) and
          J6 (RP2354A SWD), +3V3, +5V, VBUS_A.
  ST-932  ST-520 cartridge (encoder) board jig: 9 probes from below on its test-point grid (2.15 mm pitch); a magnet
          on a hand spindle above the MT6835, at the product's gap.
  ST-933  ST-602 battery board jig: 11 probes from below on the cell tabs, pack pads, SMBus pads and test points;
          the board is located by a pocket (it has no holes).
  ST-930  The common press frame they drop into (drawn here from rev B, rev C after the 603-M data sheet: board_jigs_frame.py) and the station controller
          (STATION).

Every probe position is read from the KiCad file (tools/production/board_jigs_pads.py), so a board change moves the
probes with it. The board lies face-down: F side on the bottom probes. Per jig three plates in POM-C (JLCCNC):
  -1 nest (board rests on support islands at Z = 0; pockets for front-side parts; tooling pins in two board holes),
  -2 probe plate (receptacles press-fitted; wiring underneath),
  -3 pressure plate (under the press platen: fingers onto the back face above every probe area; top probes on ST-931,
     the magnet spindle on ST-932).
Checks (written to board-jigs.json, the script stops on a failure): probe pitch against the probe class, probe and
finger clear of every courtyard, support island and finger within reach of every probe, nest pockets clear of every
front-side part, plates do not touch the board's parts in the closed position.

Writes hardware/production/board-jigs/: step/, stl/ (none: all machined), drawings/ (A4, as the fixtures),
iso/, probes-<jig>.csv (probe, pad, net, x, y, class, wire colour, controller channel), board-jigs.json (read by the
cost model), maps/<jig>.png (probe map over the board), and the README with the station script specification.

usage: python3 tools/production/board_jigs.py [--check]     (--check: probe selection and checks only, no CAD)
"""
import csv
import json
import math
import os
import shutil
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "production"))
sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))
import board_jigs_pads as BP  # noqa: E402
from stcad import params as P  # noqa: E402

OUT = os.path.join(ROOT, "hardware", "production", "board-jigs")
REV = ("C", "2026-12-08")          # rev B: ST-930 frame drawn; pressure plates to one top height. rev C: 603-M data sheet
                                   # (tapped plunger: M8 stud and nut pocket in ST-930-7; upright 92 high, slots +-5)
USD_EUR = round(1 / 1.0801, 4)        # ECB 4 Dec 2026, as the cost model
EC = os.path.join(ROOT, "hardware", "electronics")

# ------------------------------------------------------------------------------------------------ probe classes
# Filled from the price research of 7 Dec 2026 (sources in PRICES below and in the README). Geometry: a receptacle is
# press-fitted in the plate with its collar on the plate face; the probe sits in it. e_free = how far the probe tip
# stands above the receptacle collar when free; w = working travel (2/3 of full travel, the makers' recommendation).
PROBES = {}          # set by load_probe_data()
PRICES = {}


def load_probe_data():
    from board_jigs_data import PROBE_CLASSES, PART_PRICES
    PROBES.update(PROBE_CLASSES)
    PRICES.update(PART_PRICES)


# ------------------------------------------------------------------------------------------------ jig definitions
# (ref, pad, class, role, side) - side "bot" = probe from below (front face), "top" = from above (back face)
J501 = [
    ("TP3", "1", "std", "VSYS rail (charger output)", "bot"),
    ("TP2", "1", "std", "VBAT after the input switch", "bot"),
    ("TP33", "1", "std", "+1V1 RP2354A core", "bot"),
    ("TP34", "1", "std", "+3V3A analogue rail", "bot"),
    ("TP30", "1", "std", "VMOT motor rail (boost output)", "bot"),
    ("TP29", "1", "std", "VM_IN boost input", "bot"),
    ("TP4", "1", "std", "VBUS_CHG charger input (0 V with no USB)", "bot"),
    ("TP19", "1", "std", "VPB port B output (off)", "bot"),
    ("TP15", "1", "std", "PDA_LDO3V3 port A PD controller LDO", "bot"),
    ("TP5", "1", "std", "CHG_REGN charger regulator", "bot"),
    ("TP6", "1", "std", "CHG_STAT charger status", "bot"),
    ("TP47", "1", "std", "BOOTSEL_PAD: held low to start the RP2354A USB loader if SWD fails", "bot"),
    ("TP10", "1", "std", "GND", "bot"),
    ("TP11", "1", "std", "GND", "bot"),
    ("TP31", "1", "std", "GND", "bot"),
    ("TP32", "1", "std", "GND", "bot"),
    ("J1", "1", "power", "VBAT_IN: the bench supply (the pack's place), 7.4 V, current limited", "top"),
    ("J1", "2", "power", "GND return", "top"),
    ("J5", "1", "fine", "+3V3 sense (the adapter does not power the board)", "top"),
    ("J5", "2", "fine", "ESP_EN (reset) from the USB-UART RTS", "top"),
    ("J5", "3", "fine", "ESP_TXD0 to the USB-UART RX", "top"),
    ("J5", "4", "fine", "ESP_RXD0 from the USB-UART TX", "top"),
    ("J5", "5", "fine", "GND", "top"),
    ("J5", "6", "fine", "ESP_IO0 (boot mode) from the USB-UART DTR", "top"),
    ("J6", "1", "fine", "+3V3 reference for the Debug Probe", "top"),
    ("J6", "2", "fine", "RP_SWDIO", "top"),
    ("J6", "3", "fine", "RP_RUN (reset)", "top"),
    ("J6", "4", "fine", "RP_SWCLK", "top"),
    ("J6", "5", "fine", "GND", "top"),
    ("J6", "6", "fine", "LINK_RX (UART from the ESP32: watched during the self-test)", "top"),
    ("TP27", "1", "std", "+3V3 system rail", "top"),
    ("TP28", "1", "std", "+5V rail", "top"),
    ("TP12", "1", "std", "VBUS_A (0 V with no USB: checks the port A switch is off)", "top"),
]
J520 = [
    ("TP1", "1", "fine", "+3V3 supply to the MT6835 (from the station, current measured)", "bot"),
    ("TP2", "1", "fine", "GND", "bot"),
    ("TP3", "1", "fine", "ENC_CS", "bot"),
    ("TP4", "1", "fine", "ENC_SCK", "bot"),
    ("TP5", "1", "fine", "ENC_MISO", "bot"),
    ("TP6", "1", "fine", "ENC_MOSI", "bot"),
    ("TP7", "1", "fine", "CAL_EN", "bot"),
    ("TP8", "1", "fine", "ENC_PWM output", "bot"),
    ("TP9", "1", "fine", "NTC (thermistor divider)", "bot"),
]
J602 = [
    ("J1", "1", "power", "BP: cell stack + (cell simulator, 7.4 V)", "bot"),
    ("J2", "1", "power", "GND: cell stack -", "bot"),
    ("J3", "1", "fine", "MID: cell 1 / cell 2 junction (cell simulator, 3.7 V)", "bot"),
    ("J4", "1", "power", "PACKP: pack + (output, and the charger to wake the gauge)", "bot"),
    ("J5", "1", "power", "PACKN: pack - (after the sense resistor)", "bot"),
    ("J6", "1", "fine", "SMBC_J: SMBus clock (read by the ST-934 Pico)", "bot"),
    ("J7", "1", "fine", "SMBD_J: SMBus data (read by the ST-934 Pico)", "bot"),
    ("J8", "1", "fine", "PRES_J: pack-present", "bot"),
    ("TP1", "1", "std", "FUSE_G: chemical-fuse gate (must stay low)", "bot"),
    ("TP2", "1", "std", "GND", "bot"),
    ("TP3", "1", "std", "VCC: gauge supply", "bot"),
]

JIGS = [
    dict(id="ST-931", name="ST-501 rev B mainboard test and programming jig", board="ST-501 rev B",
         pcb=os.path.join(EC, "mainboard-prod", "st-501-prod.kicad_pcb"), locate=("H1", "H4"), probes=J501, magnet=None),
    dict(id="ST-932", name="ST-520 cartridge board test jig", board="ST-520",
         pcb=os.path.join(EC, "cartridge-board", "st-520.kicad_pcb"), locate=("H1", "H2"), probes=J520, magnet="U1"),
    dict(id="ST-933", name="ST-602 battery board test jig", board="ST-602",
         pcb=os.path.join(EC, "battery-board", "st-602.kicad_pcb"), locate=None, probes=J602, magnet=None),
]

PLATE = (150.0, 110.0)          # every insert plate: one size, so the three jigs share one press frame
T_PROBE_PLATE = 10.0            # probe plate thickness (receptacle press length)
RECESS = 2.0                    # nest floor under the board: clears every part up to RECESS - 0.5
ISLAND_D = 5.0                  # support islands (nest) and pressure fingers, diameter
FINGER_D = 5.0
CLEAR = 0.5                     # courtyard clearance for islands, fingers, pockets
REACH = 9.0                     # every probe needs an island (below) and a finger (above) within this distance
PIN_D = 3.0                     # tooling pins: ISO 8734 3 m6, in the board's 3.2 mm holes
MAGNET_GAP = 1.5                # ST-520: magnet face to the MT6835 top, the production gap (D96 nominal)
FINGER_D_SMALL = 3.0            # second pass where a 5 mm finger does not fit
# Parts a finger may press on, where the bare board around a probe group has no room: metal-shielded modules (flat
# can) and moulded power inductors and DFN power MOSFETs (solid bodies; 2 N per probe is below a pick-and-place
# nozzle's placement force). These fingers get a 1 mm polyurethane tip (shore 70A) glued on.
PRESSABLE = {"ST-931": ("U13", "U24", "L1", "L3", "Q2", "Q3")}
PRESS_MARGIN = 0.75             # finger disk this far inside the part's courtyard


def plan(j):
    """Read the board, place probes, islands, fingers and pockets; run the checks. Returns a dict (no CAD)."""
    d = BP.read_board(j["pcb"])
    b = d["board"]
    probes = []
    for ref, num, cls, role, side in j["probes"]:
        p = BP.pad(d, ref, num)
        want = "F" if side == "bot" else "B"
        if ref.startswith("J") and p["kind"] == "connect":     # Tag-Connect pads: on the footprint's side
            pass
        assert p["side"] == want or (ref.startswith("J") and d_side(d, ref) == want), (j["id"], ref, num, p["side"], side)
        probes.append(dict(ref=ref, pad=num, net=p["net"], x=p["x"], y=p["y"], pw=p["w"], ph=p["h"], cls=cls,
                           role=role, side=side))
    parts_f = [q for q in d["parts"] if q["side"] == "F" and q["bbox"] and q["h"] > 0]
    parts_b = [q for q in d["parts"] if q["side"] == "B" and q["bbox"] and q["h"] > 0]
    half_w, half_h = b["w"] / 2, b["h"] / 2
    rnd = b["round_d"]

    def inside(x, y, m):
        if rnd:
            return math.hypot(x, y) <= rnd / 2 - m
        return abs(x) <= half_w - m and abs(y) <= half_h - m

    def clear_of(x, y, r, parts, extra=CLEAR):
        for q in parts:
            x0, x1, y0, y1 = q["bbox"]
            dx = max(x0 - x, 0, x - x1)
            dy = max(y0 - y, 0, y - y1)
            if math.hypot(dx, dy) < r + extra:
                return False
        return True

    holes = {h["ref"]: (h["x"], h["y"]) for h in d["holes"]}
    cut = b.get("cutouts", [])

    def free(x, y, r, parts, probe_side):
        if not inside(x, y, r + 0.8):
            return False
        for cx, cy, cd in cut:
            if math.hypot(x - cx, y - cy) < cd / 2 + r + 0.8:
                return False
        for hx, hy in holes.values():
            if math.hypot(x - hx, y - hy) < 1.6 + r + 0.5:
                return False
        for p in probes:
            lim = r + PROBES[p["cls"]]["hole_d"] / 2 + 0.6 if p["side"] == probe_side else 0
            if math.hypot(x - p["x"], y - p["y"]) < lim:
                return False
        return clear_of(x, y, r, parts)

    press_ok = [q for q in parts_b if q["ref"] in PRESSABLE.get(j["id"], ())]

    def place_supports(parts, probe_side, pressable=()):
        """Greedy: every probe that pushes this face gets a support within REACH (5 mm, else 3 mm; on a pressable module
        top if the bare board has no room), plus the board's corners. Returns [(x, y, d, z_contact)]."""
        cands = []
        step = 0.5
        nx, ny = int(b["w"] / step), int(b["h"] / step)
        for dia in (ISLAND_D, FINGER_D_SMALL):
            for i in range(nx + 1):
                for k in range(ny + 1):
                    x, y = -half_w + i * step, -half_h + k * step
                    if free(x, y, dia / 2, parts, probe_side):
                        cands.append((x, y, dia, 0.0))
        for q in pressable:                                      # part tops: the largest disk that fits inside
            x0, x1, y0, y1 = q["bbox"]
            for dia in (ISLAND_D, FINGER_D_SMALL, 2.0):
                m = PRESS_MARGIN + dia / 2
                if x1 - x0 < 2 * m or y1 - y0 < 2 * m:
                    continue
                xc, yc = (x0 + x1) / 2, (y0 + y1) / 2               # grid from the part centre, so a tight fit is found
                for i in range(-int((x1 - x0) / step), int((x1 - x0) / step) + 1):
                    for k in range(-int((y1 - y0) / step), int((y1 - y0) / step) + 1):
                        x, y = xc + i * step / 2, yc + k * step / 2
                        if x0 + m - 1e-6 <= x <= x1 - m + 1e-6 and y0 + m - 1e-6 <= y <= y1 - m + 1e-6:
                            cands.append((round(x, 3), round(y, 3), dia, q["h"]))
                break
        if probe_side == "top" and j["magnet"]:                  # keep the magnet spindle's bore free
            mq = next(q for q in d["parts"] if q["ref"] == j["magnet"])
            cands = [c for c in cands if math.hypot(c[0] - mq["x"], c[1] - mq["y"]) >= SPINDLE_D / 2 + c[2] / 2 + 1.0]
        chosen = []
        pushers = [p for p in probes if p["side"] != probe_side]          # probes on the other face push this face
        rest = ([(sx * half_w * 0.85, sy * half_h * 0.85) for sx in (-1, 1) for sy in (-1, 1)] if not rnd else
                [(rnd / 2 * 0.72 * math.cos(math.radians(a)), rnd / 2 * 0.72 * math.sin(math.radians(a))) for a in (90, 210, 330)])
        targets = [(p["x"], p["y"]) for p in pushers] + rest
        for tx, ty in targets:
            if any(math.hypot(tx - c[0], ty - c[1]) <= REACH * 0.6 for c in chosen):
                continue
            # prefer a 5 mm support on bare board, then 3 mm, then a module top
            ranked = sorted(cands, key=lambda c: (math.hypot(c[0] - tx, c[1] - ty) > REACH * 0.6, c[3] > 0, c[2] < ISLAND_D,
                                                  math.hypot(c[0] - tx, c[1] - ty)))
            best = ranked[0] if ranked else None
            if best and best not in chosen:
                chosen.append(best)
        return chosen

    islands = place_supports(parts_f, "bot")                 # nest islands touch the front face
    fingers = place_supports(parts_b, "top", press_ok)       # pressure fingers touch the back face
    # pockets in the nest for front-side parts taller than the recess clears
    pockets = [dict(ref=q["ref"], bbox=q["bbox"], depth=round(q["h"] + 1.0, 2)) for q in parts_f if q["h"] + 0.5 > RECESS]
    # checks
    chk = {}
    worst_pitch = []
    for side in ("bot", "top"):
        ps = [p for p in probes if p["side"] == side]
        for i in range(len(ps)):
            for k in range(i + 1, len(ps)):
                dd = math.hypot(ps[i]["x"] - ps[k]["x"], ps[i]["y"] - ps[k]["y"])
                need = max(PROBES[ps[i]["cls"]]["pitch_min"], PROBES[ps[k]["cls"]]["pitch_min"])
                worst_pitch.append((dd - need, f"{ps[i]['ref']}.{ps[i]['pad']}-{ps[k]['ref']}.{ps[k]['pad']}", round(dd, 3), need))
    worst_pitch.sort()
    chk["pitch"] = dict(ok=(not worst_pitch) or worst_pitch[0][0] >= -1e-6, tightest=worst_pitch[:3])
    reach_bad = []
    for p in probes:
        sup = islands if p["side"] == "top" else fingers          # a probe pushes the board: the other side must hold it
        dmin = min((math.hypot(p["x"] - c[0], p["y"] - c[1]) for c in sup), default=99)
        if dmin > REACH:
            reach_bad.append((p["ref"], p["pad"], round(dmin, 1)))
    chk["support_reach"] = dict(ok=not reach_bad, far=reach_bad, reach_mm=REACH)
    # probe tips clear of the board's own parts on that face (a probe must land on bare copper)
    hit = []
    for p in probes:
        parts = parts_f if p["side"] == "bot" else parts_b
        r = min(p["pw"], p["ph"]) / 2 * 0.6
        own_ref = p["ref"]
        if not clear_of(p["x"], p["y"], r, [q for q in parts if q["ref"] != own_ref], extra=0.0):
            hit.append(f"{p['ref']}.{p['pad']}")
    chk["probe_on_bare_pad"] = dict(ok=not hit, blocked=hit)
    chk["islands"] = len(islands)
    chk["fingers"] = len(fingers)
    chk["unknown_heights"] = d["unknown_heights"]
    used = []
    for x, y, dia, zc in fingers:
        if zc > 0:
            for q in press_ok:
                x0, x1, y0, y1 = q["bbox"]
                if x0 <= x <= x1 and y0 <= y <= y1 and q["ref"] not in used:
                    used.append(q["ref"])
    mag = next((q for q in d["parts"] if q["ref"] == j["magnet"]), None) if j["magnet"] else None
    return dict(jig=j, data=d, board=b, probes=probes, islands=islands, fingers=fingers, pockets=pockets, holes=holes,
                checks=chk, parts_f=parts_f, parts_b=parts_b, finger_parts=used,
                magnet_xy=(mag["x"], mag["y"]) if mag else None, magnet_h=mag["h"] if mag else None)


def d_side(d, ref):
    for q in d["parts"]:
        if q["ref"] == ref:
            return q["side"]
    return None


# ------------------------------------------------------------------------------------------------ stack and CAD
# Z = 0 is the board's front face resting on the nest islands (closed and open: the islands are the hard stop).
# Bottom probes: free tip H_FREE above the probe plate's top face; the nest is G = H_FREE - working stroke thick, so a
# closed jig compresses every probe by exactly its working stroke. H_FREE is the INGUN probe-in-receptacle height
# (receptacle collar flush with the plate face); it is checked on the first set with a height gauge and set with
# 0.1 mm shims under the nest (the M4 screws pass through them).
H_FREE = 8.0
STROKE_W = 4.3                  # INGUN GKS-100 / GKS-050 recommended working stroke (datasheets)
G = H_FREE - STROKE_W           # nest thickness, 3.7
T_PRESS = 10.0                  # pressure plate thickness, the least (ST-931); the others are thicker (t_press)
# Every pressure plate's top face is at Z_PP_TOP, so the ST-930 frame closes to one fixed hard stop for all three jigs and
# the platen carries the same spacers for each (rev B, 8 Dec 2026: ST-932-3 and ST-933-3 thicker, nothing else moves).
Z_PP_TOP = 21.5
LIP = 1.0                       # nest lip around the board pocket (locates the board; ST-933 has no holes)
POCKET_CL = 0.3                 # board pocket clearance
PLATE_CL_ABOVE = 2.0            # pressure plate face above the tallest back-side part
DOWELS = [(-66.0, 0.0), (66.0, 0.0)]                   # 6 H7, shared by all plates and the frame
SCREWS = [(sx * 66.0, sy * 45.0) for sx in (-1, 1) for sy in (-1, 1)]   # M4 to the frame
NEST_HOLE = {"std": 2.0, "power": 3.6, "fine": 1.2}   # plunger clearance through the nest / boss face
BOSS_WALL = 1.5
SPINDLE_D = 8.0
MAG_D, MAG_H = 6.0, 2.5         # the product's encoder magnet (params CART magnet_d / magnet_h)


def z_press(pl):
    hb = max([q["h"] for q in pl["parts_b"]] + [0.0])
    return round(BP.BOARD_T + hb + PLATE_CL_ABOVE, 2)


def t_press(pl):
    """Pressure plate thickness: its face at z_press, its top at Z_PP_TOP (the frame's fixed closed height)."""
    t = round(Z_PP_TOP - z_press(pl), 2)
    assert t >= T_PRESS - 1e-6, (pl["jig"]["id"], t)
    return t


def _outline_cut(pl, grow, z0, z1):
    from stcad.core import box, cyl
    b = pl["board"]
    if b["round_d"]:
        return cyl(b["round_d"] / 2 + grow, z1 - z0, 0, 0, z0)
    return box(-b["w"] / 2 - grow, b["w"] / 2 + grow, -b["h"] / 2 - grow, b["h"] / 2 + grow, z0, z1)


def _plate_common(s, z0, z1):
    from build123d import Pos
    from stcad.core import cyl, feat
    for x, y in DOWELS:
        s -= cyl(3.0, z1 - z0 + 2, x, y, z0 - 1)
    feat("ream", "6 H7", (DOWELS[1][0], 0, z1), "-Z", None, "dowel holes, shared with the frame (one each side)", 2)
    for x, y in SCREWS:
        s -= cyl(2.25, z1 - z0 + 2, x, y, z0 - 1)
    feat("thru", "4.5", (SCREWS[0][0], SCREWS[0][1], z1), "-Z", None, "M4 to the frame standoffs", 4)
    return s


def build_nest(pl):
    from stcad.core import box, cyl, feat
    W, H = PLATE
    s = box(-W / 2, W / 2, -H / 2, H / 2, -G, LIP)
    s -= _outline_cut(pl, POCKET_CL, -RECESS, LIP + 1)
    feat("pocket", "board outline +0.3", (0, 0, LIP), "-Z", round(LIP + RECESS, 2), "board pocket; floor 2.0 below the board", 1)
    for x, y, dia, zc in pl["islands"]:
        s += cyl(dia / 2, RECESS, x, y, -RECESS)
    feat("boss", "islands", (0, 0, 0), "Z", RECESS, "support islands, top = the board's rest plane (Z 0), flat within 0.05", len(pl["islands"]))
    n = 0
    for p in pl["probes"]:
        if p["side"] == "bot":
            s -= cyl(NEST_HOLE[p["cls"]] / 2, G + LIP + 2, p["x"], p["y"], -G - 1)
            n += 1
    feat("thru", "probe clearance", (0, 0, 0), "-Z", None, "2.0 std / 3.6 power / 1.2 fine, at every bottom probe", n)
    for q in pl["pockets"]:
        x0, x1, y0, y1 = q["bbox"]
        s -= box(x0 - CLEAR, x1 + CLEAR, y0 - CLEAR, y1 + CLEAR, -G - 1, 1)
    if pl["pockets"]:
        feat("thru", "part windows", (0, 0, 0), "-Z", None, "front-side parts taller than 1.5 mm: " +
             ", ".join(q["ref"] for q in pl["pockets"]), len(pl["pockets"]))
    for ref in (pl["jig"]["locate"] or ()):
        hx, hy = pl["holes"][ref]
        s -= cyl(1.5, G + LIP + 2, hx, hy, -G - 1)
    if pl["jig"]["locate"]:
        feat("ream", "3 H7", (0, 0, 0), "-Z", None, "tooling pins ISO 8734 3 m6 x 10, standing 3.0 above the rest plane, in "
             + " and ".join(pl["jig"]["locate"]), 2)
    return _plate_common(s, -G, LIP)


def build_probe_plate(pl):
    from stcad.core import box, cyl, feat
    W, H = PLATE
    z1 = -G
    z0 = z1 - T_PROBE_PLATE
    s = box(-W / 2, W / 2, -H / 2, H / 2, z0, z1)
    by_cls = {}
    for p in pl["probes"]:
        if p["side"] == "bot":
            s -= cyl(PROBES[p["cls"]]["hole_d"] / 2, T_PROBE_PLATE + 2, p["x"], p["y"], z0 - 1)
            by_cls[p["cls"]] = by_cls.get(p["cls"], 0) + 1
    for c, n in by_cls.items():
        feat("ream", f"{PROBES[c]['hole_d']:.2f}", (0, 0, z1), "-Z", None, f"receptacle {PROBES[c]['receptacle']}, press fit, "
             "collar flush with the top face", n)
    deep = []
    for q in pl["pockets"]:
        dz = q["depth"] - G
        if dz > 0:
            x0, x1, y0, y1 = q["bbox"]
            s -= box(x0 - CLEAR, x1 + CLEAR, y0 - CLEAR, y1 + CLEAR, z1 - dz, z1 + 1)
            deep.append(f"{q['ref']} {dz:.1f}")
    if deep:
        feat("pocket", "part pockets", (0, 0, z1), "-Z", None, "under tall front-side parts (depth): " + ", ".join(deep), len(deep))
    for ref in (pl["jig"]["locate"] or ()):
        hx, hy = pl["holes"][ref]
        s -= cyl(1.5, 3.3, hx, hy, z1 - 3.3)
    if pl["jig"]["locate"]:
        feat("ream", "3 H7", (0, 0, z1), "-Z", 3.3, "tooling pin ends", 2)
    return _plate_common(s, z0, z1)


def build_pressure_plate(pl):
    from stcad.core import box, cyl, feat
    W, H = PLATE
    zp = z_press(pl)
    T = t_press(pl)
    s = box(-W / 2, W / 2, -H / 2, H / 2, zp, zp + T)
    for x, y, dia, zc in pl["fingers"]:
        z = BP.BOARD_T + zc
        s += cyl(dia / 2, zp - z + 0.01, x, y, z)
    on_parts = [f for f in pl["fingers"] if f[3] > 0]
    feat("boss", "fingers", (0, 0, zp), "-Z", None, f"pressure fingers 5 / 3 / 2 mm, faces flat within 0.05; {len(on_parts)} press on "
         "part bodies (" + ", ".join(pl["finger_parts"]) + ") and carry a 1 mm PU 70A pad" if on_parts else
         "pressure fingers 5 / 3 mm, faces flat within 0.05", len(pl["fingers"]))
    tops = [p for p in pl["probes"] if p["side"] == "top"]
    for p in tops:
        z = BP.BOARD_T + G
        d = max(PROBES[p["cls"]]["hole_d"] + 2 * BOSS_WALL, 4.0)
        s += cyl(d / 2, zp - z + 0.01, p["x"], p["y"], z)
    for p in tops:
        z = BP.BOARD_T + G
        s -= cyl(NEST_HOLE[p["cls"]] / 2, 2.0, p["x"], p["y"], z - 0.5)
        s -= cyl(PROBES[p["cls"]]["hole_d"] / 2, zp + T - z, p["x"], p["y"], z + 1.0)
    if tops:
        feat("ream", "receptacles", (0, 0, zp + T), "-Z", None, "top probes in bosses: receptacles pressed from the top face, "
             "boss face 3.7 above the board", len(tops))
    if pl["jig"]["magnet"]:
        u = pl["magnet_xy"]
        s -= cyl(SPINDLE_D / 2, T + 30, u[0], u[1], zp - 20)
        feat("ream", "8 H7", (u[0], u[1], zp + T), "-Z", None, "magnet spindle bore over the MT6835 (spindle -4 runs in the POM)", 1)
    return _plate_common(s, zp, zp + T)


def build_spindle(pl):
    from stcad.core import cyl, feat
    zp = z_press(pl)
    z_m = BP.BOARD_T + pl["magnet_h"] + MAGNET_GAP
    L = zp + t_press(pl) - z_m
    s = cyl(SPINDLE_D / 2 - 0.01, L, 0, 0, z_m) + cyl(8.0, 12.0, 0, 0, zp + t_press(pl))
    s -= cyl(MAG_D / 2 + 0.025, MAG_H, 0, 0, z_m)
    feat("pocket", "6.05", (0, 0, z_m), "Z", MAG_H, "magnet pocket: the product's diametric magnet, glued (Loctite AA 330)", 1)
    feat("turn", "8 g6", (0, 0, z_m), "Z", round(L, 2), "shaft, runs in the pressure plate bore; knurled knob 16 x 12", 1)
    return s


def plate_defs(pl):
    """PartDefs for one jig; ids <jig>-1 nest, -2 probe plate, -3 pressure plate, -4 spindle (ST-932)."""
    from stcad.core import PartDef
    jid = pl["jig"]["id"]
    name = pl["jig"]["board"]
    common = ["Coordinates: board centre = origin; Z 0 = the board's front face on the islands (board face-down).",
              f"Generated from {pl['board']['path']} by tools/production/board_jigs.py; re-run when the board changes."]
    defs = [
        PartDef(f"{jid}-1", f"Nest, {name}", "machined", "POM-C", 1, lambda: build_nest(pl), finish=P.MAT["POM-C"]["finish"],
                tol="ISO 2768-m; island tops flat within 0.05 and at the nominal height +/-0.03", notes=common, group="93x",
                color=(0.92, 0.92, 0.9)),
        PartDef(f"{jid}-2", f"Probe plate, {name}", "machined", "POM-C", 1, lambda: build_probe_plate(pl),
                finish=P.MAT["POM-C"]["finish"], tol="ISO 2768-m; receptacle holes position +/-0.03 (CNC drilled, then reamed)",
                notes=common + ["Probe list and wiring: probes-" + jid + ".csv."], group="93x", color=(0.2, 0.2, 0.22)),
        PartDef(f"{jid}-3", f"Pressure plate, {name}", "machined", "POM-C", 1, lambda: build_pressure_plate(pl),
                finish=P.MAT["POM-C"]["finish"], tol="ISO 2768-m; finger faces flat within 0.05", notes=common, group="93x",
                color=(0.92, 0.92, 0.9)),
    ]
    if pl["jig"]["magnet"]:
        defs.append(PartDef(f"{jid}-4", "Magnet spindle", "turned", "304", 1, lambda: build_spindle(pl), finish="As turned, knob knurled",
                            tol="ISO 2768-m; shaft 8 g6", notes=["Turned by hand during the test: the board reads a full turn."],
                            group="93x", color=(0.7, 0.7, 0.72)))
    return defs


def frame_defs(plans):
    """PartDefs of the ST-930 press frame (board_jigs_frame.py), in the jig frame where they are fitted (pillars,
    sleeves and coupling in their own frame, placed by frame_place())."""
    import board_jigs_frame as F
    from stcad.core import PartDef
    Z = F.geometry(Z_PP_TOP, G, T_PROBE_PLATE)
    mat = P.MAT["6061"]["finish"]
    common = ["Coordinates: the jig frame (board_jigs.py): Z 0 = the board's front face on the nest islands; +Y = back.",
              "Generated by tools/production/board_jigs.py + board_jigs_frame.py; re-run after any jig change."]
    D = [
        ("ST-930-1", "Frame base plate", lambda: F.build_base(Z, SCREWS, DOWELS), (0.75, 0.76, 0.78),
         "ISO 2768-m; top face flat within 0.05; post seats square to it within 0.02"),
        ("ST-930-2", "Frame platen", lambda: F.build_platen(Z, SCREWS, DOWELS), (0.75, 0.76, 0.78),
         "ISO 2768-m; bushing bores 21 H7 at 200.00 +-0.02 apart; underside flat within 0.05"),
        ("ST-930-3", "Frame bridge", lambda: F.build_bridge(Z), (0.75, 0.76, 0.78),
         "ISO 2768-m; post holes 200.00 +-0.05 apart"),
        ("ST-930-4", "Lower locating pillar (x2)", lambda: F.build_pillar(F.LOWER_STANDOFF), (0.7, 0.7, 0.72),
         "ISO 2768-m; length 30.00 +-0.02, spigot square within 0.02"),
        ("ST-930-5", "Upper locating pillar (x2)", lambda: F.build_pillar(F.UPPER_SPACER), (0.7, 0.7, 0.72),
         "ISO 2768-m; length 25.00 +-0.02, spigot square within 0.02"),
        ("ST-930-6", "Stop sleeve (x2)", lambda: F.build_sleeve(Z["sleeve_len"]), (0.7, 0.7, 0.72),
         f"ISO 2768-m; length {Z['sleeve_len']:.2f} +-0.02, ends parallel 0.02"),
        ("ST-930-7", "Plunger coupling", lambda: F.build_coupling(), (0.7, 0.7, 0.72), "ISO 2768-m"),
        ("ST-930-8", "Clamp upright", lambda: F.build_upright(), (0.75, 0.76, 0.78), "ISO 2768-m; front face square to the base within 0.1"),
    ]
    qty = {"ST-930-4": 2, "ST-930-5": 2, "ST-930-6": 2}
    defs = []
    for pid, name, fn, col, tol in D:
        kind = "turned" if pid in ("ST-930-4", "ST-930-5", "ST-930-6", "ST-930-7") else "machined"
        defs.append(PartDef(pid, name, kind, "6061", qty.get(pid, 1), fn, finish=mat, tol=tol, notes=common, group="93x", color=col))
    return defs, Z


def frame_place(pid, shape, Z):
    """Move a frame part from its build frame to where it sits in the closed jig."""
    from build123d import Pos
    import board_jigs_frame as F
    if pid == "ST-930-4":
        return [Pos(x, y, Z["base_top"]) * shape for x, y in DOWELS]
    if pid == "ST-930-5":
        from build123d import Rot
        return [Pos(x, y, Z["platen_bot_closed"]) * (Rot(180, 0, 0) * shape) for x, y in DOWELS]
    if pid == "ST-930-6":
        return [Pos(sx * F.POST_X, 0, Z["base_top"]) * shape for sx in (-1, 1)]
    if pid == "ST-930-7":
        return [Pos(0, 0, Z["platen_top_closed"]) * shape]
    if pid == "ST-930-8":
        return [Pos(0, 0, Z["bridge_top"]) * shape]
    return [shape]


def stack_checks(pl):
    """Closed-position checks of the generated stack (no CAD needed)."""
    out = {}
    zp = z_press(pl)
    bad = []
    for p in [q for q in pl["probes"] if q["side"] == "top"]:
        d = max(PROBES[p["cls"]]["hole_d"] + 2 * BOSS_WALL, 4.0)
        for q in pl["parts_b"]:
            if q["ref"] == p["ref"] or q["h"] + 0.3 < G:
                continue
            x0, x1, y0, y1 = q["bbox"]
            dd = math.hypot(max(x0 - p["x"], 0, p["x"] - x1), max(y0 - p["y"], 0, p["y"] - y1))
            if dd < d / 2 + 0.3:
                bad.append(f"{p['ref']}.{p['pad']} boss over {q['ref']} ({q['h']} mm)")
    out["top_boss_clear"] = dict(ok=not bad, hits=bad)
    bad = []
    for x, y, dia, zc in pl["fingers"]:
        for q in pl["parts_b"]:
            if q["h"] <= zc + 0.01 and zc > 0:
                continue
            if zc > 0 and q["ref"] in pl["finger_parts"]:
                continue
            x0, x1, y0, y1 = q["bbox"]
            dd = math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1))
            if dd < dia / 2 and q["h"] > zc:
                bad.append(f"finger ({x:.1f}, {y:.1f}) on {q['ref']}")
    out["fingers_clear"] = dict(ok=not bad, hits=bad)
    out["plate_above_parts"] = dict(ok=zp > BP.BOARD_T + max([q["h"] for q in pl["parts_b"]] + [0]), z_press=zp)
    if pl["jig"]["magnet"]:
        u = pl["magnet_xy"]
        near = [f for f in pl["fingers"] if math.hypot(f[0] - u[0], f[1] - u[1]) < SPINDLE_D / 2 + f[2] / 2 + 1.0]
        out["spindle_clear"] = dict(ok=not near, fingers=near)
        out["magnet_gap"] = dict(ok=True, gap_mm=MAGNET_GAP, z_magnet_face=round(BP.BOARD_T + pl["magnet_h"] + MAGNET_GAP, 2))
    # every probe compressed to its working stroke, never past full stroke, in the closed position
    out["stroke"] = dict(ok=G + STROKE_W == H_FREE and STROKE_W < min(c["stroke_max"] for c in PROBES.values()),
                         nest_mm=G, working=STROKE_W, free_height=H_FREE)
    return out


# ------------------------------------------------------------------------------------------------ station and costs
# Wire colours by role, and the interface board channel of every probe (ST-934, see the README).
def wiring(p, n_mux):
    role, net = p["role"], p["net"]
    if "cell simulator" in role or "cell stack -" in role:
        col, ch = {"BP": ("red", "supply CH1+ (top cell)"), "MID": ("brown", "supply CH1- / CH2+ (series point)")}.get(
            net, ("black", "supply CH2- (bottom cell)"))
    elif net in ("PACKP", "PACKN"):
        col, ch = ("red" if net == "PACKP" else "black"), "relay K2 (wake pulse 7.4 V / 10 ohm load)"
    elif net == "ENC_PWM":
        col, ch = "violet", "Pico PWM input"
    elif net == "CAL_EN":
        col, ch = "violet", "Pico GPIO (held low)"
    elif p["cls"] == "power" or "VBAT_IN" in role:
        col, ch = ("red" if "GND" not in net and "PACKN" not in net else "black"), "supply"
    elif net in ("GND", "") and "GND" in role:
        col, ch = "black", "ground"
    elif "BOOTSEL" in net:
        col, ch = "grey", "relay K1 (to GND)"
    elif net in ("RP_SWDIO", "RP_SWCLK", "RP_RUN"):
        col, ch = "yellow" if "SWCLK" in net else "green", "Debug Probe"
    elif net.startswith("ESP_") or net == "LINK_RX":
        col, ch = "blue", "USB-UART" if net != "LINK_RX" else "Debug Probe UART"
    elif net.startswith("SMB") or "SMB" in role:
        col, ch = "white", "Pico SMBus (I2C1)"
    elif net.startswith("ENC_") or net == "CAL_EN":
        col, ch = "violet", "Pico SPI"
    else:
        col, ch = "orange", f"mux {n_mux[0]}"
        n_mux[0] += 1
    return col, ch


from st934_cost import estimate as _st934_estimate  # noqa: E402
_ST934 = _st934_estimate()

def frame_rows(Z):
    """ST-930 parts list with prices (read 7 Dec 2026 unless 'est'). JLCCNC prices are estimates until the instant
    quote: its quote page gives a price only after upload and sign-in (https://jlccnc.com/cnc-machining-quote)."""
    pl = Z["post_len"]
    return [
        ("Destaco 603-M straight-line toggle clamp, 31.8 mm stroke, 2,670 N (Partao, in stock)", 1,
         PRICES["Destaco 603-M straight-line toggle clamp"][0], "page", PRICES["Destaco 603-M straight-line toggle clamp"][3]),
        ("Linear ball bushing LMF12UU, round flange (DHM 04050403)", 2, PRICES["LMF12UU flanged linear bushing"][0], "page",
         PRICES["LMF12UU flanged linear bushing"][3]),
        (f"Guide post 12 h6 x {pl:.0f}, hardened and ground, M6 both ends (cncshop.at, cut to length)", 2, 12.0, "est",
         "https://www.cncshop.at/Linearwelle-Praezisionswelle-O-12-mm-gehaertet-millimetergenauer-Zuschnitt"),
        ("ST-930-1 base, -2 platen, -3 bridge, -8 upright: 6061 plates, JLCCNC", 1, 165.0 * USD_EUR, "est",
         "JLCCNC instant quote to confirm (upload the STEP files)"),
        ("ST-930-4/-5 pillars (4), -6 stop sleeves (2), -7 coupling: 6061 turned, JLCCNC", 1, 56.0 * USD_EUR, "est",
         "JLCCNC instant quote to confirm"),
        ("Hex standoffs M4 female-female 30 mm (4) and 25 mm (4), brass; shims 0.1 mm", 1, 8.0, "est", ""),
        ("Screws ISO 10642 / 4762 M4-M6, dowels ISO 8734 6 m6 x 8 (6) and x 20 (2), M8 stud DIN 976-1 (length in the frame check) with three M8 nuts ISO 4032, PU 90A washer, 4 rubber feet M6",
         1, 15.0, "est", ""),
    ]


STATION = [
    ("ST-934 rev A jig interface board, JLCPCB assembled: two boards (one spare), parts, fees and shipping (st934_cost.py)", 1,
     _ST934["order_eur"], "BOM", "LCSC prices + JLCPCB assembly fees, read 7 Dec 2026"),
    ("Raspberry Pi Pico 2 H SC1632 (plugs into ST-934's sockets)", 1, None, "page", "Raspberry Pi Pico 2 H SC1632"),
    ("Raspberry Pi Debug Probe SC0889 (SWD to the RP2354A)", 1, None, "page", "Raspberry Pi Debug Probe SC0889"),
    ("Pololu 1317 CP2102N USB-UART with DTR + RTS (ESP32 auto-boot)", 1, None, "page", "Pololu 1317 CP2102N USB-UART (DTR + RTS)"),
    ("Korad KA3305P two-channel programmable supply, USB (board power; in series = the ST-602 cell simulator)", 1, None, "page",
     "Korad KA3305P two-channel programmable supply"),
]
SPARES = 0.2                     # 20 % spare probes (they wear: INGUN rates them for a number of cycles, swap at the first bad contact)


def costs(plans, Z):
    rows = []
    for pl in plans:
        jid = pl["jig"]["id"]
        cnt = {}
        for p in pl["probes"]:
            c = PROBES[p["cls"]]
            cnt[c["probe"]] = cnt.get(c["probe"], 0) + 1
            cnt[c["receptacle"]] = cnt.get(c["receptacle"], 0) + 1
        for item, n in sorted(cnt.items()):
            q = math.ceil(n * (1 + SPARES)) if "GKS" in item else n
            eur, brk, shop, url, src = PRICES[item]
            rows.append(dict(jig=jid, item=item, qty=q, eur_each=eur, eur=round(eur * q, 2), basis=f"{src}, {shop}, {brk}+ break", url=url))
        plate_usd = {"-1": 35.0, "-2": 45.0, "-3": 40.0, "-4": 15.0}
        for suffix, usd in plate_usd.items():
            if suffix == "-4" and not pl["jig"]["magnet"]:
                continue
            rows.append(dict(jig=jid, item=f"{jid}{suffix} POM-C plate (JLCCNC)" if suffix != "-4" else f"{jid}-4 spindle, 304 (JLCCNC turned)",
                             qty=1, eur_each=round(usd * USD_EUR, 2), eur=round(usd * USD_EUR, 2), basis="est (JLCCNC instant quote to confirm)", url=""))
        rows.append(dict(jig=jid, item="Tooling pins ISO 8734 3 m6 x 10, PU pads, hook-up wire, connector to ST-934", qty=1, eur_each=10.0,
                         eur=10.0, basis="est", url=""))
    for item, q, eur, basis, src in frame_rows(Z):
        rows.append(dict(jig="ST-930", item=item, qty=q, eur_each=round(eur, 2), eur=round(eur * q, 2), basis=basis, url=src if src.startswith("http") else ""))
    for item, q, eur, basis, key in STATION:
        if eur is None:
            eur, brk, shop, url, src = PRICES[key]
            basis, src_url = f"page, {shop}", url
        else:
            src_url = ""
        rows.append(dict(jig="station", item=item, qty=q, eur_each=round(eur, 2), eur=round(eur * q, 2), basis=basis, url=src_url))
    return rows


def probe_map(pl, path):
    sys.path.insert(0, os.path.join(ROOT, "tools", "style"))
    import turned as T  # Canopus "Turned" look (D118)
    plt = T.mpl()
    from matplotlib.patches import Rectangle, Circle
    D = T.DAY
    b = pl["board"]
    fig, ax = plt.subplots(figsize=(8.0, 8.0 * (b["h"] + 14) / (b["w"] + 14)))
    if b["round_d"]:
        ax.add_patch(Circle((0, 0), b["round_d"] / 2, fill=False, lw=1.5, color=D["gunmetal"]))
    else:
        ax.add_patch(Rectangle((-b["w"] / 2, -b["h"] / 2), b["w"], b["h"], fill=False, lw=1.5, color=D["gunmetal"]))
    for q in pl["parts_f"]:
        x0, x1, y0, y1 = q["bbox"]
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=True, alpha=0.35, color=D["titanium"], lw=0))
    for q in pl["parts_b"]:
        x0, x1, y0, y1 = q["bbox"]
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ls="--", lw=0.5, color=D["muted"]))
    for x, y, dia, zc in pl["islands"]:
        ax.add_patch(Circle((x, y), dia / 2, color=D["ok"], alpha=0.45))
    for x, y, dia, zc in pl["fingers"]:
        ax.add_patch(Circle((x, y), dia / 2, fill=False, color=D["warn"], lw=1.4, ls="-" if zc == 0 else ":"))
    col = {"std": D["bad"], "power": D["accent"], "fine": "#D9822B"}
    for p in pl["probes"]:
        mk = "o" if p["side"] == "bot" else "s"
        ax.plot(p["x"], p["y"], mk, ms=5 if p["cls"] != "fine" else 3.5, color=col[p["cls"]], mfc=col[p["cls"]] if p["side"] == "bot" else "white")
        if not (p["ref"] in ("J5", "J6") and p["pad"] != "1"):
            ax.annotate(f"{p['ref']}" if p["ref"] in ("J5", "J6") else f"{p['ref']}.{p['pad']}" if p["ref"].startswith("J") else p["ref"],
                        (p["x"], p["y"]), xytext=(3, 3), textcoords="offset points", fontsize=6.5)
    for ref, (hx, hy) in pl["holes"].items():
        ax.add_patch(Circle((hx, hy), 1.6, fill=False, color=D["ink"], lw=0.8))
        if pl["jig"]["locate"] and ref in pl["jig"]["locate"]:
            ax.add_patch(Circle((hx, hy), 1.5, color=D["ink"]))
    ax.set_xlim(-b["w"] / 2 - 7, b["w"] / 2 + 7)
    ax.set_ylim(b["h"] / 2 + 7, -b["h"] / 2 - 7)        # KiCad y down: the map reads like the board file, seen from the back
    ax.set_aspect("equal")
    ax.set_xlabel("x, mm (jig frame, board centre)")
    ax.set_title(f"{pl['jig']['id']} probe map, {pl['jig']['board']}: seen from above, board face-down", fontsize=10, fontweight=600)
    fig.text(0.5, 0.005, "red = 2.54 mm class, orange = 1.27 mm class, purple = power probe; dot = from below, open square = "
             "from above\ngreen disc = nest island; bronze ring = pressure finger (dotted: on a part body); grey = front-side "
             "part; dashed = back-side part; filled black = tooling pin", ha="center", va="bottom", fontsize=6.5, color=D["muted"])
    ax.grid(True)
    ax.spines[["top", "right"]].set_visible(True)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(path, dpi=160)
    plt.close(fig)


def stack_image(pl, defs, path):
    """Exploded view: probe plate, nest, the board (as its outline slab), pressure plate lifted."""
    from build123d import Pos
    from stcad.render import tess, render
    lift = {"-1": 12.0, "-2": 0.0, "-3": 45.0, "-4": 70.0}
    items = []
    for pd in defs:
        v, t = tess(Pos(0, 0, lift[pd.pid[-2:]]) * pd.get(), 0.2, 0.4)
        items.append((v, t, tuple(min(1.0, c * 1.2 + 0.1) for c in pd.color), 0))
    v, t = tess(Pos(0, 0, 26.0) * _outline_cut(pl, 0.0, 0.0, BP.BOARD_T), 0.2, 0.4)
    items.append((v, t, (0.15, 0.45, 0.25), 0))
    im, _ = render(items, -50, 22, 760, 620, ssaa=2, margin=0.04)
    im.save(path)


def frame_image(fdefs, Z, pl, jdefs, path):
    """ST-930 with the ST-931 insert set, open (platen up by the stroke), board on its pins."""
    from build123d import Pos
    from stcad.render import tess, render
    S = Z["stroke"]
    items = []
    moving = ("ST-930-2", "ST-930-5", "ST-930-7")
    for pd in fdefs:
        for sh in frame_place(pd.pid, pd.get(), Z):
            dz = S if pd.pid in moving else 0.0
            v, t = tess(Pos(0, 0, dz) * sh, 0.3, 0.5)
            items.append((v, t, tuple(min(1.0, c * 1.1 + 0.05) for c in pd.color), 0))
    for pd in jdefs:
        dz = S if pd.pid.endswith("-3") else 0.0
        if pd.pid.endswith("-4"):
            continue
        v, t = tess(Pos(0, 0, dz) * pd.get(), 0.3, 0.5)
        items.append((v, t, tuple(min(1.0, c * 1.2 + 0.1) for c in pd.color), 0))
    v, t = tess(_outline_cut(pl, 0.0, 0.0, BP.BOARD_T), 0.2, 0.4)
    items.append((v, t, (0.15, 0.45, 0.25), 0))
    import board_jigs_frame as F
    for sh, col in F.bought_solids(Z, SCREWS, DOWELS):
        v, t = tess(sh, 0.3, 0.5)
        items.append((v, t, col, 0))
    im, _ = render(items, -35, 18, 900, 1000, ssaa=2, margin=0.04)
    im.save(path)


def main():
    check_only = "--check" in sys.argv
    load_probe_data()
    plans = [plan(j) for j in JIGS]
    report = {}
    failed = []
    for pl in plans:
        jid = pl["jig"]["id"]
        sc = stack_checks(pl)
        allc = {k: v for k, v in pl["checks"].items() if isinstance(v, dict)}
        allc.update(sc)
        bad = [k for k, v in allc.items() if not v["ok"]]
        failed += [f"{jid}:{k}" for k in bad]
        report[jid] = dict(name=pl["jig"]["name"], board=pl["board"], probes=len(pl["probes"]),
                           bottom=sum(p["side"] == "bot" for p in pl["probes"]), top=sum(p["side"] == "top" for p in pl["probes"]),
                           islands=len(pl["islands"]), fingers=len(pl["fingers"]), fingers_on_parts=pl["finger_parts"],
                           pockets=[q["ref"] for q in pl["pockets"]], z_pressure_plate=z_press(pl), checks=allc,
                           unknown_heights=pl["checks"]["unknown_heights"])
        print(f"{jid}: {len(pl['probes'])} probes, {len(pl['islands'])} islands, {len(pl['fingers'])} fingers; "
              f"checks {'ok' if not bad else 'FAILED ' + ', '.join(bad)}")
    import board_jigs_frame as F
    fdefs, FZ = frame_defs(plans)
    fchk = F.checks(FZ, plans, PROBES, H_FREE, STROKE_W, BP.BOARD_T, z_press, t_press, Z_PP_TOP, SCREWS, DOWELS)
    bad = [k for k, v in fchk.items() if not v["ok"]]
    failed += [f"ST-930:{k}" for k in bad]
    report["ST-930"] = dict(name="Press frame", z=FZ, clamp=F.CLAMP, checks=fchk)
    print(f"ST-930: stroke {FZ['stroke']} mm, posts {FZ['post_len']} mm, sleeves {FZ['sleeve_len']} mm; loading gaps "
          + ", ".join(f"{r['jig']} {r['gap_mm']}" for r in fchk["loading_gap"]["jigs"])
          + f"; tails least {fchk['receptacle_tails']['least_mm']} mm; checks {'ok' if not bad else 'FAILED ' + ', '.join(bad)}")
    if failed:
        print("FAILED:", failed)
        sys.exit(1)
    if check_only:
        return
    from build123d import export_step
    from stcad import drawings as D
    for sub in ("step", "drawings", "iso", "maps"):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    defs = fdefs + [pd for pl in plans for pd in plate_defs(pl)]
    parts_rows = []
    for i, pd in enumerate(defs, 1):
        P.PART_REV[pd.pid] = REV
        shape = pd.get()
        pd.mass_kg = shape.volume / 1e6 * P.MAT[pd.material]["rho"]
        export_step(shape, os.path.join(OUT, "step", f"{pd.pid}.step"))
        iso = D.iso_image(pd, os.path.join(OUT, "iso", f"{pd.pid}.png"), el=-28 if pd.pid.endswith("-3") else 28)
        fn_pdf, _ = D.draw_part(pd, os.path.join(OUT, "drawings"), i, len(defs), iso)
        dst = os.path.join(OUT, "drawings", f"{pd.pid}.pdf")
        if os.path.abspath(fn_pdf) != dst:
            shutil.move(fn_pdf, dst)
        bb = shape.bounding_box()
        parts_rows.append(dict(id=pd.pid, name=pd.name, material=P.MAT[pd.material]["label"],
                               size_mm=f"{bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}", mass_kg=round(pd.mass_kg, 3),
                               features=len(pd.features)))
        print(f"  {pd.pid:<9} {pd.name:<36} {parts_rows[-1]['size_mm']:>22} {pd.mass_kg:.3f} kg")
    # probe reach, read from the plate solids: every probe axis is open through its plates (probe plate and nest from
    # below; pressure plate and boss from above), and the free tip stands proud of the plate face by exactly the stroke
    from build123d import Vector
    reach = {}
    for pl in plans:
        jid = pl["jig"]["id"]
        shp = {pd.pid[-2:]: pd.get() for pd in defs if pd.pid.startswith(jid)}
        bad = []
        zp = z_press(pl)
        for p in pl["probes"]:
            if p["side"] == "bot":
                pts = [("-2", -G - T_PROBE_PLATE / 2), ("-1", -G / 2)]
            else:
                pts = [("-3", BP.BOARD_T + G + 2.0), ("-3", zp + t_press(pl) - 1.0)]
            for k, zz in pts:
                if shp[k].is_inside(Vector(p["x"], p["y"], zz)):
                    bad.append(f"{p['ref']}.{p['pad']} blocked in {jid}{k} at Z {zz:.1f}")
        reach[jid] = dict(ok=not bad, probes=len(pl["probes"]), blocked=bad)
    report["ST-930"]["checks"]["probe_reach"] = dict(ok=all(v["ok"] for v in reach.values()), jigs=reach)
    print("probe reach from the plate solids:", {k: ("ok" if v["ok"] else v["blocked"]) for k, v in reach.items()})
    if not all(v["ok"] for v in reach.values()):
        sys.exit("probe reach FAILED")
    frame_image([pd for pd in defs if pd.pid.startswith("ST-930")], FZ, plans[0],
                [pd for pd in defs if pd.pid.startswith("ST-931")], os.path.join(OUT, "iso", "ST-930-assembly.png"))
    for pl in plans:
        stack_image(pl, [pd for pd in defs if pd.pid.startswith(pl["jig"]["id"])], os.path.join(OUT, "iso", f"{pl['jig']['id']}-stack.png"))
    for pl in plans:
        jid = pl["jig"]["id"]
        probe_map(pl, os.path.join(OUT, "maps", f"{jid}.png"))
        n_mux = [0]
        with open(os.path.join(OUT, f"probes-{jid}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["no", "ref", "pad", "net", "role", "side", "x_mm", "y_mm", "class", "probe", "receptacle", "wire", "channel"])
            for k, p in enumerate(pl["probes"], 1):
                c = PROBES[p["cls"]]
                col, ch = wiring(p, n_mux)
                w.writerow([k, p["ref"], p["pad"], p["net"], p["role"], "bottom" if p["side"] == "bot" else "top",
                            f"{p['x']:.3f}", f"{p['y']:.3f}", p["cls"], c["probe"], c["receptacle"], col, ch])
        report[jid]["mux_channels"] = n_mux[0]
    rows = costs(plans, FZ)
    with open(os.path.join(OUT, "board-jigs-cost.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["jig", "item", "qty", "eur_each", "eur", "basis", "url"])
        w.writeheader()
        w.writerows(rows)
    total = round(sum(r["eur"] for r in rows), 2)
    by = {}
    for r in rows:
        by[r["jig"]] = round(by.get(r["jig"], 0) + r["eur"], 2)
    summary = dict(date=REV[1], rev=REV[0], total_eur=total, by_jig=by, usd_eur=USD_EUR, parts=parts_rows, jigs=report,
                   probe_classes=PROBES, stack=dict(H_free=H_FREE, working_stroke=STROKE_W, nest=G, recess=RECESS, lip=LIP),
                   replaces="USD 3,000 estimate (spec 9.2, cost model until 7 Dec 2026)")
    json.dump(summary, open(os.path.join(OUT, "board-jigs.json"), "w"), indent=1, default=str)
    print(f"board jigs: {len(defs)} parts; total EUR {total:,.2f} excl. VAT; by jig {by}")


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))
    from stcad import params as P  # noqa: E402
    main()
