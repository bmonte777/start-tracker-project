"""Website pictures from the CAD renders: docs/img/03-*.png -> docs/website/img/*.png.

Each render is 1600 x 1200 with its title and subtitle baked into the top band (hardware/cad/stcad/render.py,
caption()). The website shows the picture without that band, so the top 100 px are cut off: 1600 x 1100.
The pages put the picture on a light plate with mix-blend-mode: multiply, so its white ground takes the plate's
colour (#F3F3F1, Turned D118); at night a red filter turns it red on black.

Run after the "Phase 3 CAD build" renders:  python3 docs/website/tools/make_img.py
"""
import pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC, OUT = ROOT / "docs" / "img", ROOT / "docs" / "website" / "img"
PICS = {
    "hero.png": "03-three-quarter.png",
    "eq.png": "03-eq-mode.png",
    "nowedge.png": "03-no-wedge.png",
    "cartridge.png": "03-cartridge-exploded.png",
    "battery.png": "03-battery.png",
}
TOP = 100   # caption band, px

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for out, src in PICS.items():
        im = Image.open(SRC / src).convert("RGB")
        im = im.crop((0, TOP, im.width, im.height))
        im.save(OUT / out, optimize=True)
        print("wrote", out, im.size)
