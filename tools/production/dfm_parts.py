"""Canopus - Phase 8, deliverable 2 (D122): production revisions of the parts that do not touch the reducers.

One entry per part in PARTS: the production builder (the P1 builder with prod=True), the process it is made for (D88,
D107), the DFM changes against the P1 revision, the GD&T (ISO 1101 / 5459, drawn by stcad.drawings) and the notes.
The P1 drawing set in hardware/drawings/ is not touched: P1 is built to its own revisions.

Writes, per part, in hardware/production/drawings/:
  <ID>-rev-<R>.pdf / .png     A4 drawing in Turned (D118), with the GD&T block and the datum symbols
  <ID>-rev-<R>.step           master geometry
  <ID>-rev-<R>-iso.png        isometric picture
and hardware/production/drawings/dfm-parts.json (what changed, mass before and after, process).

usage: python3 tools/production/dfm_parts.py [ID ...]      (all parts in PARTS when no ID is given)
"""
import json
import math
import os
import shutil
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))
from build123d import export_step  # noqa: E402
from stcad import params as P  # noqa: E402
from stcad import parts_struct as S  # noqa: E402
from stcad.core import PartDef  # noqa: E402

OUT = os.path.join(ROOT, "hardware", "production", "drawings")
DATE = "2026-12-08"

# ------------------------------------------------------------------------------------------------ ST-331 wedge top plate
_z0, _z1 = P.Z_UPPER_BOT, P.Z_UPPER_PLATE_TOP
_pins = [(P.WEDGE_PIN_R * math.cos(math.radians(a)), P.WEDGE_PIN_R * math.sin(math.radians(a))) for a in P.WEDGE_PIN_ANG]

ST331 = dict(
    id="ST-331", rev="D", p1_rev="C", name="Wedge top plate, production", material="6061",
    build=lambda: S.build_wedge_upper(prod=True), p1_build=lambda: S.build_wedge_upper(),
    process="CNC 6061-T6 at every volume (D88): 3-axis mill, four set-ups",
    finish="Bead-blasted, clear anodised 10 um; hinge bore and dowel holes masked or reamed after anodise",
    tol="ISO 2768-mK; GD&T as shown (ISO 8015)",
    dfm=[
        "Lightening pockets: every corner R3.2 minimum, so one 6 mm end mill cuts them at 6 mm depth (L/D 1). Rev C had "
        "sharp corners where the ribs meet; they could not be cut.",
        "Dowel holes 4 H7 through, not blind 6 deep: a blind press-fit hole traps air, and 8 mm of plate leaves no "
        "run-out for the reamer. The dowels still stand 4 mm proud.",
        "M5 side taps called out as 8 full thread on a 4.2 x 11 drill (rev C: 10, which a 11 mm drill cannot give).",
        "Set-ups and work-holding stated (notes 1-4), so every shop quotes the same plan.",
        "Unchanged: top face, dowel positions, centre hole, hinge axis, side taps. No other part changes; no stack-up row "
        "changes (S8 wedge dowels: E7 hole + slot in ST-303, pass).",
    ],
    notes=[
        "PRODUCTION REVISION D (P2 onward; D122). P1 is built to rev C (hardware/drawings/).",
        "Break all edges 0.3; no burr in the hinge bore. Set-ups and assembly: GD&T sheet (page 2).",
    ],
    make=[
        "Set-up 1: bottom face up, held on the +-Y sides in soft jaws: bottom face, 4 pockets, centre counterbore.",
        "Set-up 2: top face up on a sub-plate, located on the centre hole and a pocket rib, clamped through the centre hole: "
        "top face (A), dowel holes (B, C), outline, knuckle profile.",
        "Set-up 3: on the -X end, knuckle up: hinge bore 8 H7 (D), drilled and reamed in one pass through both lugs.",
        "Set-up 4: on each +-Y side: 2x M5 taps.",
        "After anodising: press the two dowels ST-333 from the top, 4.0 +-0.1 proud, Loctite 641.",
    ],
    datums=[
        ("A", "front", (-4.0, -P.WEDGE_W / 2, _z1), "Z", "top face, the head's seat"),
        ("B", "top", (_pins[0][0] + 2.0, _pins[0][1], _z1), "X", "dowel hole at 11.25 deg (axis)"),
        ("C", "top", (_pins[1][0] - 2.0, _pins[1][1], _z1), "-X", "dowel hole at 191.25 deg (axis)"),
        ("D", "front", (P.WEDGE_HINGE_X - 9.0, -P.WEDGE_W / 2, P.WEDGE_HINGE_Z), "-X", "hinge bore 8 H7 (axis)"),
    ],
    gdt=[
        dict(sym="flatness", tol="0.03", datums=[], feature="Top face A (the head stands on it)."),
        dict(sym="position", tol="0.05", dia=True, datums=["A"], feature="2x dowel holes 4 H7 (B, C) to each other, square to A."),
        dict(sym="position", tol="0.2", dia=True, datums=["A", "B", "C"], feature="Centre hole 10.2 and counterbore."),
        dict(sym="parallelism", tol="0.05", datums=["A"], feature="Hinge bore D over its 36.6 length (latitude zero)."),
        dict(sym="position", tol="0.1", dia=True, datums=["A", "B", "C"], feature="Hinge bore D: axis height and X."),
        dict(sym="position", tol="0.2", dia=True, datums=["A", "B", "C"], feature="4x M5 side taps (latitude arcs)."),
        dict(sym="parallelism", tol="0.05", datums=["A"], feature="Bottom face (rests on the ST-302 pads at latitude 0)."),
        dict(sym="profile", tol="0.3", datums=["A", "B", "C"], feature="Outline and knuckle; pockets: general tolerance."),
    ],
    color=(0.70, 0.71, 0.73),
)

PARTS = [ST331]


def build_one(e):
    from stcad import drawings as D
    pid, rev = e["id"], e["rev"]
    P.PART_REV[pid] = (rev, DATE)                       # this process only; the P1 set keeps its revision
    pd = PartDef(pid, e["name"], "machined", e["material"], 1, e["build"], finish=e["finish"], tol=e["tol"],
                 notes=e["notes"], group="3xx", color=e["color"], datums=e["datums"], gdt=e["gdt"], dfm=e["dfm"], make=e.get("make", []))
    shape = pd.get()
    pd.mass_kg = shape.volume / 1e6 * P.MAT[e["material"]]["rho"]
    m_p1 = e["p1_build"]().volume / 1e6 * P.MAT[e["material"]]["rho"]
    base = os.path.join(OUT, f"{pid}-rev-{rev}")
    export_step(shape, base + ".step")
    iso = D.iso_image(pd, base + "-iso.png")
    fn, _ = D.draw_part(pd, OUT, 1, 1, iso)
    shutil.move(fn, base + ".pdf")
    png = os.path.join(OUT, "png", f"{pid}.png")
    if os.path.exists(png):
        shutil.move(png, base + ".png")
    if os.path.exists(png[:-4] + "-2.png"):
        shutil.move(png[:-4] + "-2.png", base + "-2.png")
    bb = shape.bounding_box()
    print(f"{pid} rev {rev}: {pd.mass_kg * 1000:.1f} g (rev {e['p1_rev']} {m_p1 * 1000:.1f} g), {len(pd.features)} features, "
          f"{len(e['gdt'])} tolerance frames -> {base}.pdf")
    return dict(id=pid, rev=rev, p1_rev=e["p1_rev"], name=e["name"], process=e["process"], dfm=e["dfm"],
                mass_g=round(pd.mass_kg * 1000, 1), mass_p1_g=round(m_p1 * 1000, 1),
                size_mm=f"{bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}", gdt=len(e["gdt"]), datums=[d[0] for d in e["datums"]],
                files=[os.path.relpath(base + x, ROOT) for x in (".pdf", ".step", ".png", "-2.png")])


def main():
    want = [a for a in sys.argv[1:] if not a.startswith("-")]
    os.makedirs(OUT, exist_ok=True)
    js = os.path.join(OUT, "dfm-parts.json")
    done = json.load(open(js)) if os.path.exists(js) else {}
    for e in PARTS:
        if want and e["id"] not in want:
            continue
        done[e["id"]] = build_one(e)
    json.dump(dict(sorted(done.items())), open(js, "w"), indent=1)


if __name__ == "__main__":
    main()
