"""Renders for the P0 build guide (docs/guides/p0-build-guide.html) in the Turned style (D118).

Two assembly pictures of the guide show a new part highlighted: assembly steps 3 (azimuth body over the cartridge)
and 4 (head base plate ST-303 on the reducer output flange, seen from below). This script renders both with stcad,
violet highlight #5B3F9E and the step badge, writes them as JPEG to docs/guides/img/ and puts them into the guide
in place of the embedded pictures (found by their alt text).

Needs the CAD toolchain (build123d, numba, pillow), as the "Phase 3 CAD build" workflow installs it.
Run from the repository root:  python tools/guides/build_guide_renders.py [--no-embed]
"""
import base64, io, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))

from stcad import assembly as A, scenes as S, render as R  # noqa: E402

GUIDE = os.path.join(ROOT, "docs", "guides", "p0-build-guide.html")
OUT = os.path.join(ROOT, "docs", "guides", "img")
W, H = 1100, 825          # size of the pictures the guide had before
STEP_TITLES = {3: "Azimuth cartridge into the body", 4: "Head base plate onto the azimuth output"}
# picture file -> (step, start of the alt text that finds it in the guide)
PICS = {
    "step-03-body-over-cartridge.jpg": (3, "The azimuth body in "),
    "step-04-head-base-plate.jpg": (4, "Underside of the body with the head base plate"),
}


def render_step(k):
    """Same scene, view and framing as scenes.step_images() for steps 3 and 4."""
    Hm = A.HOME
    if k == 4:   # the head base plate sits under the body: head without the wedge, from below
        ms = S.scene(Hm, filt=lambda it: S.step_of(it) in (2, 3, 4), highlight=lambda it: S.step_of(it) == 4)
        az, el = -50, -28
    else:
        ms = S.scene(Hm, filt=lambda it: S.step_of(it) <= k, highlight=lambda it: S.step_of(it) == k)
        az, el = -50, 24
    im, _ = R.render(ms, az, el, W, H)
    R.badge(im, k, STEP_TITLES[k], "New parts in violet")
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    html = open(GUIDE, encoding="utf-8").read() if "--no-embed" not in sys.argv else None
    for name, (k, alt) in PICS.items():
        im = render_step(k).convert("RGB")
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=86, optimize=True, progressive=True)
        data = buf.getvalue()
        open(os.path.join(OUT, name), "wb").write(data)
        print("wrote", name, im.size, len(data), "bytes")
        if html is not None:
            pat = re.compile(r'(<img src="data:image/jpeg;base64,)[A-Za-z0-9+/=]+(" alt="' + re.escape(alt) + ')')
            html, n = pat.subn(lambda m: m.group(1) + base64.b64encode(data).decode() + m.group(2), html)
            if n != 1:
                sys.exit(f"{name}: expected one picture with alt text starting '{alt}', found {n}")
    if html is not None:
        open(GUIDE, "w", encoding="utf-8").write(html)
        print("embedded in", os.path.relpath(GUIDE, ROOT))


if __name__ == "__main__":
    main()
