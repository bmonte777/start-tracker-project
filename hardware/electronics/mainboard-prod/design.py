"""ST-501 mainboard, production revision B (D105): the P0/P1 board with sealed IP67 USB-C sockets.

What changes against ../mainboard (rev A, P0 and P1, D49):
- J3 and J4: GCT USB4725-03-C (24 pins at 0.50 pitch, IP67 with the gasket USBTJ-04) instead of the GT-USB-7051A.
  Same shell slot and peg positions; the eight SuperSpeed pins (A2, A3, A10, A11, B2, B3, B10, B11) are soldered and
  left open. Footprint: tools/stfp.py (_gct_usb4725), from GCT's drawing.
- The tracks at both sockets are redrawn for the new pin positions (HAND_TRACKS / HAND_VIAS below): the pins now sit
  0.50 mm apart, too close for the vias in the data pads of rev A, so every data pin runs out of the pin field to a via
  just beyond it (row A north, row B south) and the two rows are joined under the socket as before (D+ on the inner
  face, D- on inner layer 2).
- The socket body is 1.5 mm wider than rev A's. Six small parts beside the sockets are placed again by the normal
  placement rules (D4, R21, TP12, TP15, TP20, TP21); every other part keeps its rev A position exactly
  (p0-positions.json, read from ../mainboard/st-501.kicad_pcb on 6 Dec 2026), so the rev A routing stays valid.
- Routing: rev A's routes file with the corrections in route_fixes.py (stage "usb4725": the segments that met the old
  pins taken out, the connections of the moved parts laid again).

Everything else, schematic included, comes from ../mainboard/design.py, read and run here with three text changes
(board name, revision, the socket's catalogue entry). P0 and P1 are built from ../mainboard; this folder is for P2 and
production only.
"""
import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_P0 = os.path.join(_HERE, "..", "mainboard", "design.py")
_SRC = open(_P0, encoding="utf-8").read()
for _a, _b in (('Design("st-501", "ST-501 mainboard", rev="A"', 'Design("st-501-prod", "ST-501 mainboard, production", rev="B"'),
               ('cat.fields("P", "USBC")', 'cat.fields("P", "USBC_SEALED")')):
    assert _a in _SRC, _a
    _SRC = _SRC.replace(_a, _b)
__file__ = os.path.join(_HERE, "design.py")
exec(compile(_SRC, _P0, "exec"))                     # noqa: S102  (defines build, layout, FIXED, HAND_TRACKS, ...)

# ----------------------------------------------------------------------------------------------------------------------
# Placement: rev A's positions, except the parts the wider socket body pushes out
# ----------------------------------------------------------------------------------------------------------------------
# Where they go. D4 (ESD diode on CC1 of port A) 1.3 mm north-east, onto the CC1 via it already used (the spot was
# searched for on the board: courtyard free, both pads clear of other nets); R21 (pull-up) 0.2 mm north, just clear of the new
# socket courtyard; the four test points to the nearest free spot beside copper of their own net (searched on the rev A
# copper): TP12 (VBUS_A) on the inner face over the VBUS_A via north-west of port A, TP15 (PDA_LDO3V3) north of the
# port A controller, TP20 / TP21 (port B controller's private I2C) north of port B.
MOVED = {"D4": (-17.75, -13.35, 90, "F"), "R21": (-31.75, -11.25, 90, "F"), "TP12": (-30.0, -11.35, 0, "B"),
         "TP15": (-29.05, -6.25, 0, "F"), "TP20": (-44.3, -9.45, 0, "F"), "TP21": (-43.6, -2.6, 0, "F")}
P0_POS = json.load(open(os.path.join(_HERE, "p0-positions.json")))
_layout_p0 = layout


def layout(pcb):                                     # noqa: F811
    sense = {r_ for (r_, _p), n_ in pcb.netmap.items() if r_.startswith("R") and n_.endswith(("_BRA", "_BRB"))}
    for ref, (x, y, rot, side) in P0_POS.items():
        if ref in FIXED or ref in MOVED or ref in sense or ref not in pcb.comps:
            continue
        # rev A footprints on the inner face were placed with rot r and show 180 + r; turn the stored angle back
        r_ = (rot - 180) % 360 if side == "B" else rot % 360
        FIXED[ref] = (x, y, round(r_, 1), side)
    FIXED.update(MOVED)
    return _layout_p0(pcb)


# ----------------------------------------------------------------------------------------------------------------------
# Tracks at the sockets. Socket centres: J3 (-25, -15.35), J4 (-38, -15.35). Pins (x from the centre): row A at y +0.85
# (pads -14.95 ... -14.05 on the board), A4/A9 VBUS -1.25/+1.25, A5 CC1 -0.75, A6 D+ -0.25, A7 D- +0.25, A8 SBU1 +0.75;
# row B at y -0.85 (pads -16.65 ... -15.75), B9/B4 VBUS -1.25/+1.25, B8 SBU2 -0.75, B7 D- -0.25, B6 D+ +0.25,
# B5 CC2 +0.75. Shell slots +-2.40 / +-2.15 (pads 1.35 x 1.10), pegs +-3.75.
# ----------------------------------------------------------------------------------------------------------------------
def _old_socket_item(pts):
    """True for the rev A hand-laid tracks and vias at the two sockets (the ones redrawn below)."""
    if any(isinstance(p_[0], str) and p_[0] in ("J3", "J4") for p_ in pts):
        return True
    if any(isinstance(p_[0], str) for p_ in pts):
        return False
    return all(any(xc - 3.0 <= p_[0] <= xc + 3.0 and -18.0 <= p_[1] <= -12.7 for xc in (-25.0, -38.0)) for p_ in pts)


HAND_TRACKS[:] = [t_ for t_ in HAND_TRACKS if not (t_[0][:2] in ("A_", "B_", "VB") and _old_socket_item(t_[1]))]
HAND_VIAS[:] = [v_ for v_ in HAND_VIAS if not (v_[0][:2] in ("A_", "B_") and _old_socket_item([v_[1]]))]


def _socket(j_, xc, p_):
    """Hand tracks and vias of one socket. p_ is the net prefix (A or B)."""
    vb = "VBUS_" + p_
    v_dp_n, v_dn_n = (xc - 0.25, -13.5), (xc + 0.40, -12.75)        # vias north of row A: D+ and D-
    v_dp_s, v_dn_s = (xc + 0.25, -17.45), (xc - 0.45, -17.05)       # vias south of row B (holes 0.5 mm apart)
    tr = [
        # VBUS: row A pins straight up past the shell slots into the copper pads above the socket; row B joins row A
        # through the gap between the rows
        (vb, [(j_, "A4"), (xc - 1.25, -12.75), (xc - 1.57, -12.43), (xc - 1.57, -12.0)], 0.3, "F"),
        (vb, [(j_, "A9"), (xc + 1.25, -12.75), (xc + 1.53, -12.47), (xc + 1.53, -12.0)], 0.3, "F"),
        (vb, [(j_, "B9"), (j_, "A4")], 0.3, "F"), (vb, [(j_, "B4"), (j_, "A9")], 0.3, "F"),
        # D+ : A6 up to its via, B6 down to its via, joined on the inner face under the socket
        (p_ + "_DP", [(j_, "A6"), (xc - 0.25, -13.5)], 0.15, "F"),
        (p_ + "_DP", [(j_, "B6"), v_dp_s], 0.15, "F"),
        (p_ + "_DP", [v_dp_n, (xc + 0.25, -14.0), v_dp_s], 0.15, "B"),
        # D- : A7 up to its via, B7 down to its via, joined on inner layer 2 under the socket
        (p_ + "_DN", [(j_, "A7"), (xc + 0.25, -13.0), (xc + 0.40, -12.85), v_dn_n], 0.15, "F"),
        (p_ + "_DN", [(j_, "B7"), (xc - 0.25, -16.85), v_dn_s], 0.15, "F"),
        (p_ + "_DN", [v_dn_n, (xc + 0.40, -15.6), (xc - 0.45, -16.45), v_dn_s], 0.15, "In2"),
    ]
    vias = [(p_ + "_DP", v_dp_n), (p_ + "_DP", v_dp_s), (p_ + "_DN", v_dn_n), (p_ + "_DN", v_dn_s)]
    return tr, vias


for _j, _xc, _p in (("J3", -25.0, "A"), ("J4", -38.0, "B")):
    _t, _v = _socket(_j, _xc, _p)
    HAND_TRACKS += _t
    HAND_VIAS += _v
HAND_TRACKS += [
    # port A: D+ on to rev A's routed track at (-24.62, -17.4); CC1 up between the VBUS pads and east to its via (as rev A)
    ("A_DP", [(-24.75, -17.45), (-24.6, -17.4)], 0.15, "B"), ("A_DN", [(-25.45, -17.05), (-25.4, -17.0)], 0.15, "F"),
    # port A, CC2: B5 down and east to rev A's via beside the lower right shell slot
    ("A_CC2", [("J3", "B5"), (-24.25, -17.5), (-23.83, -17.92), (-23.83, -17.95)], 0.15, "F"),
    ("A_CC1", [("J3", "A5"), (-25.75, -11.05), (-25.45, -10.75), (-23.7, -10.75), (-23.3, -10.35), (-23.3, -9.85)], 0.15, "F"),
    # port B: D+ from rev A's routed track coming down on the inner face, D- to its routed track going down; CC1 up to
    # its routed track, CC2 from its via to its routed track on the inner face; VBUS down to the TVS diode D6
    ("B_DP", [(-38.4, -13.3), (-38.25, -13.45), (-38.25, -13.5)], 0.15, "B"), ("B_DP", [(-37.75, -17.45), (-37.6, -17.4)], 0.15, "B"),
    ("B_DN", [(-38.45, -17.05), (-38.4, -17.1), (-38.4, -17.95)], 0.15, "B"),
    ("B_CC1", [("J4", "A5"), (-38.75, -11.45), (-39.1, -11.1)], 0.15, "F"),
    # port B, CC2: a via just south-east of B5, clear of the D+ track that crosses below on the inner face
    ("B_CC2", [("J4", "B5"), (-37.25, -16.95), (-36.95, -17.25), (-36.8, -17.25)], 0.15, "F"),
    ("B_CC2", [(-36.8, -17.25), (-36.55, -17.0), (-36.55, -16.65)], 0.15, "B"),
    ("VBUS_B", [("J4", "B9"), (-39.25, -18.75), (-39.55, -19.05)], 0.3, "F"),
]
HAND_VIAS += [("A_CC2", (-23.83, -17.95)), ("B_CC2", (-36.8, -17.25))]

# ----------------------------------------------------------------------------------------------------------------------
# Copper areas: the 3.3 V converter's switch-node area and the system-rail area round it overlap with the same priority,
# and KiCad's fill result then depends on the order of the two zones in the file (rev A happened to give the system rail
# the overlap; here the switch node took it and left a 0.09 mm2 island). The switch node goes one step lower, so the
# system rail always takes the overlap, as on rev A.
# ----------------------------------------------------------------------------------------------------------------------
_finish_p0 = finish


def finish(pcb):                                     # noqa: F811
    _finish_p0(pcb)
    for z in pcb.board.Zones():
        if z.GetNetname() == "SW_3V3" and z.GetAssignedPriority() == 5:
            z.SetAssignedPriority(4)
