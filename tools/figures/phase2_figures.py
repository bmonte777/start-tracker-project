"""Phase 2 engineering-spec figures (docs/02-engineering-spec.md), redrawn in the Canopus "Turned" style (D118).

Writes docs/img/02-block-diagram.{png,svg}, 02-layout-front-view.{png,svg}, 02-state-machine.{png,svg}.
The content is the Phase 2 figures' content unchanged (labels, numbers, parts); only the drawing is new.

Run from the repo root:  python3 tools/figures/phase2_figures.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import turned_draw as D  # noqa: E402
from turned_draw import T, Circle, FancyBboxPatch, Rectangle  # noqa: E402


def block_diagram():
    fig, ax = D.canvas(672, 450)
    D.title(ax, "The ESP32-S3 talks, the RP2354A moves, and one link joins them")
    # power
    D.group(ax, 21, 39, 630, 164, "Power", kind="power")
    y1, y2, h = 72, 141, 45
    D.box(ax, 35, y1, 100, h, "USB-C port A", "power in, data")
    D.box(ax, 149, y1, 113, h, "TPS25751D", "PD controller")
    D.box(ax, 276, y1, 124, h, "BQ25792", "buck-boost charger")
    D.box(ax, 414, y1, 124, h, "Battery pack", "2S2P, BQ40Z50-R2")
    for a, b in ((135, 149), (262, 276), (400, 414)):
        D.arrow(ax, [(a + 1, y1 + h / 2), (b - 1, y1 + h / 2)], both=True, kind="power", lw=1.2)
    D.text(ax, 35, 131, "System rail, 6 to 8.4 V", size=9, color=T.DAY["muted"])
    D.box(ax, 149, y2, 113, h, "TPS62932", "3.3 V to logic")
    D.box(ax, 276, y2, 124, h, "TPS61288", "12 V to the drivers")
    D.box(ax, 414, y2, 124, h, "TPS25752A", "+ TPS55288, 27 W")
    D.box(ax, 552, y2, 92, h, "USB-C port B", "to the camera")
    D.arrow(ax, [(338, y1 + h), (338, 131)], kind="power", lw=1.2, head=False)
    D.arrow(ax, [(205, 131), (476, 131)], kind="power", lw=1.2, head=False)
    for x in (205, 338, 476):
        D.arrow(ax, [(x, 131), (x, y2 - 1)], kind="power", lw=1.2)
    D.arrow(ax, [(538, y2 + h / 2), (551, y2 + h / 2)], kind="power", lw=1.2)
    # control and motion
    D.group(ax, 21, 216, 630, 214, "Control and motion", kind="host")
    D.box(ax, 35, 247, 265, 77, "ESP32-S3-WROOM-1 (application core)",
          "Wi-Fi, BLE, USB, updates\nAlpaca, LX200, WebSocket servers\nastronomy, pointing model, jobs, power",
          kind="plain", pad=14)
    D.box(ax, 366, 247, 279, 77, "RP2354A (motion core)",
          "three PIO step trains, S-curve moves\ntracking rates with PEC\nencoder loop, limits, watchdog",
          kind="active", pad=14)
    D.arrow(ax, [(301, 285), (365, 285)], both=True, kind="data", label="UART, sync, 1 pps", at=(333, 236), ha="center")
    D.line(ax, [(333, 243), (333, 278)], color=T.DAY["line"])
    D.box(ax, 35, 338, 265, 78, "Sensors and panel",
          "GNSS MAX-M10S, clock RV-3028-C7\nIMU LSM6DSV, compass MMC5983MA\nOLED, 4 buttons, LED, shutter port", pad=14)
    D.arrow(ax, [(168, 325), (168, 337)], both=True)
    D.box(ax, 366, 338, 85, 49, "3 x MT6835", "encoders")
    D.box(ax, 463, 338, 85, 49, "3 x TMC2209", "drivers")
    D.box(ax, 560, 338, 85, 49, "3 x NEMA 17", "steppers")
    D.arrow(ax, [(409, 337), (409, 325)], kind="data", lw=1.1)
    D.arrow(ax, [(506, 325), (506, 337)], kind="data", lw=1.1)
    D.arrow(ax, [(548, 362), (559, 362)])
    D.save(fig, "docs/img/02-block-diagram")


def layout_front_view():
    fig, ax = D.canvas(672, 452)
    D.title(ax, "The payload hangs beside the tower, 112.5 mm from the azimuth axis",
            "Front view along the lens axis at altitude 0 and roll 0. Dimensions in mm.")
    ink, mut, ln = T.DAY["ink"], T.DAY["muted"], T.FIG["node_line"]
    alu, printed = T.DAY["bg"], T.FIG["bg"]          # shaded = aluminium on P1, outlined = printed

    def part(x0, y0, x1, y1, fc, r=4):
        ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ln, lw=0.8))

    def label(x, y, name, detail=None):
        D.text(ax, x, y, name, size=10, weight=600, ha="right")
        if detail:
            D.text(ax, x, y + 14, detail, size=9.5, color=mut, ha="right")
    # tower, arm, azimuth body, wedge
    part(180, 158, 262, 313, printed)
    part(262, 177, 289, 299, alu, r=3)
    part(172, 313, 270, 372, printed)
    part(167, 372, 275, 415, alu)
    label(159, 228, "Tower", "altitude reducer, motor")
    label(159, 335, "Azimuth body", "reducer, battery, boards")
    label(159, 382, "Wedge and base", "tilt 0 to 75 degrees")
    D.text(ax, 276, 290, "Arm", size=9.5, ha="center")
    # roll cartridge, shelf, camera, lens
    ax.add_patch(Circle((330, 274), 41, fc=printed, ec=ln, lw=0.8))
    ax.add_patch(Circle((330, 274), 2.2, fc=T.DAY["titanium"], ec="none"))
    D.text(ax, 330, 291, "Roll axis", size=9.5, ha="center")
    D.text(ax, 382, 287, "Roll cartridge", size=9.5)
    part(301, 223, 359, 231, alu, r=3)
    D.text(ax, 370, 227, "Roll shelf and clamp", size=9.5)
    part(323, 203, 338, 222, printed, r=3)
    ax.add_patch(Rectangle((267, 92), 127, 94, fill=False, ec=T.DAY["titanium"], lw=0.8, ls=(0, (4, 2.5))))
    D.text(ax, 400, 105, "Camera body", size=9.5, color=mut)
    ax.add_patch(Circle((330, 148), 55, fc=T.GV_GROUP["active"], ec=T.FIG["data"], lw=1.4))
    D.text(ax, 330, 148, "Lens", size=10, weight=600, ha="center")
    # axes and ground
    D.line(ax, [(221, 72), (221, 415)], color=mut, lw=0.7, ls=(0, (5, 3)))
    D.text(ax, 185, 63, "Azimuth axis", size=9.5, color=mut, ha="center")
    D.line(ax, [(166, 197), (570, 197)], color=mut, lw=0.7, ls=(0, (5, 3)))
    D.text(ax, 160, 197, "Altitude axis", size=9.5, color=mut, ha="right")
    D.line(ax, [(133, 415), (571, 415)], color=ink, lw=1.0)
    D.text(ax, 130, 428, "Tripod plate", size=9.5, color=mut, ha="center")
    # dimensions
    D.line(ax, [(330, 70), (330, 92)], color=T.DAY["titanium"])
    D.dim(ax, (221, 76), (330, 76), "112.5", (276, 67), ha="center")
    D.line(ax, [(387, 148), (500, 148)], color=T.DAY["titanium"])
    D.line(ax, [(372, 274), (536, 274)], color=T.DAY["titanium"])
    D.dim(ax, (495, 148), (495, 274), "130", (502, 211))
    D.dim(ax, (531, 197), (531, 274), "80", (538, 235))
    D.dim(ax, (566, 197), (566, 415), "225", (573, 306))
    D.text(ax, 621, 437, "Shaded parts are aluminium on prototype P1; outlined parts are printed.", size=9, color=mut, ha="right")
    D.save(fig, "docs/img/02-layout-front-view")


def state_machine():
    fig, ax = D.canvas(672, 358)
    D.title(ax, "Any state can drop to Fault, and only Parked lets the head sleep")
    h = 39
    for x, s in ((35, "Boot"), (168, "Self-test"), (300, "Idle"), (433, "Aligned")):
        D.box(ax, x, 85, 106, h, s, align="center")
    D.group(ax, 156, 164, 397, 85, "Operating", kind="active")
    for x, s in ((170, "Slewing"), (297, "Tracking"), (424, "Motion job")):
        D.box(ax, x, 196, 115, h, s, align="center", kind="plain")
    D.box(ax, 35, 196, 106, h, "Fault", align="center", kind="fault")
    D.text(ax, 35, 252, "From any state:\nramp to rest, hold,\nreport the cause.", size=9.5, color=T.DAY["muted"], va="top")
    D.box(ax, 300, 293, 106, h, "Parking", align="center")
    D.box(ax, 433, 293, 106, h, "Parked, asleep", align="center", kind="wait")
    y = 85 + h / 2
    D.arrow(ax, [(141, y), (167, y)])
    D.arrow(ax, [(274, y), (299, y)], label="pass", at=(277, y - 10))
    D.arrow(ax, [(406, y), (432, y)], label="align", at=(409, y - 10))
    D.arrow(ax, [(486, 125), (486, 163)], both=True, label="go-to, track, job; stop", at=(495, 145))
    D.arrow(ax, [(285, 215.5), (296, 215.5)], both=True)
    D.arrow(ax, [(412, 215.5), (423, 215.5)], both=True)
    D.arrow(ax, [(155, 215.5), (142, 215.5)])
    D.arrow(ax, [(221, 126), (221, 153), (115, 153), (115, 195)], both=True, label="fail / clear", at=(193, 143), ha="right")
    D.arrow(ax, [(354, 250), (354, 292)], label="park command, or battery at 5 %", at=(363, 271))
    D.arrow(ax, [(406, 312.5), (432, 312.5)])
    D.arrow(ax, [(540, 312.5), (633, 312.5), (633, 62), (221, 62), (221, 84)], label="wake: button, USB power or app",
            at=(424, 51), ha="center")
    D.save(fig, "docs/img/02-state-machine")


if __name__ == "__main__":
    block_diagram()
    layout_front_view()
    state_machine()
