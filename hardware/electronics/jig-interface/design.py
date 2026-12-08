"""ST-934 jig interface board: schematic and layout as code (Phase 8, deliverable 4; D113).
Rebuild: tools/layout.py jig-interface --dump, tools/grouter.py jig-interface, tools/closer.py jig-interface, tools/layout.py jig-interface.

One board per board-test station S1. A Raspberry Pi Pico 2 H (headers fitted) plugs into two 20-way sockets and talks to
the station laptop over its own USB. Through one 40-way IDC connector (J1) the board reaches the probe plates of the
insert set in the frame ST-930 (ST-931 mainboard, ST-932 encoder board, ST-933 battery board), as specified in
hardware/production/board-jigs/README.md section 3. The station supply (Korad KA3305P) comes in on J2.

  * Two CD74HC4067 16:1 analogue multiplexers into one ADC input through a unity buffer. Mux A (channels 0-15) carries
    the sixteen analogue lines of the IDC connector, each through a 100 k / 10 k divider (x 11, 33 V full scale with
    the 3.000 V reference). Mux B (channels 16-31) reads the board's own nodes: the supply before and after the shunt,
    PACK+, MID, PACK-, +5 V, +3.3 V, ground, and on channel 31 the plate-ID resistor (no divider; pulled up to the
    reference, so the ratio does not depend on it).
  * 0.1 ohm shunt between J2 and the board under test, INA181A1 (x 20) into a second ADC input: 1.5 A full scale.
  * K1 grounds the RP2354A BOOTSEL pad (ST-931); K2 puts the supply on PACK+ (the ST-602 wake pulse); K3 loads PACK+
    with 10 ohm to PACK- (ST-933 step 6); PACK+ also goes through a divider and the second buffer into the third ADC input.
  * SPI (MT6835 on ST-932), I2C at 100 kHz (the gauge's SMBus on ST-933), a PWM input (encoder PWM) and three outputs
    (CAL_EN, AUX1, AUX2), each through a series resistor.
  * LM4040 3.000 V shunt reference on ADC_VREF (the Pico's 200 ohm from 3V3 feeds it 1.5 mA).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from schgen import Design, NC   # noqa: E402
import catalog as cat           # noqa: E402

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
PCB_ARGS = dict(layers=4, default_track=0.25, default_via=(0.6, 0.3), clearance=0.2)
W, H = 100.0, 90.0

# J1, the 40-way IDC connector to the insert sets (2 x 20, 2.54 mm; pin 1 marked). Pin numbers as on the ribbon.
IDC = {1: "VDUT", 2: "VDUT", 3: "GND", 4: "GND", 5: "PACKP", 6: "PACKP", 7: "PACKN", 8: "PACKN", 9: "MID", 10: "ID",
       **{11 + n: f"A{n}" for n in range(16)},
       27: "GND", 28: "GND", 29: "J_SCK", 30: "J_CS", 31: "J_MOSI", 32: "J_MISO", 33: "J_PWM", 34: "J_CAL_EN",
       35: "J_SCL", 36: "J_SDA", 37: "BOOTSEL", 38: "J_AUX1", 39: "J_AUX2", 40: "GND"}

# The Pico 2's 40 pins (pin number -> net). GND pins 3, 8, 13, 18, 23, 28, 38; AGND 33 joins the board's ground.
PICO_PINS = {1: "MUX_S0", 2: "MUX_S1", 3: "GND", 4: "MUX_S2", 5: "MUX_S3", 6: "MUX_ENA", 7: "MUX_ENB", 8: "GND", 9: "SDA", 10: "SCL",
             11: "K1_DRV", 12: "K2_DRV", 13: "GND", 14: "K3_DRV", 15: "PWM_IN", 16: "CAL_EN", 17: "AUX1", 18: "GND", 19: "AUX2",
             20: NC, 21: "MISO", 22: "CS", 23: "GND", 24: "SCK", 25: "MOSI", 26: NC, 27: NC, 28: "GND",
             29: NC, 30: NC, 31: "ADC_MUX", 32: "ADC_ISH", 33: "GND", 34: "ADC_VLOAD", 35: "VREF", 36: "+3V3",
             37: NC, 38: "GND", 39: NC, 40: "+5V"}

# Mux B, channels 16-31: the board's own nodes (divided by 11 except ground and the plate ID)
MUXB = ["DIV_VIN", "DIV_VDUT", "DIV_PACKP", "DIV_MID", "DIV_PACKN", "DIV_5V", "DIV_3V3", "GND",
        "GND", "GND", "GND", "GND", "GND", "GND", "GND", "ID"]
MUXB_SRC = {"DIV_VIN": "VIN", "DIV_VDUT": "VDUT", "DIV_PACKP": "PACKP", "DIV_MID": "MID", "DIV_PACKN": "PACKN",
            "DIV_5V": "+5V", "DIV_3V3": "+3V3"}

# LCSC numbers checked on the LCSC product API (wmsc.lcsc.com/ftps/wm/product/detail) on 7 Dec 2026; stock on that day
PART = {
    "PICO_SOCKET": ("KH-2.54FH-1X20P-H8.5", "C2905423"),        # 10,250 in stock
    "IDC40": ("2.54-2*20P box header", "C9138"),                 # 20,020
    "TERM3": ("WJ500V-5.08-03P-14-00A", "C72334"),               # 156,190
    "MUX": ("CD74HC4067SM96", "C98457"),                          # 1,566
    "INA181": ("INA181A1IDBVR(LX)", "C52097916"),                 # 8,410 (TI's own C2058943 showed 0)
    "OPA": ("TLV9062IDR", "C398355"),                             # 177,820
    "REF": ("LM4040B30IDCKR", "C2156877"),                        # 10 at LCSC (8 Dec): buy early; same pads: LM4040C30IDCKR C701882 (0.5 %, the station calibrates)
    "RELAY": ("HK4100F-DC5V-SHG", "C12072"),                      # 20,011
    "SHUNT": ("LR123WF100LT4E", "C2941099"),                      # 6,525; 0.1 ohm 1 % 3 W 2512
    "LOAD": ("HoCR2512-2W-10R-5%", "C5123625"),                   # 47,135; 10 ohm 2 W 2512
    "DIODE": ("1N4148W", "C81598"),                               # 2,091,450
    "LED": ("KT-0603G", "C12624"),                                # 45,200 (C72043 showed 0)
    "C10U": ("CL10A106MA8NRNC", "C96446"),                        # 1,123,760 (C19702 showed 0)
}


def build():
    d = Design("st-934", "ST-934 jig interface board", rev="A", date="2026-12-07", sym_dirs=[LIB])
    n = {}

    def ref(prefix):
        n[prefix] = n.get(prefix, 0) + 1
        return f"{prefix}{n[prefix]}"

    def r(s, value, a, b, owner=None, **kw):
        fp, f = cat.fields("R", value)
        f.update(kw)
        return s.R(ref("R"), value, a, b, pkg=fp, owner=owner, **f)

    def c(s, value, a, b, owner=None):
        if value == "10u":
            return s.C(ref("C"), "10u", a, b, pkg="C0603", owner=owner, MPN=PART["C10U"][0], LCSC=PART["C10U"][1])
        fp, f = cat.fields("C", value)
        return s.C(ref("C"), value, a, b, pkg=fp, owner=owner, **f)

    def lc(key):
        return dict(MPN=PART[key][0], LCSC=PART[key][1])

    s = d.sheet("main", "Pico 2, multiplexers, shunt, relays, IDC to the insert sets", paper="A2")

    # ------------------------------------------------------------------ Pico 2 H in two sockets
    s.note(20, 18, "J3, J4: two 20-way sockets (8.5 mm) for the Raspberry Pi Pico 2 H (SC1632, headers fitted), bought separately and\n"
                   "plugged in; J3 pin n = Pico pin n (1-20), J4 pin k = Pico pin 20 + k (21-40). USB of the Pico to the station laptop.\n"
                   "GP0-GP3 mux address, GP4/GP5 mux enables (low = on), GP6/GP7 I2C1 SDA/SCL, GP8-GP10 relays K1-K3, GP11 PWM input,\n"
                   "GP12-GP14 outputs CAL_EN, AUX1, AUX2, GP16-GP19 SPI0 (RX, CSn, SCK, TX), GP26-GP28 ADC (mux, shunt, PACK+).", 1.8)
    for jref, first, x in (("J3", 1, 40), ("J4", 21, 90)):
        s.part("Connector_Generic:Conn_01x20", jref, f"Pico 2 H pins {first}-{first + 19}", "Connector_PinSocket_2.54mm:PinSocket_1x20_P2.54mm_Vertical",
               {k: PICO_PINS[first + k - 1] for k in range(1, 21)}, x=x, y=80, **lc("PICO_SOCKET"))

    # ------------------------------------------------------------------ reference
    s.note(20, 150, "U6: LM4040 3.000 V shunt reference on ADC_VREF. The Pico 2 feeds ADC_VREF from 3V3 through 200 ohm (about 1.5 mA).", 1.6)
    s.part("Reference_Voltage:LM4040DCK-3", "U6", "LM4040B30", None, {"K": "VREF", "A": "GND", "NC": NC}, x=40, y=170, **lc("REF"))
    s.lane(60, 165, cols=2)
    c(s, "100n", "VREF", "GND", owner="U6")
    c(s, "1u", "VREF", "GND", owner="U6")

    # ------------------------------------------------------------------ multiplexers and buffers
    s.note(140, 18, "U2 mux A: the sixteen analogue lines of J1 (channels 0-15), each divided by 11 (100 k / 10 k).\n"
                    "U3 mux B: the board's own nodes (channels 16-31). Both outputs join; only one enable is low at a time.", 1.6)
    s.part("74xx:CD74HC4067SM", "U2", "CD74HC4067", None,
           {"COM": "MUX_COM", **{f"I{k}": f"DIV_A{k}" for k in range(16)}, "S0": "MUX_S0", "S1": "MUX_S1", "S2": "MUX_S2", "S3": "MUX_S3",
            "~{E}": "MUX_ENA", "VCC": "+3V3", "GND": "GND"}, x=170, y=60, **lc("MUX"))
    s.lane(200, 40, cols=4, dx=30.48, dy=5.08)
    for k in range(16):
        r(s, "100k", f"A{k}", f"DIV_A{k}", owner="J1")      # series half at the IDC pin, the 10 k at the mux pin
        r(s, "10k", f"DIV_A{k}", "GND", owner="U2")
    c(s, "100n", "+3V3", "GND", owner="U2")
    r(s, "10k", "+3V3", "MUX_ENA", owner="U2")

    s.part("74xx:CD74HC4067SM", "U3", "CD74HC4067", None,
           {"COM": "MUX_COM", **{f"I{k}": MUXB[k] for k in range(16)}, "S0": "MUX_S0", "S1": "MUX_S1", "S2": "MUX_S2", "S3": "MUX_S3",
            "~{E}": "MUX_ENB", "VCC": "+3V3", "GND": "GND"}, x=170, y=150, **lc("MUX"))
    s.lane(200, 135, cols=4, dx=30.48, dy=5.08)
    for node, src in MUXB_SRC.items():
        r(s, "100k", src, node, owner="U3")
        r(s, "10k", node, "GND", owner="U3")
    r(s, "10k", "VREF", "ID", owner="U3")              # plate-ID pull-up: the plate's resistor to ground sets the ratio
    c(s, "100n", "+3V3", "GND", owner="U3")
    r(s, "10k", "+3V3", "MUX_ENB", owner="U3")

    s.note(140, 205, "U4: the two halves of a TLV9062 as unity buffers: A for the mux output, B for PACK+ (vload).", 1.6)
    s.part("ST:TLV9062_dual", "U4", "TLV9062", None,
           {"+A": "MUX_COM", "-A": "BUF_MUX", "OUTA": "BUF_MUX", "+B": "DIV_PACKP", "-B": "BUF_VL", "OUTB": "BUF_VL",
            "V+": "+3V3", "V-": "GND"}, x=170, y=225, **lc("OPA"))
    s.lane(200, 215, cols=3, dx=30.48, dy=5.08)
    r(s, "1k", "BUF_MUX", "ADC_MUX", owner="U4")
    c(s, "100n", "ADC_MUX", "GND", owner="U4")
    r(s, "1k", "BUF_VL", "ADC_VLOAD", owner="U4")
    c(s, "100n", "ADC_VLOAD", "GND", owner="U4")
    c(s, "100n", "+3V3", "GND", owner="U4")

    # ------------------------------------------------------------------ supply in, shunt and current amplifier
    s.note(20, 205, "J2: station supply KA3305P. 1 = + (CH1 +, or the top of the two channels in series), 2 = MID (CH1 - / CH2 + when\n"
                    "the two channels make the ST-602 cell simulator), 3 = - (ground of the board under test and of this board).\n"
                    "R_SH 0.1 ohm in the + line; U5 INA181A1 (x 20): 1.5 A at 3.0 V.", 1.6)
    s.part("Connector_Generic:Conn_01x03", "J2", "KA3305P", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal",
           {1: "VIN", 2: "MID", 3: "GND"}, x=40, y=230, **lc("TERM3"))
    s.part("Device:R", "R_SH", "0R1 3W", "Resistor_SMD:R_2512_6332Metric", {1: "VIN", 2: "VDUT"}, x=70, y=230, rot=90, **lc("SHUNT"))
    s.part("Amplifier_Current:INA181", "U5", "INA181A1", None,
           {"+": "VIN", "-": "VDUT", "GND": "GND", "REF": "GND", "V+": "+3V3", "~": "ISH_OUT"}, x=60, y=265, **lc("INA181"))
    s.lane(20, 290, cols=3, dx=30.48, dy=5.08)
    c(s, "100n", "+3V3", "GND", owner="U5")
    r(s, "1k", "ISH_OUT", "ADC_ISH", owner="U5")
    c(s, "100n", "ADC_ISH", "GND", owner="U5")
    c(s, "10u", "+5V", "GND", owner="A1")
    c(s, "10u", "+3V3", "GND", owner="A1")

    # ------------------------------------------------------------------ relays
    s.note(260, 205, "K1 BOOTSEL to ground (ST-931). K2 the supply to PACK+ (ST-602 wake pulse). K3 PACK+ through 10 ohm to PACK- (ST-933 step 6;\n"
                     "R_L1-R_L4, 2 x 10 ohm in series twice in parallel = 10 ohm, 8 W). Coils 5 V from USB, 40 mA each, driven by 2N7002;\n"
                     "the firmware drops K2 and K3 after 5 s by itself.", 1.6)
    for k, (com, no) in enumerate((("GND", "BOOTSEL"), ("VDUT", "PACKP"), ("PACKP", "LOAD_H")), start=1):
        x0 = 270 + (k - 1) * 70
        s.part("ST:HK4100F", f"K{k}", "HK4100F 5V", None, {"COIL+": "+5V", "COIL-": f"K{k}_C", "COM": com, "NO": no, "NC": NC},
               x=x0, y=240, **lc("RELAY"))
        s.part("Transistor_FET:2N7002", f"Q{k}", "2N7002", None, {"G": f"K{k}_G", "S": "GND", "D": f"K{k}_C"}, x=x0, y=275,
               MPN="2N7002", LCSC="C8545")
        s.lane(x0 + 15, 260, cols=1, dx=0, dy=5.08)
        s.two("Diode:1N4148W", f"D{k}", "1N4148W", f"+5V", f"K{k}_C", None, owner=f"K{k}", **lc("DIODE"))   # pin 1 K, pin 2 A
        r(s, "100R", f"K{k}_DRV", f"K{k}_G", owner=f"Q{k}")
        r(s, "100k", f"K{k}_G", "GND", owner=f"Q{k}")
        s.two("Device:LED", f"D{k + 3}", "green", f"K{k}_C", f"K{k}_LED", "LED_SMD:LED_0603_1608Metric", owner=f"K{k}", **lc("LED"))
        r(s, "1k", "+5V", f"K{k}_LED", owner=f"K{k}")
    for i, (a, b) in enumerate((("LOAD_H", "LOAD_M1"), ("LOAD_M1", "PACKN"), ("LOAD_H", "LOAD_M2"), ("LOAD_M2", "PACKN")), start=1):
        s.part("Device:R", f"R_L{i}", "10R 2W", "Resistor_SMD:R_2512_6332Metric", {1: a, 2: b}, x=500, y=225 + i * 12, rot=90, **lc("LOAD"))

    # ------------------------------------------------------------------ digital lines to the plates
    s.note(260, 18, "J1: 40-way IDC to the insert set in the frame (pin map in hardware/production/board-jigs/README.md section 3).\n"
                    "Series resistors on every logic line; SMBus pull-ups 4.7 k to 3.3 V here (the battery board has none).", 1.6)
    s.part("Connector_Generic:Conn_02x20_Odd_Even", "J1", "IDC 2x20", "Connector_IDC:IDC-Header_2x20_P2.54mm_Vertical",
           IDC, x=300, y=100, **lc("IDC40"))
    s.lane(350, 40, cols=3, dx=30.48, dy=5.08)
    r(s, "100R", "SCK", "J_SCK", owner="J1")
    r(s, "100R", "CS", "J_CS", owner="J1")
    r(s, "100R", "MOSI", "J_MOSI", owner="J1")
    r(s, "100R", "J_MISO", "MISO", owner="J1")
    r(s, "100k", "+3V3", "MISO", owner="J1")
    r(s, "1k", "J_PWM", "PWM_IN", owner="J1")
    r(s, "4k7", "PWM_IN", "GND", owner="J1")
    r(s, "1k", "CAL_EN", "J_CAL_EN", owner="J1")
    r(s, "1k", "AUX1", "J_AUX1", owner="J1")
    r(s, "1k", "AUX2", "J_AUX2", owner="J1")
    r(s, "100R", "SCL", "J_SCL", owner="J1")
    r(s, "100R", "SDA", "J_SDA", owner="J1")
    r(s, "4k7", "+3V3", "J_SCL", owner="J1")
    r(s, "4k7", "+3V3", "J_SDA", owner="J1")

    # ------------------------------------------------------------------ power LED, test points, holes
    s.lane(350, 140, cols=1, dx=0, dy=5.08)
    s.two("Device:LED", "D7", "green", "GND", "PWR_LED", "LED_SMD:LED_0603_1608Metric", owner="A1", **lc("LED"))
    r(s, "1k", "+3V3", "PWR_LED", owner="A1")
    s.note(350, 160, "Test points for calibration and bring-up", 1.6)
    s.lane(355, 170, cols=1, dx=0, dy=7.62)
    for i, net in enumerate(["VREF", "+3V3", "+5V", "VDUT", "BUF_MUX", "ADC_ISH", "GND", "GND"]):
        # TP4: no silk ring (it met J1's outline; DRC silk_overlap, cleared 8 Dec 2026)
        s.tp(f"TP{i + 1}", net, **({"footprint": "ST:TestPoint_Pad_D1.0mm_NoSilk"} if i == 3 else {}))
    s.note(400, 160, "Mounting: 4 x M3", 1.6)
    for i in range(4):
        s.part("Mechanical:MountingHole", f"H{i + 1}", "M3", "MountingHole:MountingHole_3.2mm_M3", {}, x=405 + 12 * i, y=175)
    s.lane(400, 190, cols=2, dx=25.4)
    for net in ("+3V3", "+5V", "GND", "VREF", "VIN"):
        s.flag(net)
    return d


# Fixed places (Y up, origin at the board centre). The Pico lies along the bottom with its USB socket at the left edge:
# J3 (Pico pins 1-20) on the lower row running right, J4 (pins 21-40) 17.78 mm above it running left from pin 21.
PICO = (-41.0, -37.0)
FIXED = {
    "J3": (PICO[0], PICO[1], 90),
    "J4": (PICO[0] + 19 * 2.54, PICO[1] + 17.78, 270),
    "J1": (40.0, 26.0, 0),
    "J2": (-38.0, 38.0, 0),
    "R_SH": (-20.5, 34.0, 90),
    "U5": (-20.5, 26.5, 0),
    "K1": (-14.0, 40.5, 0), "K2": (3.0, 40.5, 0), "K3": (20.0, 40.5, 0),
    "R_L1": (19.0, 23.5, 90), "R_L2": (23.0, 23.5, 90), "R_L3": (27.0, 23.5, 90), "R_L4": (31.0, 23.5, 90),
    "U2": (14.0, -2.0, 0), "U3": (-33.0, 4.0, 270),
    "U4": (-12.0, -8.0, 0), "U6": (-28.0, -13.5, 0),
    "H1": (-46.0, -41.0, 0), "H2": (46.0, -41.0, 0), "H3": (-46.0, 41.0, 0), "H4": (46.0, 41.0, 0),
}


def layout(pcb):
    pcb.outline_rect(W, H, r=2.0)
    pcb.bounds = (-W / 2 + 0.6, -H / 2 + 0.6, W / 2 - 0.6, H / 2 - 0.6)
    for ref_, (x, y, rot) in FIXED.items():
        pcb.place(ref_, x, y, rot=rot, ref_text=ref_[0] in "UJKA")
    pcb.block("F", (44.8, -30.0, 50.0, 31.0))           # nothing between the IDC connector and the board edge
    place_dividers(pcb)
    rest = [p["ref"] for p in pcb.model["parts"] if p["ref"] not in FIXED and p["ref"] not in pcb.fps]
    rank = {"Q": 0, "D": 1, "C": 2, "R": 3, "T": 4}
    rest.sort(key=lambda r_: (rank.get(r_[0], 5), r_))
    failed = pcb.autoplace(rest, both_sides=False)
    if failed:
        print("not placed:", failed)
    return pcb


def place_dividers(pcb):
    """The seven 1:11 dividers of mux B by hand: one pair of upright 0402 resistors over each input pin of U3 (pins 3-9 face
    up), 100 k on the left and 10 k on the right, their node pads at the bottom side by side; the 10 k's top pad is ground."""
    pins = {p["ref"]: p["pins"] for p in pcb.model["parts"]}
    u3 = pcb.fps["U3"]
    pad_x = {pad.GetNumber(): pcb.xy(pad.GetPosition()) for pad in u3.Pads()}
    nodes = list(MUXB_SRC)                                     # channel order: pin 9 (I0) to pin 3 (I6)
    xs = sorted(pad_x[str(9 - k)][0] for k in range(7))
    top = max(pad_x[str(9 - k)][1] for k in range(7))
    centre = sum(xs) / len(xs)
    pitch = 2.3
    order = sorted(range(7), key=lambda k: pad_x[str(9 - k)][0])
    for col, k in enumerate(order):
        node, src = nodes[k], MUXB_SRC[nodes[k]]
        r_hi = [r for r, pn in pins.items() if r.startswith("R") and set(pn.values()) == {src, node}][0]
        r_lo = [r for r, pn in pins.items() if r.startswith("R") and set(pn.values()) == {node, "GND"}][0]
        cx = centre + (col - 3) * pitch
        y = top + 4.2
        # pad 1 of the 100 k is the source: up; pad 1 of the 10 k is the node: down
        pcb.place(r_hi, cx - 0.55, y, rot=270, ref_text=False)
        pcb.place(r_lo, cx + 0.55, y, rot=90, ref_text=False)


POWER = ["VIN", "VDUT", "PACKP", "PACKN", "LOAD_H", "LOAD_M1", "LOAD_M2", "MID"]
# Widths: the supply is limited to 1.5 A (the shunt's full scale). IPC-2221, outer layer, 35 um copper:
# I = 0.048 * dT^0.44 * A^0.725 (A in mil^2) gives 2.0 A for 0.8 mm at 10 degC rise, so 0.8 mm is the floor on every
# path. VIN and VDUT are routed at 1.0 mm; this raster check reads a 1.0 mm track as 0.95 (0.025 mm grid).
POWER_PATHS = {"VIN": (["J2.1", "R_SH.1"], 0.8), "VDUT": (["R_SH.2", "J1.1"], 0.8), "PACKP": (["K2.1", "J1.5"], 0.8),
               "PACKN": (["R_L2.2", "J1.7"], 0.8), "LOAD_H": (["K3.1", "R_L1.1"], 0.8)}


def route_plan(pcb):
    full = [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]
    steps = [
        dict(op="fanout", length=0.4),
        dict(op="plane", net="GND", polys=[full], w=0.3, ep=False, maxlen=4.0, widths=[0.3, 0.25, 0.2]),
        dict(op="plane", net="+3V3", polys=[full], w=0.3, maxlen=4.0, widths=[0.3, 0.25, 0.2]),
        dict(op="route", name="supply and load paths", nets=POWER, widths=[1.0, 0.8, 0.5, 0.3, 0.25], hard=True),
        dict(op="route", name="relay coils and 5 V", nets=["+5V", "K1_C", "K2_C", "K3_C", "BOOTSEL"], widths=[0.4, 0.3], hard=True),
        dict(op="route", name="analogue", nets=["MUX_COM", "BUF_MUX", "ADC_MUX", "BUF_VL", "ADC_VLOAD", "ISH_OUT", "ADC_ISH", "VREF", "ID",
                                                "DIV_PACKP"], widths=[0.25, 0.2], hard=True),
        dict(op="rest", name="all other signals", widths=[0.25, 0.2]),
    ]
    return dict(plan=dict(layers=["F", "B"], widths=[0.2, 0.25, 0.3, 0.4, 0.5, 0.8, 1.0], steps=steps, layer_cost={"B": 3},
                          rules=dict(clearance=0.2, via=0.6, drill=0.3)),
                regions=[], cutouts=[], keepouts=[])


def finish(pcb):
    import pcbnew
    full = pcb.rect(-W / 2 + 0.5, -H / 2 + 0.5, W / 2 - 0.5, H / 2 - 0.5)
    pcb.zone("GND", "In1", full, clearance=0.3, solid=True)          # solid ground plane under everything
    pcb.zone("+3V3", "In2", full, clearance=0.3, solid=True)         # 3.3 V plane
    pcb.zone("GND", "B", full, clearance=0.3)
    pcb.zone("GND", "F", full, clearance=0.3)
    pcb.text("ST-934 A  jig interface", -10.0, -26.0, 1.2, layer=pcbnew.F_SilkS)
    tidy_silk(pcb)
    for fp in pcb.board.GetFootprints():                   # through-hole ground pins join the pours solidly
        for pad in fp.Pads():
            if pad.GetNetname() == "GND" and pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    solid_tracked_gnd_pads(pcb)
    stitch_gnd(pcb)


def solid_tracked_gnd_pads(pcb):
    """8 Dec 2026 (sixteenth session): an SMD ground pad that already has its own ground track (to a via) joins the pours
    solidly instead of by thermal spokes. The spoke carried nothing there, and at R16 pin 2 the lower spoke ended on a
    0.09 mm strip of the front pour: KiCad's connection-width warning (0.088 < 0.127 mm), which DRC placed at the zone's
    corner. Only pads with a track change; the others keep their spokes."""
    import pcbnew
    gnd = pcb.board.GetNetcodeFromNetname("GND")
    ends = [(t.GetLayer(), q) for t in pcb.board.GetTracks() if t.GetNetCode() == gnd and t.GetClass() == "PCB_TRACK"
            for q in (t.GetStart(), t.GetEnd())]
    n = 0
    for fp in pcb.board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetCode() != gnd or pad.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
                continue
            if any(pad.IsOnLayer(L) and pad.HitTest(q) for (L, q) in ends):
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
                n += 1
    print("ground pads with a track joined solidly:", n)


def tidy_silk(pcb):
    """Silkscreen only (copper unchanged), 8 Dec 2026: DRC warned of overlaps at U5/R52, J4/R66 and TP4/J1. The U5 and J4
    references move to the first nearby spot clear of every silk line, pad and other text. TP4 uses the library pad
    without its silk ring (ST:TestPoint_Pad_D1.0mm_NoSilk), set in the schematic."""
    import pcbnew
    for ref in ("U5", "J4"):
        place_ref_clear(pcb, ref)


def place_ref_clear(pcb, ref, gap=0.25):
    import pcbnew
    fp = pcb.fps[ref]
    txt = fp.Reference()
    obst = []
    for f in pcb.board.GetFootprints():
        for g in f.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS and g is not txt:
                obst.append(g.GetBoundingBox())
        for pd in f.Pads():
            if pd.IsOnLayer(pcbnew.F_Cu) or pd.IsOnLayer(pcbnew.F_Mask):
                obst.append(pd.GetBoundingBox())
        if f is not fp and f.Reference().IsVisible():
            obst.append(f.Reference().GetBoundingBox())
    for d in pcb.board.GetDrawings():
        if d.GetLayer() == pcbnew.F_SilkS:
            obst.append(d.GetBoundingBox())
    edge = pcb.board.GetBoardEdgesBoundingBox()
    m = pcbnew.FromMM(gap)
    bb = fp.GetBoundingBox(False)
    cx, cy = bb.GetCenter().x, bb.GetCenter().y
    tb = txt.GetBoundingBox()
    hw, hh = tb.GetWidth() // 2, tb.GetHeight() // 2
    cands = []
    for k in range(0, 40):
        s_ = pcbnew.FromMM(0.5 * k)
        for (x, y) in ((cx + s_, bb.GetTop() - hh - m), (cx - s_, bb.GetTop() - hh - m), (cx + s_, bb.GetBottom() + hh + m),
                       (cx - s_, bb.GetBottom() + hh + m), (bb.GetLeft() - hw - m, cy + s_), (bb.GetLeft() - hw - m, cy - s_),
                       (bb.GetRight() + hw + m, cy + s_), (bb.GetRight() + hw + m, cy - s_)):
            cands.append((x, y))
    for x, y in cands:
        txt.SetPosition(pcbnew.VECTOR2I(int(x), int(y)))
        t = txt.GetBoundingBox()
        t.Inflate(m)
        if not edge.Contains(t):
            continue
        if any(t.Intersects(o) for o in obst):
            continue
        return True
    raise SystemExit(f"no clear place for the {ref} reference")


def stitch_gnd(pcb, rounds=4):
    """Join every piece of the ground pours (front, back, the In1 plane) to the main ground. Pieces are grouped by the ground vias and
    through-hole ground pins they hold; a group that is not the main one gets a via where one of its pieces overlaps a
    main-group piece of the other layer (or, for a front piece with no via at all, overlaps any back piece). The via sits
    wholly inside both fills, so it keeps the pours' clearance to other copper."""
    import math
    import pcbnew
    gnd = pcb.board.GetNetcodeFromNetname("GND")
    F, B = pcbnew.F_Cu, pcbnew.B_Cu
    LAYERS = [z.GetLayer() for z in pcb.board.Zones() if z.GetNetCode() == gnd]
    r, step = pcbnew.FromMM(0.65), pcbnew.FromMM(0.25)
    for _ in range(rounds):
        pcb.fill()
        zs = {z.GetLayer(): z for z in pcb.board.Zones() if z.GetNetCode() == gnd}
        P = {L: zs[L].GetFilledPolysList(L) for L in LAYERS}
        nodes = [(L, i) for L in LAYERS for i in range(P[L].OutlineCount())]
        par = {n: n for n in nodes}

        def root(n):
            while par[n] != n:
                n = par[n]
            return n
        anchors = [t.GetPosition() for t in pcb.board.GetTracks() if t.GetNetCode() == gnd and t.GetClass() == "PCB_VIA"]
        anchors += [pad.GetPosition() for fp in pcb.board.GetFootprints() for pad in fp.Pads()
                    if pad.GetNetCode() == gnd and pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
        for a in anchors:
            hit = [n for n in nodes if P[n[0]].Contains(a, n[1])]
            for h in hit[1:]:
                par[root(h)] = root(hit[0])
        groups = {}
        for n in nodes:
            groups.setdefault(root(n), []).append(n)
        area = lambda g: sum(P[n[0]].Outline(n[1]).Area() for n in g)
        main = max(groups.values(), key=area)
        main_set = set(main)
        added = 0
        for g in groups.values():
            if g is main:
                continue
            spot = None
            for (L, i) in g:
                targets = [n for n in main if n[0] != L]
                bb = P[L].Outline(i).BBox()
                x = bb.GetX()
                while x <= bb.GetRight() and spot is None:
                    y = bb.GetY()
                    while y <= bb.GetBottom() and spot is None:
                        pts = [pcbnew.VECTOR2I(int(x), int(y))] + [pcbnew.VECTOR2I(int(x + r * math.cos(k * math.pi / 6)),
                                                                     int(y + r * math.sin(k * math.pi / 6))) for k in range(12)]
                        if all(P[L].Contains(q, i) for q in pts):
                            for (other, t) in targets:
                                if all(P[other].Contains(q, t) for q in pts):
                                    spot = pts[0]
                                    break
                        y += step
                    x += step
                if spot is not None:
                    break
            if spot is not None:
                pcb.via("GND", pcb.xy(spot))
                added += 1
            else:
                print("ground piece left unjoined near", [pcb.xy(P[n[0]].Outline(n[1]).BBox().GetCenter()) for n in g][:2])
        if not added:
            break