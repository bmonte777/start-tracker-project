"""Canopus - Phase 8: weight study for the wedge set against D91 (Q112; option A approved 8 Dec 2026 as D135).

D91: head alone <= 5.1 kg; the removable wedge adds <= 0.62 kg; head + wedge <= 5.75 kg.
Before this study the estimate was head 5.14 kg + wedge set 0.633 kg = 5.77 kg.

What it does:
  1. Builds the wedge set up part by part from the production drawings (hardware/production/drawings/dfm-parts.json)
     and the P1 joint table (hardware/cad/stcad/joints.py), and reconciles it with the P1 mass check
     (hardware/cad/out/checks.json, wedge_kg 0.619).
  2. Corrects three bookkeeping errors found on 8 Dec 2026 (no part changes):
       - the 3/8in-16 coin screw ST-332 is counted twice (as a modelled part, 12 g, and in the joint table, 14 g);
       - the hinge pin ST-304 is booked at 41 g; its drawing gives 31.3 g (8 h6 x 80, 303 stainless);
       - the thumb screws ST-306 / ST-308 / ST-309 are booked from a generic formula (8-9 g for M5); the catalogue
         (Accu SKT-M5-25-A1 / SKT-M5-16-A1, 'weight per 100 units' 1.87 / 1.67 kg, read 8 Dec 2026) gives 18.7 / 16.7 g.
  3. Compares three options (Q112):
       A  plastic-head knurled screws with stainless studs (Ganter GN 421-M5-25-NI, GN 421-M5-15-NI) for ST-306 and
          ST-308; ST-309 stays stainless DIN 464 M3 x 25. No drawing changes. (recommended; approved, D135)
       B  keep stainless knobs; take the 20 g out of the plates and the pin: cross ribs 5 -> 4 mm on ST-302 / ST-331,
          base ribs 4 -> 3 mm on ST-301 (masses from the CAD), titanium hinge pin.
       C  change nothing and restate D91 at the corrected figure.
  Option B's rib masses are computed from the build123d model (parts_struct, rib= arguments; the drawings keep 5 / 4).

Writes hardware/production/weight/weight-study.json, hardware/production/weight/README.md and docs/img/08-weight-study.png.

usage: python3 tools/production/weight_study.py [--check]
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))
sys.path.insert(0, os.path.join(ROOT, "tools", "style"))

OUT = os.path.join(ROOT, "hardware", "production", "weight")
FIG = os.path.join(ROOT, "docs", "img", "08-weight-study.png")
DATE = "2026-12-08"

P1_BOOKED_G = 619.0           # P1 mass check wedge_kg before D135 (checks.json of 8 Dec 2026, seventeenth session)
HEAD_KG = 5.14                 # head alone with component-set reducers and ST-313 rev D (docs/08-production.md)
D91_HEAD, D91_WEDGE, D91_TOTAL = 5.10, 0.62, 5.75

RHO_303, RHO_TI = 8.0, 4.43    # g/cm3: 303 stainless, Ti-6Al-4V
RHO_6061 = 2.70

# Catalogue masses, g per piece (source, read 8 Dec 2026)
CAT = {
    "DIN464-M5x25": (18.7, "Accu SKT-M5-25-A1: weight per 100 units 1.87 kg (marked discontinued, out of stock)",
                     "https://accu-components.com/us/knurled-thumb-screws-din-464/21252-SKT-M5-25-A1"),
    "DIN464-M5x16": (16.7, "Accu SKT-M5-16-A1: weight per 100 units 1.67 kg (marked discontinued, out of stock)",
                     "https://accu-components.com/us/knurled-thumb-screws-din-464/21250-SKT-M5-16-A1"),
    "DIN464-M3x25": (5.0, "estimate: scaled from Accu SKT-M4-10-A1 (8.66 g) to the M3 head 12 x 7.5 and a 25 mm stud",
                     "https://accu-components.com/us/knurled-thumb-screws-din-464/21240-SKT-M4-10-A1"),
    # GN 421: JW Winco lists 0.008 lb (3.6 g) without naming the size; Ganter lists 4 g for GN 421.10 M5. The study
    # uses upper estimates: PA knob d4 19 x h 14, hollow (about 2.0 cm3 x 1.14) + stainless stud M5 of l + 10 mm.
    "GN421-M5-25-NI": (6.0, "upper estimate; JW Winco lists 3.6 g (size not named), Ganter GN 421.10 M5 4 g",
                       "https://www.jwwinco.com/en-us/products/2.2-Tensioning-clamping-with-handles/Knurled-screws-nuts/"
                       "GN-421-Nylon-Plastic-Hollow-Knurled-Knobs-with-Stainless-Steel-Threaded-Stud"),
    "GN421-M5-15-NI": (5.0, "upper estimate; as above", ""),
}
GN421_USD = (1.96, 1.47)       # JW Winco, stainless stud, 1-99 / 500+ (read 8 Dec 2026)
USD_EUR = 0.91


# The wedge joints and the screw formula as booked before D135 (joints.py before 8 Dec 2026), frozen here so the
# study keeps showing what it found; joints.py now carries the catalogue masses.
BOOKED_JOINTS = [
    ("Base ST-301 to wedge lower plate ST-302 (azimuth lock)", "ISO 7380", "M5", 12, 2),
    ("Azimuth fine-adjust push screws ST-306", "thumb", "M5", 25, 2),
    ("Latitude arcs ST-305 to wedge top plate ST-331", "ISO 7380", "M5", 12, 4),
    ("Hinge pin ST-304 retaining screws", "ISO 7380", "M3", 6, 2),
    ("Latitude clamp knobs ST-308", "thumb", "M5", 16, 2),
    ("Latitude tangent screw ST-309 (D38)", "thumb", "M3", 25, 1),
    ("Head onto the wedge top plate ST-331 (D39)", "coin", "3/8", 10, 1),
]


def _booked_screw_g(size, length, std):
    d = {"M3": 3.0, "M4": 4.0, "M5": 5.0}.get(size, 0)
    if not d:
        return 14.0 if size == "3/8" else 4.0
    shank = 3.1416 / 4 * (d * 0.9) ** 2 * length * 7.9e-3
    head = {"ISO 4762": {"M3": 0.45, "M4": 1.0, "M5": 1.7}, "ISO 7380": {"M3": 0.35, "M4": 0.8, "M5": 1.4},
            "thumb": {"M3": 2.0, "M5": 6.0}}.get(std, {}).get(size, 1.0)
    return shank + head


def wedge_parts():
    """The wedge set (leaves with the wedge, D39), production revisions, as booked before this study."""
    from stcad import joints as J
    dfm = json.load(open(os.path.join(ROOT, "hardware", "production", "drawings", "dfm-parts.json")))
    m = {p["id"]: p["mass_g"] for p in dfm["parts"]} if isinstance(dfm, dict) and "parts" in dfm else \
        {k: v["mass_g"] for k, v in dfm.items() if isinstance(v, dict) and "mass_g" in v}
    rows = [
        ("ST-301", "Base plate rev D", 1, m["ST-301"], "drawing"),
        ("ST-302", "Wedge lower plate rev D", 1, m["ST-302"], "drawing"),
        ("ST-331", "Wedge top plate rev D", 1, m["ST-331"], "drawing"),
        ("ST-305", "Latitude arc rev D", 2, m["ST-305"], "drawing"),
        ("ST-304", "Hinge pin", 1, 41.0, "assembly.py (hard-coded 0.041 kg)"),
        ("ST-307", "3/8in-16 bushing (base)", 1, 6.0, "assembly.py"),
        ("ST-333", "Dowel 4 m6 x 10", 2, 1.0, "assembly.py"),
        ("ST-332", "Wedge coin screw 3/8in-16 x 10 (modelled part)", 1, 12.0, "assembly.py"),
    ]
    for (j, std, size, L, qty) in BOOKED_JOINTS:
        rows.append(("joint", f"{j}: {std} {size} x {L}", qty, round(_booked_screw_g(size, L, std), 2), "joints.py formula"))
    wg = sum({"M3": 0.1, "M4": 0.3, "M5": 0.45}[sz] * q for _, sz, q, use in J.WASHERS if use in J.WEDGE_WASHERS)
    rows.append(("washers", "Washers (hinge pin ends, azimuth lock)", 1, round(wg, 2), "joints.py"))
    return rows


def total(rows):
    return sum(q * g for (_i, _n, q, g, _s) in rows)


def rib_masses():
    from stcad import parts_struct as S
    g = lambda sh: sh.volume * RHO_6061 / 1000.0  # noqa: E731
    return {
        "ST-302": (g(S.build_wedge_lower(prod=True)), g(S.build_wedge_lower(prod=True, rib=4.0))),
        "ST-331": (g(S.build_wedge_upper(prod=True)), g(S.build_wedge_upper(prod=True, rib=4.0))),
        "ST-301": (g(S.build_base(prod=True)), g(S.build_base(prod=True, rib_w=3.0))),
    }


def study():
    rows = wedge_parts()
    booked = total(rows)
    checks = json.load(open(os.path.join(ROOT, "hardware", "cad", "out", "checks.json")))["mass"]
    p1_wedge = checks["wedge_kg"] * 1000        # P1 mass check now (after D135 was applied to joints.py / assembly.py)

    pin_g = next(g for (i, _n, _q, g, _s) in rows if i == "ST-304")
    pin_drawing = 31.34
    coin_joint = next(g * q for (i, n, q, g, _s) in rows if i == "joint" and "coin" in n)
    thumbs = {k: next(g for (i, n, q, g, _s) in rows if i == "joint" and k in n)
              for k in ("ST-306", "ST-308", "ST-309")}
    corr = [
        ("Coin screw ST-332 counted twice (part 12 g and joint table 14 g)", -coin_joint),
        ("Hinge pin ST-304: 41 g booked, 31.3 g on its drawing", pin_drawing - pin_g),
        ("Thumb screws ST-306 x 2: catalogue 18.7 g each (booked %.1f)" % thumbs["ST-306"], 2 * (CAT["DIN464-M5x25"][0] - thumbs["ST-306"])),
        ("Clamp knobs ST-308 x 2: catalogue 16.7 g each (booked %.1f)" % thumbs["ST-308"], 2 * (CAT["DIN464-M5x16"][0] - thumbs["ST-308"])),
        ("Tangent screw ST-309: about 5.0 g (booked %.1f)" % thumbs["ST-309"], CAT["DIN464-M3x25"][0] - thumbs["ST-309"]),
    ]
    corrected = booked + sum(d for _t, d in corr)

    ribs = rib_masses()
    opt_a = [
        ("ST-306 x 2: GN 421-M5-25-NI instead of DIN 464 M5 x 25", 2 * (CAT["GN421-M5-25-NI"][0] - CAT["DIN464-M5x25"][0])),
        ("ST-308 x 2: GN 421-M5-15-NI instead of DIN 464 M5 x 16", 2 * (CAT["GN421-M5-15-NI"][0] - CAT["DIN464-M5x16"][0])),
    ]
    opt_b = [
        ("ST-302 cross ribs 5 -> 4 mm (CAD)", ribs["ST-302"][1] - ribs["ST-302"][0]),
        ("ST-331 cross ribs 5 -> 4 mm (CAD)", ribs["ST-331"][1] - ribs["ST-331"][0]),
        ("ST-301 radial ribs 4 -> 3 mm (CAD)", ribs["ST-301"][1] - ribs["ST-301"][0]),
        ("ST-304 in Ti-6Al-4V instead of 303", pin_drawing * (RHO_TI / RHO_303 - 1)),
    ]
    a = corrected + sum(d for _t, d in opt_a)
    b = corrected + sum(d for _t, d in opt_b)

    def res(w):
        return dict(wedge_g=round(w, 1), head_plus_wedge_kg=round(HEAD_KG + w / 1000, 3),
                    margin_g=round((D91_TOTAL - HEAD_KG) * 1000 - w, 1), wedge_ok=w <= D91_WEDGE * 1000,
                    total_ok=HEAD_KG + w / 1000 <= D91_TOTAL + 1e-9)

    gn_eur = [round(u * USD_EUR, 2) for u in GN421_USD]
    from stcad import bom as B  # noqa: F401  (prices of the booked knobs come from the parts list)
    cost = dict(gn421_eur_each=gn_eur,
                booked_eur_each_at_100_500_1000={"ST-306": [0.70, 0.47, 0.40], "ST-308": [0.60, 0.41, 0.35]},
                delta_eur_per_head_at_catalogue_price=round(4 * gn_eur[1] - 2 * 0.40 - 2 * 0.35, 2),
                note="GN 421-NI at JW Winco's 500+ price against the parts-list estimates at 1,000; the booked "
                     "stainless estimates are themselves unquoted. A production 'GN 421-NI or equal' quote should be lower.")
    return dict(date=DATE, d91=dict(head=D91_HEAD, wedge=D91_WEDGE, total=D91_TOTAL), head_kg=HEAD_KG,
                p1_check_wedge_g=P1_BOOKED_G, p1_check_wedge_g_after_d135=round(p1_wedge, 1),
                rows=[dict(id=i, name=n, qty=q, g_each=g, source=s) for (i, n, q, g, s) in rows],
                booked=res(booked), corrections=[dict(what=t, g=round(d, 1)) for t, d in corr],
                corrected=res(corrected),
                option_a=dict(changes=[dict(what=t, g=round(d, 1)) for t, d in opt_a], **res(a)),
                option_b=dict(changes=[dict(what=t, g=round(d, 1)) for t, d in opt_b], **res(b)),
                option_c=dict(changes=[dict(what="Restate D91 as head + wedge <= %.2f kg" % (HEAD_KG + corrected / 1000), g=0.0)],
                              **res(corrected)),
                ribs_cad_g={k: [round(v[0], 1), round(v[1], 1)] for k, v in ribs.items()},
                catalogue={k: dict(g=v[0], source=v[1], url=v[2]) for k, v in CAT.items()},
                cost=cost)


def figure(r):
    import turned as T
    plt = T.mpl()
    labels = ["Booked\n(before)", "Corrected\n(same parts)", "A: GN 421\nknobs", "B: ribs +\nTi pin", "C: restate\nD91"]
    keys = ["booked", "corrected", "option_a", "option_b", "option_c"]
    vals = [r[k]["head_plus_wedge_kg"] for k in keys]
    fig, ax = plt.subplots(figsize=(6.8, 3.0))
    cols = [T.SERIES[2], T.SERIES[0], T.SERIES[1], T.SERIES[0], T.SERIES[0]]
    ax.bar(range(5), [v - 5.6 for v in vals], bottom=5.6, color=cols, width=0.6)
    ax.axhline(D91_TOTAL, color=T.DAY["bad"], lw=1.0, ls="--")
    ax.set_xlim(-0.5, 5.5)
    ax.text(5.45, D91_TOTAL + 0.002, "D91 limit\n5.75 kg", ha="right", va="bottom", fontsize=8, color=T.DAY["bad"])
    for i, v in enumerate(vals):
        ax.text(i, v + 0.003, f"{v:.3f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(range(5), labels)
    ax.set_ylim(5.68, 5.81)
    ax.set_ylabel("head + wedge, kg")
    ax.set_title("Wedge set against D91 (head 5.14 kg)")
    fig.tight_layout()
    fig.savefig(FIG)
    plt.close(fig)


def readme(r):
    def tbl(changes):
        return "\n".join(f"| {c['what']} | {c['g']:+.1f} |" for c in changes)
    L = [
        "# Weight study: the wedge set against D91 (Q112 → D135, option A approved)",
        "",
        f"{DATE} · Canopus Phase 8 · built by `tools/production/weight_study.py` (rerun it after any wedge part changes).",
        "",
        "D91 allows the head 5.1 kg, the removable wedge 0.62 kg more, 5.75 kg together. Before this study the estimate "
        f"was head **{HEAD_KG:.2f} kg** + wedge set **{r['booked']['wedge_g'] / 1000:.3f} kg** = "
        f"**{r['booked']['head_plus_wedge_kg']:.2f} kg**. The head alone (40 g over) waits for the CNC cartridge housings "
        "(they need the reducer drawings); this study is about the wedge set only, and changes no drawing.",
        "",
        "![Head plus wedge for each option](../../../docs/img/08-weight-study.png)",
        "",
        "## 1. The wedge set, part by part",
        "",
        "| Part | Qty | g each | Source |",
        "| --- | --- | --- | --- |",
    ]
    for x in r["rows"]:
        L.append(f"| {x['id'] if x['id'] not in ('joint', 'washers') else ''} {x['name']} | {x['qty']} | {x['g_each']:.1f} | {x['source']} |")
    L += [
        f"| **Total as booked** | | **{r['booked']['wedge_g']:.1f}** | P1 check {r['p1_check_wedge_g']:.0f} g + rev D drawings |",
        "",
        "## 2. Three bookkeeping errors (no part changes)",
        "",
        "| Correction | g |",
        "| --- | --- |",
        tbl(r["corrections"]),
        f"| **Wedge set, corrected** | **{r['corrected']['wedge_g']:.1f}** |",
        "",
        f"So the real figure is worse: head + wedge **{r['corrected']['head_plus_wedge_kg']:.3f} kg**, "
        f"{-r['corrected']['margin_g']:.0f} g over 5.75 kg. The stainless DIN 464 thumb screws are much heavier than the "
        "formula assumed (a 20 mm solid stainless head).",
        "",
        "**Also found:** Accu, the P1 source for ST-306/308/309 on the shopping list, marks its whole stainless DIN 464 range "
        "discontinued and out of stock (8 Dec 2026). P1 needs a new source either way.",
        "",
        "## 3. Options (Q112)",
        "",
        "**A. Plastic-head knurled screws with stainless studs for ST-306 and ST-308 (recommended).** Ganter GN 421, "
        "black polyamide knob d4 19 × h 14, stud AISI 304 (suffix NI); M5 lengths 10, 15, 20, 25. "
        "ST-306: GN 421-M5-25-NI (same length). ST-308: GN 421-M5-15-NI (no 16 mm; 15 still passes the 7 mm tower and "
        "reaches the arc, the knob stands 8 mm off instead of 9). ST-309 stays stainless DIN 464 M3 × 25. "
        "The knob is the same diameter as DIN 464 M5 (19 vs 20 mm), so hand torque, and the clamp force, stay the same. "
        "The knob is 2.5 mm taller (14 vs 11.5).",
        "",
        "| Change | g |",
        "| --- | --- |",
        tbl(r["option_a"]["changes"]),
        f"| **Wedge set** | **{r['option_a']['wedge_g']:.1f}** |",
        "",
        f"Head + wedge **{r['option_a']['head_plus_wedge_kg']:.3f} kg**, {r['option_a']['margin_g']:.0f} g under 5.75; "
        f"the wedge alone {r['option_a']['wedge_g'] / 1000:.3f} kg, inside D91's 0.62. Cost: GN 421-NI is USD "
        f"{GN421_USD[0]:.2f} each (1–99) and USD {GN421_USD[1]:.2f} (500+) at JW Winco; at most "
        f"**+EUR {r['cost']['delta_eur_per_head_at_catalogue_price']:.2f} per head** against the parts-list estimates "
        "(which were never quoted). P1 check: clamp the latitude with payload P5 and leave it an hour (no creep).",
        "",
        "**B. Keep stainless knobs; thin the plates and change the pin.**",
        "",
        "| Change | g |",
        "| --- | --- |",
        tbl(r["option_b"]["changes"]),
        f"| **Wedge set** | **{r['option_b']['wedge_g']:.1f}** |",
        "",
        f"Head + wedge **{r['option_b']['head_plus_wedge_kg']:.3f} kg**: still {-r['option_b']['margin_g']:.0f} g over, "
        "with less stiff plates (the ribs carry the rest pads) and a titanium pin at several euros. Not recommended.",
        "",
        f"**C. Change nothing; restate D91 at {r['option_c']['head_plus_wedge_kg']:.2f} kg.** Possible, but option A costs "
        "little and also solves P1's sourcing problem.",
        "",
        "## 4. What happens on approval",
        "",
        "- Parts list, cost model and P2 order plan: ST-306 / ST-308 become GN 421-M5-25-NI / GN 421-M5-15-NI; P1 "
        "shopping list the same, from Ganter's shop or a Ganter dealer (JW Winco in the US).",
        "- Joint table and P1 mass check: the three corrections and the catalogue masses go into `stcad/joints.py` and "
        "`stcad/assembly.py`, and the mass check is rerun (the Phase 3 figures move by the same grams).",
        "- No drawing changes: the taps, slots and towers stay as drawn.",
        "",
        "## 5. Applied (D135, 8 Dec 2026)",
        "",
        "Bruno approved option A. `stcad/joints.py` now carries catalogue masses for GN 421-M5-25-NI (6.0 g), "
        "GN 421-M5-15-NI (5.0 g) and DIN 464 M3 × 20 stainless for ST-309 (5.0 g; M3 × 25 is not stocked in stainless, Q113 pending), and the coin-screw joint adds nothing (ST-332 is a modelled "
        "part); `stcad/assembly.py` books the hinge pin at 31.3 g. The P1 mass check (rev C wedge parts) moved from "
        f"**{r['p1_check_wedge_g']:.0f} g** to **{r['p1_check_wedge_g_after_d135']:.0f} g**; with the rev D drawings the "
        f"production wedge set is **{r['option_a']['wedge_g']:.1f} g** and head + wedge **{r['option_a']['head_plus_wedge_kg']:.3f} kg**. "
        "Parts list, cost model and P2 order plan carry GN 421-NI at JW Winco's list price. P1 check: clamp the latitude "
        "with payload P5 and leave it an hour; no creep (docs/07-prototype.md, P1 check P1-W1).",
        "",
        "Sources (read 8 Dec 2026): "
        "[Accu M5 × 25](https://accu-components.com/us/knurled-thumb-screws-din-464/21252-SKT-M5-25-A1), "
        "[Accu M5 × 16](https://accu-components.com/us/knurled-thumb-screws-din-464/21250-SKT-M5-16-A1), "
        "[JW Winco GN 421 stainless stud](" + CAT["GN421-M5-25-NI"][2] + "), "
        "[Ganter GN 421](https://www.ganternorm.com/en/products/2.2-Tensioning-clamping-withknobs/Knurled-screws-Knurled-nuts/"
        "GN-421-Knurled-Screws-Plastic-Threaded-Stud-Stainless-Steel).",
        "",
    ]
    return "\n".join(L)


def main():
    r = study()
    os.makedirs(OUT, exist_ok=True)
    json.dump(r, open(os.path.join(OUT, "weight-study.json"), "w"), indent=1)
    open(os.path.join(OUT, "README.md"), "w").write(readme(r))
    figure(r)
    ok = True
    if "--check" in sys.argv:
        # the booked total must reproduce the documented 0.633 kg (P1 check + rev D deltas)
        ok &= abs(r["booked"]["wedge_g"] - 633) < 2.0
        # after D135 the P1 check must have moved by the corrections and option A, on the P1 (rev C) parts
        exp = P1_BOOKED_G + sum(c["g"] for c in r["corrections"]) + sum(c["g"] for c in r["option_a"]["changes"])
        ok &= abs(r["p1_check_wedge_g_after_d135"] - exp) < 2.0
        ok &= r["option_a"]["total_ok"] and r["option_a"]["wedge_ok"]
        ok &= not r["corrected"]["total_ok"]
        print("check", "ok" if ok else "FAILED")
    print(json.dumps({k: r[k] for k in ("booked", "corrected", "option_a", "option_b")}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
