"""Project footprint library ST.pretty (footprints KiCad 9 does not ship). Run: python3 stfp.py"""
import os

from kisx import Q, dump, parse

KICAD_FP = os.environ.get("KICAD_FOOTPRINT_DIR", "/usr/share/kicad/footprints")


def derived(lib, name, new_name, courtyard, note, model=None):
    """Copy a KiCad library footprint. courtyard (x0, y0, x1, y1; Y down) replaces the library's; model replaces its 3D model."""
    path = os.path.join(KICAD_FP, lib + ".pretty", name + ".kicad_mod")
    if not os.path.exists(path):
        return None
    root = parse(open(path, encoding="utf-8").read())
    out = []
    for item in root:
        if courtyard and isinstance(item, list) and item and item[0].startswith("fp_") and any(
                isinstance(z, list) and z[0] == "layer" and z[1] == "F.CrtYd" for z in item):
            continue
        if model and isinstance(item, list) and item and item[0] == "model":
            continue
        out.append(item)
    out[1] = Q(new_name)
    if courtyard:
        x0, y0, x1, y1 = courtyard
        k = max(i for i, it in enumerate(out) if isinstance(it, list) and it[0] == "property") + 1
        out.insert(k, ["fp_rect", ["start", x0, y0], ["end", x1, y1], ["stroke", ["width", 0.05], ["type", "solid"]], ["fill", "no"],
                       ["layer", Q("F.CrtYd")]])
    if model:
        k = max(i for i, it in enumerate(out) if isinstance(it, list)) + 0
        out.insert(k, ["model", Q(model), ["offset", ["xyz", 0, 0, 0]], ["scale", ["xyz", 1, 1, 1]], ["rotate", ["xyz", 0, 0, 0]]])
    for it in out:
        if isinstance(it, list) and it[0] == "descr":
            it[1] = Q(str(it[1]) + " -- " + note)
    return new_name, dump(out) + "\n"


def _prop(key, val, y, layer, hide=False):
    p = ["property", Q(key), Q(val), ["at", 0, y, 0], ["layer", Q(layer)]]
    if hide:
        p.append(["hide", "yes"])
    p.append(["effects", ["font", ["size", 0.8, 0.8], ["thickness", 0.12]]])
    return p


def footprint(name, descr, pads, courtyard, fab=None, silk=(), smd=True, model=None):
    """pads: (num, x, y, w, h, kind) with kind 'smd' or 'smd_nopaste'; coordinates in mm, Y down (KiCad)."""
    circle = None
    if courtyard[0] == "circle":
        circle = courtyard[1]
        courtyard = (-circle, -circle, circle, circle)
    x0, y0, x1, y1 = courtyard
    fp = ["footprint", Q(name), ["version", 20241229], ["generator", Q("st_stfp")], ["generator_version", Q("9.0")], ["layer", Q("F.Cu")],
          ["descr", Q(descr)], _prop("Reference", "REF**", y0 - 0.9, "F.SilkS"), _prop("Value", name, y1 + 0.9, "F.Fab"),
          _prop("Datasheet", "", 0, "F.Fab", True), _prop("Description", descr, 0, "F.Fab", True), ["attr", "smd"] if smd else ["attr", "exclude_from_pos_files", "exclude_from_bom"],
          (["fp_circle", ["center", 0, 0], ["end", circle, 0], ["stroke", ["width", 0.05], ["type", "solid"]], ["fill", "no"], ["layer", Q("F.CrtYd")]]
           if circle else
           ["fp_rect", ["start", x0, y0], ["end", x1, y1], ["stroke", ["width", 0.05], ["type", "solid"]], ["fill", "no"], ["layer", Q("F.CrtYd")]])]
    if fab:
        fp.append(["fp_rect", ["start", fab[0], fab[1]], ["end", fab[2], fab[3]], ["stroke", ["width", 0.1], ["type", "solid"]], ["fill", "no"],
                   ["layer", Q("F.Fab")]])
    for (a, b, c, d) in silk:
        fp.append(["fp_line", ["start", a, b], ["end", c, d], ["stroke", ["width", 0.12], ["type", "solid"]], ["layer", Q("F.SilkS")]])
    for (num, x, y, w, h, kind) in pads:
        if kind == "npth":
            fp.append(["pad", Q(""), "np_thru_hole", "circle", ["at", x, y], ["size", w, w], ["drill", w], ["layers", Q("*.Cu"), Q("*.Mask")]])
            continue
        layers = ["layers", Q("F.Cu"), Q("F.Mask")] + ([] if kind == "smd_nopaste" else [Q("F.Paste")])
        fp.append(["pad", Q(str(num)), "smd", "roundrect", ["at", x, y], ["size", w, h], layers, ["roundrect_rratio", 0.2]])
    if model:
        fp.append(["model", Q(model), ["offset", ["xyz", 0, 0, 0]], ["scale", ["xyz", 1, 1, 1]], ["rotate", ["xyz", 0, 0, 0]]])
    fp.append(["embedded_fonts", "no"])
    return name, dump(fp) + "\n"


FPS = [
    footprint("MountingHole_3.2mm_M3_ISO7380", "M3 clearance hole, not plated; courtyard is the 5.7 mm button head of an ISO 7380 screw",
              [("", 0, 0, 3.2, 3.2, "npth")], ("circle", 2.9), smd=False),
    footprint("WirePads_1x02_P2.0mm_1.5x2.4mm", "Two solder pads for the wires of a bead thermistor (hand-soldered, no paste)",
              [(1, -1.0, 0, 1.5, 2.4, "smd_nopaste"), (2, 1.0, 0, 1.5, 2.4, "smd_nopaste")], (-2.0, -1.45, 2.0, 1.45), fab=(-1.75, -1.2, 1.75, 1.2)),
    footprint("WirePads_1x02_P5.0mm_3.5x5mm", "Two solder pads for 16 AWG battery leads (hand-soldered, no paste)",
              [(1, -2.5, 0, 3.5, 5.0, "smd_nopaste"), (2, 2.5, 0, 3.5, 5.0, "smd_nopaste")], (-4.5, -2.8, 4.5, 2.8), fab=(-4.25, -2.5, 4.25, 2.5)),
]


def _rpm0026a():
    """TPS55288 land pattern (TI RPM0026A). Pad positions agree in three independent published footprints
    (greatscottgadgets/tycho, TI's Ultra Librarian export, and a third project); corner pins are two rectangles each."""
    p = [(1, -1.837, -1.488, 0.725, 0.225), (1, -1.625, -1.66, 0.4, 0.575), (2, -1.9, -1.0, 0.6, 0.25), (3, -1.837, -0.5, 0.725, 0.25),
         (4, -1.837, 0.0, 0.725, 0.25), (5, -1.837, 0.5, 0.725, 0.25), (6, -1.9, 1.0, 0.6, 0.25), (7, -1.9, 1.488, 0.6, 0.225),
         (7, -1.675, 1.663, 0.35, 0.575), (8, -1.125, 1.637, 0.25, 0.625), (9, -0.625, 1.637, 0.25, 0.625), (10, -0.125, 1.637, 0.25, 0.625),
         (11, 0.625, 1.637, 0.25, 0.625), (12, 1.125, 1.637, 0.25, 0.625), (13, 1.675, 1.663, 0.35, 0.575), (13, 1.9, 1.488, 0.6, 0.225),
         (14, 1.9, 1.0, 0.6, 0.25), (15, 1.837, 0.5, 0.725, 0.25), (16, 1.837, 0.0, 0.725, 0.25), (17, 1.837, -0.5, 0.725, 0.25),
         (18, 1.9, -1.0, 0.6, 0.25), (19, 1.625, -1.66, 0.4, 0.575), (19, 1.837, -1.488, 0.725, 0.225), (20, 1.05, -1.613, 0.25, 0.675),
         (21, 0.25, -1.65, 0.25, 0.6), (22, -0.25, -1.65, 0.25, 0.6), (23, -1.05, -1.613, 0.25, 0.675), (24, -0.625, 0.0, 0.375, 1.425),
         (25, 0.0, 0.0, 0.375, 1.425), (26, 0.625, 0.0, 0.375, 1.425)]
    return footprint("Texas_RPM0026A_VQFN-HR-26_3.5x4mm", "TI RPM0026A, VQFN-HR 26 pins, 4.0 x 3.5 mm body (TPS55288)",
                     [(n, x, y, w, h, "smd") for (n, x, y, w, h) in p], (-2.25, -2.0, 2.25, 2.0), fab=(-2.0, -1.75, 2.0, 1.75),
                     silk=((-2.1, -1.95, -2.3, -1.95), (-2.3, -1.95, -2.3, -1.75)))


FPS.append(_rpm0026a())
# Littelfuse ITV4030 three-terminal fuse: recommended pads from the product specification (drawing rev. 08/22/23, page 4):
# pad 2 (heater) 1.20 x 1.60, pads 1 and 3 (fuse ends) 2.40 x 1.55, 0.90 apart, their edge 0.35 from pad 2; origin at the body centre.
FPS.append(footprint("Fuse_Littelfuse_ITV4030", "Littelfuse ITV4030 three-terminal battery fuse, body 4.0 x 3.0 x 0.9 mm",
                     [(2, -1.97, 0, 1.20, 1.60, "smd"), (3, 0.18, -1.225, 2.40, 1.55, "smd"), (1, 0.18, 1.225, 2.40, 1.55, "smd")],
                     (-2.85, -2.25, 2.25, 2.25), fab=(-2.0, -1.5, 2.0, 1.5), silk=((-2.2, -1.7, -2.2, -1.0), (-2.2, 1.0, -2.2, 1.7))))
for _nm, _w, _h, _d in (("TabPad_5.0x5.5mm", 5.0, 5.5, "Solder pad for a nickel-strip tab (hand-soldered, no paste)"),
                        ("WirePad_3.2x4.0mm", 3.2, 4.0, "Solder pad for an 18 AWG lead (hand-soldered, no paste)"),
                        ("WirePad_1.6x2.6mm", 1.6, 2.6, "Solder pad for a 26-28 AWG lead (hand-soldered, no paste)")):
    FPS.append(footprint(_nm, _d, [(1, 0, 0, _w, _h, "smd_nopaste")], (-_w / 2 - 0.3, -_h / 2 - 0.3, _w / 2 + 0.3, _h / 2 + 0.3),
                         fab=(-_w / 2, -_h / 2, _w / 2, _h / 2)))
# Net tie for a Kelvin tap: two small pads 0.2 mm apart joined by copper, so that no track fits between them. Pad 1 lies on
# the pad it taps, pad 2 starts the sense line.
_nm, _txt = footprint("NetTie_2_Kelvin_0.3mm", "Net tie, two pads 0.3 x 0.4 mm, 0.5 mm between centres (Kelvin sense tap)",
                      [(1, -0.25, 0, 0.3, 0.4, "smd_nopaste"), (2, 0.25, 0, 0.3, 0.4, "smd_nopaste")], (-0.6, -0.4, 0.6, 0.4))
_txt = _txt.replace("(attr smd)", '(attr exclude_from_pos_files exclude_from_bom)\n\t(net_tie_pad_groups "1, 2")\n\t(fp_poly (pts (xy -0.25 -0.15) '
                    '(xy 0.25 -0.15) (xy 0.25 0.15) (xy -0.25 0.15)) (stroke (width 0) (type solid)) (fill yes) (layer "F.Cu"))', 1)
assert "net_tie_pad_groups" in _txt
_a = _b = _txt.index("(fp_rect")                                   # no courtyard: the tie sits on the pad it taps
_depth = 0
while True:
    _depth += {"(": 1, ")": -1}.get(_txt[_b], 0)
    _b += 1
    if _depth == 0:
        break
_txt = _txt[:_a] + _txt[_b:].lstrip()
_txt = _txt.replace("exclude_from_bom)", "exclude_from_bom allow_missing_courtyard)", 1)
FPS.append((_nm, _txt))
_esp = derived("RF_Module", "ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1_BodyCourtyard", (-9.3, -13.05, 9.3, 13.05),
               "courtyard reduced to the module body; the antenna keep-out zone is unchanged")
if _esp:
    FPS.append(_esp)
for _lib, _name, _model in (("Connector_JST", "JST_GH_BM15B-GHS-TBT_1x15-1MP_P1.25mm_Vertical", "JST_GH_BM15B-GHS-TBT_envelope.step"),
                            ("Connector_JST", "JST_PH_B4B-PH-SM4-TB_1x04-1MP_P2.00mm_Vertical", "JST_PH_B4B-PH-SM4-TB_envelope.step")):
    _d = derived(_lib, _name, _name + "_3D", None, "with an envelope 3D model (KiCad ships none for this part)",
                 model="${KIPRJMOD}/../lib/3d/" + _model)
    if _d:
        FPS.append(_d)


def _gct_usb4725():
    """GCT USB4725-03-C: USB-C receptacle, vertical SMT, IP67 with the silicone gasket USBTJ-04 (D105, production ST-501).
    From GCT's drawing USB4725-03-C (rev. of 15 Nov 2024, sheet 1, "Recommended PCB Layout", tolerance +-0.05 mm): 24 pads
    0.30 x 0.90 at 0.50 pitch in two rows whose outer edges are 2.60 apart (row centres +-0.85), four plated shell slots
    0.85 x 0.60 in pads 1.35 x 1.10 at +-2.40 / +-2.15, a round peg hole 0.55 at -3.75 and an oval one 0.75 x 0.55 at +3.75.
    Body outline 11.40 x 5.60; courtyard 0.25 mm beyond it. Top row A1..A12 from left to right seen from above, as the
    GT-USB-7051A footprint it replaces (same slot and peg positions)."""
    name = "USB_C_Receptacle_GCT_USB4725-03-C"
    descr = ("USB Type-C receptacle, vertical SMT, IP67 with gasket USBTJ-04, 24 pins, GCT USB4725-03-C, "
             "https://gct.co/files/drawings/usb4725.pdf")
    q = lambda s: '"' + s + '"'  # noqa: E731
    out = [f'(footprint {q(name)}', '\t(version 20241229)', '\t(generator "st_stfp")', '\t(generator_version "9.0")', '\t(layer "F.Cu")',
           f'\t(descr {q(descr)})', '\t(tags "USB C Type-C receptacle vertical IP67 USB4725")',
           '\t(property "Reference" "REF**" (at 0 -3.9 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))',
           f'\t(property "Value" {q(name)} (at 0 3.9 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
           '\t(property "Datasheet" "" (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 0.8 0.8) (thickness 0.12))))',
           f'\t(property "Description" {q(descr)} (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 0.8 0.8) (thickness 0.12))))',
           '\t(attr smd)']
    bx, by = 5.70, 2.80
    out.append(f'\t(fp_rect (start {-bx} {-by}) (end {bx} {by}) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))')
    out.append(f'\t(fp_rect (start {-bx - 0.25} {-by - 0.25}) (end {bx + 0.25} {by + 0.25}) (stroke (width 0.05) (type solid)) (fill no) '
               f'(layer "F.CrtYd"))')
    sx, sy = bx + 0.11, by + 0.11
    for a, b in (((-sx, -sy), (-sx, sy)), ((sx, -sy), (sx, sy)), ((-sx, -sy), (-3.2, -sy)), ((3.2, -sy), (sx, -sy)),
                 ((-sx, sy), (-3.2, sy)), ((3.2, sy), (sx, sy)), ((-3.3, -1.6), (-3.3, -1.1))):
        out.append(f'\t(fp_line (start {a[0]:.2f} {a[1]:.2f}) (end {b[0]:.2f} {b[1]:.2f}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
    out.append('\t(fp_text user "${REFERENCE}" (at 0 0 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))')
    out.append('\t(pad "" np_thru_hole circle (at -3.75 0) (size 0.55 0.55) (drill 0.55) (layers "F&B.Cu" "*.Mask"))')
    out.append('\t(pad "" np_thru_hole oval (at 3.75 0) (size 0.75 0.55) (drill oval 0.75 0.55) (layers "F&B.Cu" "*.Mask"))')
    for i in range(12):
        x = round(-2.75 + 0.5 * i, 2)
        for num, y in ((f"A{i + 1}", -0.85), (f"B{12 - i}", 0.85)):
            out.append(f'\t(pad "{num}" smd roundrect (at {x} {y}) (size 0.3 0.9) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.25))')
    for x in (-2.4, 2.4):
        for y in (-2.15, 2.15):
            out.append(f'\t(pad "S1" thru_hole oval (at {x} {y}) (size 1.35 1.1) (drill oval 0.85 0.6) (layers "*.Cu" "*.Mask" "F.Paste") '
                       '(remove_unused_layers no))')
    out.append(')')
    return name, "\n".join(out) + "\n"


FPS.append(_gct_usb4725())


def _hk4100f():
    """Huike HK4100F (1 form C) signal relay, through-hole, body 15.5 x 10.5 mm (datasheet page 7, tolerance +-0.3; LCSC C12072).
    Top view, pad numbers as the JLCPCB/EasyEDA footprint of C12072: 1 NO and 2 NC at the contact end, 3 and 4 the coil
    2.54 mm in, 5 and 6 the common at 12.7 mm (both commons are one contact). Rows 7.62 mm apart. The EasyEDA symbol draws the
    blade resting on pin 2, which matches the datasheet's bottom view (NC beside the coil row, blade at rest) seen from the top.
    Same hole pattern as KiCad's Relay_SPDT_HJR-4102."""
    name = "Relay_SPDT_Huike_HK4100F"
    descr = "Huike HK4100F signal relay, 1 form C, 3 A, through-hole, 15.5 x 10.5 mm, https://www.lcsc.com/product-detail/C12072.html"
    q = lambda s_: '"' + s_ + '"'  # noqa: E731
    cx, cy = 6.35, 3.81                                    # body centre relative to pad 1
    bx, by = 7.75, 5.25
    out = [f'(footprint {q(name)}', '\t(version 20241229)', '\t(generator "st_stfp")', '\t(generator_version "9.0")', '\t(layer "F.Cu")',
           f'\t(descr {q(descr)})', '\t(tags "relay SPDT HK4100F")',
           f'\t(property "Reference" "REF**" (at {cx} {cy - by - 1.2} 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
           f'\t(property "Value" {q(name)} (at {cx} {cy + by + 1.2} 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
           '\t(property "Datasheet" "" (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 1 1) (thickness 0.15))))',
           f'\t(property "Description" {q(descr)} (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 1 1) (thickness 0.15))))',
           '\t(attr through_hole)']
    out.append(f'\t(fp_rect (start {cx - bx} {cy - by}) (end {cx + bx} {cy + by}) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))')
    out.append(f'\t(fp_rect (start {cx - bx - 0.25} {cy - by - 0.25}) (end {cx + bx + 0.25} {cy + by + 0.25}) (stroke (width 0.05) (type solid)) '
               '(fill no) (layer "F.CrtYd"))')
    out.append(f'\t(fp_rect (start {cx - bx - 0.12} {cy - by - 0.12}) (end {cx + bx + 0.12} {cy + by + 0.12}) (stroke (width 0.12) (type solid)) '
               '(fill no) (layer "F.SilkS"))')
    out.append(f'\t(fp_line (start {cx - bx - 0.6} {-1.0}) (end {cx - bx - 0.6} {1.0}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
    out.append(f'\t(fp_text user "${{REFERENCE}}" (at {cx} {cy} 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))')
    for num, x, y in (("1", 0, 0), ("2", 0, 7.62), ("3", 2.54, 0), ("4", 2.54, 7.62), ("5", 12.7, 0), ("6", 12.7, 7.62)):
        shape = "rect" if num == "1" else "circle"
        out.append(f'\t(pad "{num}" thru_hole {shape} (at {x} {y}) (size 1.8 1.8) (drill 1.1) (layers "*.Cu" "*.Mask") (remove_unused_layers no))')
    out.append(')')
    return name, "\n".join(out) + "\n"


FPS.append(_hk4100f())

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "ST.pretty")
    os.makedirs(out, exist_ok=True)
    for name, text in FPS:
        with open(os.path.join(out, name + ".kicad_mod"), "w") as f:
            f.write(text)
    print("wrote", len(FPS), "footprints")

# The KiCad library's 1.0 mm test-point pad without its silkscreen ring (ST-934 TP4, whose ring met J1's outline).
# Copper, mask and courtyard are the library's.
FPS.append(("TestPoint_Pad_D1.0mm_NoSilk", """(footprint "TestPoint_Pad_D1.0mm_NoSilk"
	(version 20241229)
	(generator "st_stfp")
	(generator_version "9.0")
	(layer "F.Cu")
	(descr "SMD pad as test point, diameter 1.0 mm, no silkscreen (copy of TestPoint:TestPoint_Pad_D1.0mm)")
	(tags "test point SMD pad")
	(property "Reference" "REF**" (at 0 -1.448 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
	(property "Value" "TestPoint_Pad_D1.0mm_NoSilk" (at 0 1.55 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
	(property "Datasheet" "" (at 0 0 0) (unlocked yes) (layer "F.Fab") (hide yes) (effects (font (size 1.27 1.27) (thickness 0.15))))
	(property "Description" "" (at 0 0 0) (unlocked yes) (layer "F.Fab") (hide yes) (effects (font (size 1.27 1.27) (thickness 0.15))))
	(attr exclude_from_pos_files exclude_from_bom)
	(fp_circle (center 0 0) (end 1 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))
	(fp_text user "${REFERENCE}" (at 0 -1.45 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
	(pad "1" smd circle (at 0 0) (size 1 1) (layers "F.Cu" "F.Mask"))
	(embedded_fonts no)
)
"""))
