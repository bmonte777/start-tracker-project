"""A routed board as a picture in the Turned look (D118): both faces side by side on the figure plate, copper in titanium
on a gunmetal board, pads in steel, silkscreen in panel white, the copper of named nets in bronze (power, FIG["power"]).

usage: python3 tools/board_picture.py <board-folder> <out.png> "<title>" ["<caption>"] [--power NET,NET,...]
Needs kicad-cli (KiCad 9) and rsvg-convert. Layers are exported one by one in black from kicad-cli, turned into masks
and coloured here, so the picture follows the style tokens and not KiCad's colour theme.
"""
import argparse
import os
import pathlib
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "style"))
import turned as T  # noqa: E402

ZOOM = 12           # px per mm before the figure scales it


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def mask(pcb, layers, tmp, name, mirror=False):
    svg = os.path.join(tmp, name + ".svg")
    png = os.path.join(tmp, name + ".png")
    cmd = ["kicad-cli", "pcb", "export", "svg", "--layers", layers + ",Edge.Cuts", "--mode-single", "--black-and-white",
           "--exclude-drawing-sheet", "--page-size-mode", "2", "-o", svg, pcb]
    if mirror:
        cmd.insert(4, "--mirror")
    subprocess.run(cmd, check=True, capture_output=True)
    subprocess.run(["rsvg-convert", "-d", str(ZOOM * 25.4), "-p", str(ZOOM * 25.4), "-o", png, svg], check=True, capture_output=True)
    a = np.asarray(Image.open(png).convert("RGBA"), dtype=float)
    dark = (1 - a[..., :3].mean(axis=2) / 255) * (a[..., 3] / 255)
    return dark


def power_board(pcb, nets, tmp):
    """A copy of the board with every track, zone and pad not on one of nets removed (for the bronze overlay)."""
    import pcbnew
    b = pcbnew.LoadBoard(pcb)
    keep = set(nets)
    zones = [z for z in b.Zones() if z.GetNetname() not in keep]      # read everything before the board changes
    tracks = [t for t in b.GetTracks() if t.GetNetname() not in keep]
    for item in zones + tracks:
        b.Remove(item)
    # through-hole pads keep their copper whatever their layer set says, so they go; list them all before any change
    drop = [(fp, p) for fp in list(b.GetFootprints()) for p in list(fp.Pads()) if p.GetNetname() not in keep]
    for fp, p in drop:
        fp.Remove(p)
    out = os.path.join(tmp, "power.kicad_pcb")
    b.Save(out)
    return out


def face(pcb, side, tmp, power_pcb=None):
    m = side == "B"
    edge = mask(pcb, "Edge.Cuts", tmp, f"edge{side}", m)
    cu = mask(pcb, f"{side}.Cu", tmp, f"cu{side}", m)
    pads = mask(pcb, f"{side}.Mask", tmp, f"mask{side}", m)
    silk = mask(pcb, f"{side}.SilkS", tmp, f"silk{side}", m)
    h, w = edge.shape
    # board area: fill the outline (flood from the corners stays outside)
    from scipy import ndimage
    inside = ndimage.binary_fill_holes(edge > 0.4)
    img = np.empty((h, w, 3))
    img[:] = hexrgb(T.FIG["bg"])
    board = inside.astype(float)[..., None]
    img = img * (1 - board) + hexrgb(T.DAY["gunmetal"]) * board
    for layer, colour, alpha in ((cu, "#4A4F56", 1.0), (pads, T.DAY["line"], 1.0)):
        a = np.clip(layer, 0, 1)[..., None] * alpha
        img = img * (1 - a) + hexrgb(colour) * a
    if power_pcb:
        pw = np.clip(mask(power_pcb, f"{side}.Cu", tmp, f"pw{side}", m), 0, 1)[..., None]
        img = img * (1 - pw) + hexrgb(T.FIG["power"]) * pw
        a = np.clip(pads * (pw[..., 0] > 0.5), 0, 1)[..., None]
        img = img * (1 - a) + hexrgb("#C9A46A") * a
    s = np.clip(silk, 0, 1)[..., None]
    img = img * (1 - s) + hexrgb(T.DAY["panel"]) * s
    e = np.clip(edge, 0, 1)[..., None]
    img = img * (1 - e) + hexrgb(T.DAY["titanium"]) * e
    # drilled holes: KiCad draws them white in the copper and mask exports, which reads as the plate behind
    return np.clip(img, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("out")
    ap.add_argument("title")
    ap.add_argument("caption", nargs="?", default="")
    ap.add_argument("--power", default="")
    a = ap.parse_args()
    folder = os.path.abspath(a.folder)
    pcb = [os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".kicad_pcb")][0]
    T.install_fonts()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T.mpl()
    with tempfile.TemporaryDirectory() as tmp:
        ppcb = power_board(pcb, [n for n in a.power.split(",") if n], tmp) if a.power else None
        front, back = face(pcb, "F", tmp, ppcb), face(pcb, "B", tmp, ppcb)
    h, w, _ = front.shape
    gap = int(w * 0.05)
    W_in = 12.0
    H_in = W_in * (h / (2 * w + gap)) + 1.45
    fig = plt.figure(figsize=(W_in, H_in), dpi=200)
    fig.patch.set_facecolor(T.FIG["bg"])
    top = 0.95 / H_in
    img_h = W_in * (h / (2 * w + gap)) / H_in
    for i, (im, lab) in enumerate(((front, "Front (top side, parts)"), (back, "Back (seen from below, mirrored)"))):
        x0 = i * (w + gap) / (2 * w + gap)
        ax = fig.add_axes([x0, 1 - top - img_h, w / (2 * w + gap), img_h])
        ax.imshow(im, interpolation="lanczos")
        ax.set_axis_off()
        fig.text(x0, 1 - top + 0.08 / H_in, lab, fontsize=9.5, color=T.DAY["muted"], ha="left", va="bottom")
    fig.text(0.0, 1 - 0.18 / H_in, a.title, fontsize=15, fontweight=600, color=T.DAY["ink"], ha="left", va="top")
    if a.caption:
        fig.text(0.0, 1 - top - img_h - 0.12 / H_in, a.caption, fontsize=8.5, color=T.DAY["muted"], ha="left", va="top", wrap=True)
    fig.savefig(a.out, facecolor=T.FIG["bg"], bbox_inches="tight", pad_inches=0.25)
    print(a.out)


if __name__ == "__main__":
    main()
