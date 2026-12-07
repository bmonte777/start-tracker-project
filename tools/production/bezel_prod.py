"""ST-315 front bezel, production revision D (D105): sealed USB-C openings, gasket seal lands, plug recess.

Writes, without touching the P1 drawing set (ST-315 rev C stays in hardware/drawings/):
  hardware/production/drawings/ST-315-rev-D.pdf     A4 drawing, same layout as the P1 set
  hardware/production/drawings/ST-315-rev-D.step    master geometry
  docs/img/08-st315-prod.png                        detail: section through port A with socket and gasket

usage: python3 tools/production/bezel_prod.py      (about 1 min; needs build123d, matplotlib)
       python3 tools/production/bezel_prod.py --figure-only     only docs/img/08-st315-prod.png
"""
import os
import shutil
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))

sys.path.insert(0, os.path.join(ROOT, "tools", "style"))
import turned as T  # noqa: E402

plt = T.mpl()                        # Canopus "Turned" style (D118)
from matplotlib.patches import Rectangle  # noqa: E402
from build123d import export_step  # noqa: E402

from stcad import params as P  # noqa: E402
from stcad import parts_misc as M  # noqa: E402
from stcad.core import PartDef  # noqa: E402

REV = ("D", "2026-12-06")
OUT = os.path.join(ROOT, "hardware", "production", "drawings")
RHO_PCABS = 1.15                     # g/cm3, PC/ABS (ASA UV is 1.07; the RFQ chooses)

NOTES = [
    "PRODUCTION REVISION (P2 onward), for the moulded bezel and the ST-501 rev B mainboard with sealed USB-C sockets "
    "GCT USB4725-03-C and gaskets USBTJ-04 (D105). P1 is built to rev C (open sockets).",
    "Moulded PC/ABS or ASA (UV), black, outer face texture MT-11010 or similar; material chosen at the moulding RFQ (D107).",
    "Openings 9.14 x 3.36 R1.43, tolerance +0 / -0.04 (GCT panel spec). Seal lands flat within 0.05, no draft on the land "
    "faces, no ejector marks or gate on them.",
    "Seal land height 0.15 nominal; tool steel-safe: cut at 0.10 and raise to 0.10-0.30 from the first P2 squeeze test "
    "(gasket squeeze 0.45 minimum, 0.55 + land height nominal).",
    "Glue window ST-326 into the OLED recess (clear silicone).",
]


def section_png(fn):
    """Section through port A (cut at Y = USB_A, looking along -Y): bezel, socket body and gasket, to scale."""
    xb0, xb1, xbd = M.XB0, M.XB1, M.BOARD_X
    z0 = M.USB_A[1]
    ow, oh, _ = M.USB_PROD_OPEN
    lw, lh, _ = M.USB_PROD_LAND
    h = M.USB_PROD_LAND_H
    rl, rh, _, rd = M.USB_PROD_RECESS
    fig, ax = plt.subplots(figsize=(7.2, 6.4))
    # Turned: bezel gunmetal, board titanium, socket steel / bead-blast, the seal (gasket and land, the change) violet
    bez, vio, soft = T.DAY["gunmetal"], T.DAY["accent"], T.DAY["accent_soft"]
    # bezel: full thickness above and below the recess, recess floor, land
    ax.add_patch(Rectangle((xb0, z0 + rh / 2), 3.0, 3.0, fc=bez))
    ax.add_patch(Rectangle((xb0, z0 - rh / 2 - 3.0), 3.0, 3.0, fc=bez))
    for s_ in (1, -1):
        zz = z0 + s_ * oh / 2
        ax.add_patch(Rectangle((xb0 + rd, min(zz, z0 + s_ * rh / 2)), 3.0 - rd, abs(rh / 2 - oh / 2), fc=bez))
        ax.add_patch(Rectangle((xb1, min(zz, z0 + s_ * lh / 2)), h, abs(lh / 2 - oh / 2), fc=vio))
    # board
    ax.add_patch(Rectangle((xbd, z0 - 10), 1.6, 20, fc=T.DAY["titanium"]))
    # socket: shell 8.94 x 3.16 at the mouth (gasket inner), shoulder 5.05 above the board, top 6.55
    top = xbd - 6.55
    ax.add_patch(Rectangle((top, z0 - 3.16 / 2), 6.55, 3.16, fc=T.DAY["bg"], ec=T.DAY["ink"], lw=0.5))
    ax.add_patch(Rectangle((xbd - 5.05, z0 - 4.6 / 2), 5.05, 4.6, fc=T.DAY["line"], ec=T.DAY["ink"], lw=0.5))
    # gasket 1.50, outer 4.86, inner 3.16 (drawn uncompressed, dashed where the land squeezes it)
    for s_ in (1, -1):
        ax.add_patch(Rectangle((xbd - 5.05 - 1.50, z0 + (3.16 / 2 if s_ > 0 else -4.86 / 2)), 1.50, (4.86 - 3.16) / 2,
                               fc=soft, ec=vio, lw=1.0))
    ax.axvline(xb1 + h, color=vio, lw=0.7, ls="--")
    lab = dict(fontsize=7.5, bbox=dict(fc="w", ec="none", pad=0.6), arrowprops=dict(arrowstyle="-", lw=0.5, color=T.DAY["muted"]))
    ax.annotate(f"gasket squeeze {0.55 + h:.2f} nominal\n(gasket top {top:.2f}, land face {xb1 + h:.2f};\n"
                "drawn uncompressed)", xy=(xb1 + h, z0 + 2.2), xytext=(-151.6, z0 + 5.2), **lab)
    ax.annotate(f"seal land {h:.2f} (0.10-0.30, set at P2)", xy=(xb1 + h / 2, z0 + 2.6), xytext=(-151.6, z0 + 3.4), **lab)
    ax.annotate("gasket USBTJ-04, 1.50", xy=(top + 0.75, z0 - 2.0), xytext=(-151.6, z0 - 4.0), color=vio, **lab)
    ax.annotate("socket USB4725-03-C on its 5.05 shoulder", xy=(-150.0, z0 - 2.2), xytext=(-151.6, z0 - 5.2), **lab)
    ax.annotate(f"plug recess {rd:.1f} deep", xy=(xb0 + rd / 2, z0 + rh / 2 - 0.3), xytext=(xb0 + 3.6, z0 + 6.9), **lab)
    ax.annotate("", xy=(xb0, z0 - 7.2), xytext=(top, z0 - 7.2), arrowprops=dict(arrowstyle="<->", lw=0.6, color=T.DAY["ink"]))
    ax.text((xb0 + top) / 2, z0 - 7.4, "socket face 2.45\nbelow the outer face", ha="center", va="top", fontsize=7,
            bbox=dict(fc="w", ec="none", pad=0.6))
    ax.text(xb0 + 0.15, z0 + rh / 2 + 2.8, "bezel ST-315\nrev D, 3.0", fontsize=7, color="w", va="top")
    ax.text(xbd + 0.8, z0, "ST-501 rev B", fontsize=7, rotation=90, color=T.DAY["ink"], ha="center", va="center")
    ax.set_xlim(xb0 - 1.5, xbd + 2)
    ax.set_ylim(z0 - 8.2, z0 + 7.5)
    ax.set_aspect("equal")
    ax.set_xlabel("X (mm, head frame), outside to the left")
    ax.set_ylabel("Z (mm)")
    ax.set_title("ST-315 rev D: section through USB-C port A (port B the same, 13 mm along Y)", fontsize=10)
    fig.tight_layout()
    fig.savefig(fn, dpi=200)


def main():
    if "--figure-only" in sys.argv:
        section_png(os.path.join(ROOT, "docs", "img", "08-st315-prod.png"))
        print("wrote docs/img/08-st315-prod.png")
        return
    from stcad import drawings as D            # the A4 drawing renderer (needs numba); not needed for the figure
    os.makedirs(OUT, exist_ok=True)
    P.PART_REV["ST-315"] = REV                     # this process only; the P1 set keeps rev C
    pd = PartDef("ST-315", "Front bezel, production (sealed USB-C)", "moulded", "PC/ABS or ASA (UV), moulded", 1,
                 lambda: M.build_bezel(prod=True), finish="Outer face textured; seal lands smooth",
                 tol="ISO 20457 TG5; openings and lands as noted", notes=NOTES, group="3xx", color=(0.12, 0.12, 0.13))
    shape = pd.get()
    pd.mass_kg = shape.volume / 1000.0 * RHO_PCABS / 1000.0
    export_step(shape, os.path.join(OUT, "ST-315-rev-D.step"))
    iso = D.iso_image(pd, os.path.join(OUT, "ST-315-rev-D-iso.png"))
    fn, _ = D.draw_part(pd, OUT, 1, 1, iso)
    shutil.move(fn, os.path.join(OUT, "ST-315-rev-D.pdf"))
    section_png(os.path.join(ROOT, "docs", "img", "08-st315-prod.png"))
    print("ST-315 rev D:", round(pd.mass_kg * 1000), "g;", len(pd.features), "features ->", OUT)


if __name__ == "__main__":
    main()
