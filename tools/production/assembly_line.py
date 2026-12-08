"""Canopus assembly line and end-of-line test: stations, operations, standard times, line balance (Phase 8 deliverable 8).

Two people in Portugal (D92): Bruno and one helper, from kits of finished parts and boards. Every screw count comes
from the CAD joint table (hardware/cad/stcad/joints.py, the same table that builds the parts list and the P1 assembly
steps); the end-of-line test time comes from the simulator run of the factory-test mode
(firmware/tests/unit_results.txt, test factory_full_pass_new_head). Standard times are estimates (basis in TIMES) until
the P1 build times each step ("Numbers pending P1", row 16).

Writes:
  hardware/production/assembly/operations.csv   every operation: station, who, count, seconds each, minutes
  hardware/production/assembly/stations.csv     station totals, operator and machine time
  hardware/production/assembly/line.json        summary read by tools/production/cost_model.py (labour hours)
  hardware/production/assembly/eol-limits.csv   the end-of-line limits, read from the firmware (FACTORY_LIMITS)
  docs/img/08-line-balance.png                  minutes per head by station and person

usage: python3 tools/production/assembly_line.py [--check]     (--check: self-test only, writes nothing)
"""
import csv
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "hardware", "production", "assembly")
sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))

# ------------------------------------------------------------------------------------------------ standard times
# Seconds per element. Basis: MTM-style element times for bench assembly with hand tools, rounded up; my estimates,
# to be replaced by the P1 build stopwatch times. "screw" = pick, start, run down and torque one screw with a preset
# torque screwdriver; Loctite and a final criss-cross pass are added on top.
TIMES = {
    "screw": (14, "pick, start, run down, torque one screw (preset torque screwdriver)"),
    "screw_thumb": (8, "thumb screw or knob, finger tight"),
    "loctite": (3, "one drop of Loctite 243 on a screw"),
    "pattern": (2, "final criss-cross pass, per screw"),
    "press": (40, "press-fit with the arbor press, Loctite 638 where used (bushing, dowel)"),
    "insert": (10, "brass heat-set insert in an MJF part, insert press with a depth stop"),
    "component_set": (420, "strain-wave component set + crossed-roller bearing into the CNC housing, greased (D87); per cartridge"),
    "belt": (90, "fit belt, set tension to 290 Hz (285 Hz on a 202 mm belt, D132) with the tuner app, lock the plate"),
    "harness": (120, "route one axis harness through the guides, mate both ends"),
    "connector": (6, "mate one board connector"),
    "gasket": (30, "fit one flat or cord gasket"),
    "oring": (20, "fit one O-ring"),
    "rtv_bead": (30, "one bead of neutral-cure RTV silicone round the pack connector window (D129); cures on the rack"),
    "overlay": (15, "clean with IPA, peel and stick the window overlay, roller 10 s (D130)"),
    "label": (20, "print and fit one label (serial, QR)"),
    "flash": (60, "connect USB, start the station script: checks both chips' versions (written on the jig) and writes the serial"),
    "inspect": (60, "visual check against the step picture"),
    "kit_check": (300, "open the kit, scan every bag against the list, report shortages"),
    "cell_check": (10, "cell voltage and resistance check, one cell"),
    "spot_weld": (5, "one spot weld (nickel strip)"),
    "solder_joint": (20, "one hand-soldered joint (pack board to strip)"),
    "pack_gauge": (120, "pack gauge: golden image, serial, voltage/current/temperature calibration, seal (EV2400 + TI software, D109)"),
    "pack_test_op": (120, "pack on the charger/tester, read the gauge, label; machine time runs in parallel"),
    "box": (420, "foam, head, wedge, pack, charger lead, quick guide, box, label (deliverable 10)"),
    "eol_connect": (120, "head on the test stand, charger and test plugs in, start the test with the serial"),
    "eol_prompts": (150, "answer the six operator prompts (buttons, display, LED, port B, shutter, radio)"),
    "eol_close": (60, "save the report, disconnect, pass label or rework tag"),
    "board_501": (45, "mainboard on jig ST-931: scan, lay in, close, start; out to the pass tray (about 3 min machine time runs on)"),
    "board_520": (20, "cartridge board on jig ST-932: lay in, close, turn the magnet spindle once when asked, out"),
    "board_602": (25, "battery board on jig ST-933: lay in, close, start, out"),
    "loaded_check": (120, "loaded sample check (D111): start the preset, fit the payload dummy, slide the mass at the prompt, take it off, save"),
}
LOADED_SHARE = 1 / 25                  # D111: 1 head in 25 at P2 and the first 100 (1 in 50 later; costed at 1 in 25)
ALLOWANCE = 0.15                       # personal, fatigue and delay allowance on operator time
LEARNING = {100: 1.30, 500: 1.00, 1000: 0.90}   # first 100 heads slower; at 1,000 fixtures and an electric driver
HOURS_PER_DAY = 7.0
WORK_DAYS = 220

# Stations: (id, name, who). Two people; machine time (test, pack charge) runs while they do other work. Bruno takes
# the precision work (reducer component sets, belts), electronics and the test; the helper the inserts, packs, head
# mechanics and boxing. This balances the two at about 72 min each.
STATIONS = [
    ("S1", "Kit check, inserts, battery packs", "helper"),
    ("S2", "Cartridges (three axes)", "Bruno"),
    ("S3", "Head mechanics: body, tower, arm, roll, wedge", "helper"),
    ("S4", "Electronics, covers, firmware", "Bruno"),
    ("S5", "End-of-line test (factory-test mode)", "Bruno"),
    ("S6", "Box and ship", "helper"),
]

# P1 assembly steps (docs/03-mechanical-design.md) -> station
STEP_STATION = {1: "S3", 2: "S2", 3: "S3", 4: "S3", 5: "S3", 6: "S3", 7: "S3", 8: "S3", 9: "S4", 10: "S1"}

# Joints whose screws go into heat-set inserts that we fit (the MJF body and tower, D88). Moulded parts come with
# ultrasonic inserts from the moulder; the CNC cartridge housings and the arm are tapped.
INSERT_JOINTS = ("Azimuth cartridge to body floor", "Cable guides ST-320 to body", "Altitude cartridge to tower wall",
                 "Bumpers ST-322 to tower", "Cable guides ST-320 to tower", "Tower to body", "Bezel ST-315 to body",
                 "Head-side blade connector ST-609", "Top cover ST-319 to body")


def joint_ops():
    """Operations from the CAD joint table: one row per joint, seconds from TIMES."""
    from stcad import joints
    ops, inserts = [], {"M3": 0, "M4": 0, "M5": 0}
    for j in joints.JOINTS:
        step, name, kind, size, _length, n, _into, _torque, glue, note = j
        st = STEP_STATION[step]
        if kind == "-":                                   # press fits
            ops.append((st, f"Step {step}: {name}", "press", n))
            continue
        el = "screw_thumb" if kind in ("thumb", "GN 421", "coin") else "screw"
        sec = TIMES[el][0] + (TIMES["loctite"][0] if glue == "243" else 0) + (TIMES["pattern"][0] if "criss-cross" in note else 0)
        ops.append((st, f"Step {step}: {name}", (el, sec), n))
        if any(name.startswith(k) for k in INSERT_JOINTS) and size in inserts:
            inserts[size] += n
    return ops, inserts


def operations():
    ops, inserts = joint_ops()
    extra = [
        ("S1", "Kit check (head kit, board kit, fastener kit)", "kit_check", 1),
        ("S1", f"Heat-set inserts into body and tower ({inserts['M3']} M3, {inserts['M4']} M4, {inserts['M5']} M5)", "insert",
         sum(inserts.values())),
        ("S1", "Board test and programming: mainboard on ST-931 (D113)", "board_501", 1),
        ("S1", "Board test: three cartridge boards on ST-932 (D113)", "board_520", 3),
        ("S1", "Board test: battery board on ST-933 (D113)", "board_602", 1),
        ("S1", "Battery pack: check cells", "cell_check", 4),
        ("S1", "Battery pack: spot-weld nickel strips (2S2P)", "spot_weld", 16),
        ("S1", "Battery pack: solder the pack board to the strips", "solder_joint", 5),
        ("S1", "Battery pack: program and calibrate the gauge", "pack_gauge", 1),
        ("S1", "Battery pack: connector into its window, RTV bead ST-614 (D129)", "rtv_bead", 1),
        ("S1", "Battery pack: shell gasket ST-610 (D129)", "gasket", 1),
        ("S1", "Battery pack: window overlay ST-613 (D130)", "overlay", 1),
        ("S1", "Battery pack: charge, gauge check, label (operator part)", "pack_test_op", 1),
        ("S2", "Component set + crossed-roller bearing into each CNC housing (D87)", "component_set", 3),
        ("S2", "Belts: fit and tension, three axes", "belt", 3),
        ("S2", "Cartridge check: turn by hand, look at the encoder gap", "inspect", 3),
        ("S3", "Tower gasket ST-323", "gasket", 1),
        ("S3", "Roll enclosure gasket ST-328 and O-ring ST-329", "gasket", 1),
        ("S3", "Roll enclosure O-ring ST-329", "oring", 1),
        ("S3", "Axis harnesses: route and mate (three axes)", "harness", 3),
        ("S3", "Visual check, steps 3-8", "inspect", 2),
        ("S4", "Bezel gasket ST-327, battery door gasket ST-325 (D128), top cover gasket ST-324", "gasket", 3),
        ("S4", "Mainboard connectors (three axes, battery, GNSS, display)", "connector", 8),
        ("S4", "USB-C gaskets USBTJ-04 on J3/J4 (D105)", "oring", 2),
        ("S4", "Firmware: version check and the serial number, station script", "flash", 1),
        ("S4", "Serial and QR labels", "label", 2),
        ("S5", "End-of-line test: set up and start", "eol_connect", 1),
        ("S5", "End-of-line test: operator prompts", "eol_prompts", 1),
        ("S5", "End-of-line test: report, labels, disconnect", "eol_close", 1),
        ("S5", "Loaded sample check with the payload dummy, 1 head in 25 (D111)", "loaded_check", LOADED_SHARE),
        ("S6", "Box: foam, head, wedge, pack, lead, quick guide, label", "box", 1),
    ]
    rows = []
    for st, name, el, n in ops + extra:
        if isinstance(el, tuple):
            el, sec = el
        else:
            sec = TIMES[el][0]
        rows.append(dict(station=st, operation=name, element=el, count=round(n, 3), sec_each=sec, minutes=round(n * sec / 60, 2)))
    return rows, inserts


def eol_machine_minutes():
    """Automatic part of the end-of-line test, from the simulator run (head time, prompts answered at once)."""
    txt = open(os.path.join(ROOT, "firmware", "tests", "unit_results.txt"), encoding="utf-8").read()
    m = re.search(r"factory_full_pass_new_head.*?total ([0-9.]+) s", txt, re.S)
    steps = dict(re.findall(r"step (\w+)\s+([0-9.]+) s", txt[txt.index("factory_full_pass_new_head"):]))
    return float(m.group(1)) / 60.0, {k: float(v) for k, v in steps.items()}


def loaded_machine_minutes():
    """Head time of the loaded sample check (D111), from the simulator run (test factory_loaded_sample_check_passes)."""
    txt = open(os.path.join(ROOT, "firmware", "tests", "unit_results.txt"), encoding="utf-8").read()
    m = re.search(r"factory_loaded_sample_check_passes.*?head time ([0-9.]+) min", txt, re.S)
    return float(m.group(1))


def eol_limits():
    """FACTORY_LIMITS from firmware/esp32s3/components/st_proto/factory.cpp (the firmware is the source)."""
    src = open(os.path.join(ROOT, "firmware", "esp32s3", "components", "st_proto", "factory.cpp"), encoding="utf-8").read()
    pat = r'\{"([a-z_.0-9]+)", ([-0-9.NA]+), ([-0-9.NA]+), "([^"]*)", "((?:[^"\\]|\\.)*)", (true|false), (true|false)\}'
    out = []
    for key, lo, hi, unit, source, pend, rec in re.findall(pat, src):
        out.append(dict(key=key, lo="" if lo == "NAN" else lo, hi="" if hi == "NAN" else hi, unit=unit,
                        source=source.replace('\\"', "\u2033"), pending_p1="yes" if pend == "true" else "",
                        record_only="yes" if rec == "true" else ""))
    return out


def summary(rows):
    who = {s[0]: s[2] for s in STATIONS}
    per_st = {s[0]: 0.0 for s in STATIONS}
    for r in rows:
        per_st[r["station"]] += r["minutes"]
    eol_min, eol_steps = eol_machine_minutes()
    pack_machine_min = 90.0          # charge to storage voltage and gauge check on the charger rack (est.)
    person = {"Bruno": 0.0, "helper": 0.0}
    for k, v in per_st.items():
        person[who[k]] += v
    op_min = sum(per_st.values())
    out = dict(
        operator_min_per_head=round(op_min, 1),
        with_allowance_min=round(op_min * (1 + ALLOWANCE), 1),
        per_station_min={k: round(v, 1) for k, v in per_st.items()},
        per_person_min={k: round(v * (1 + ALLOWANCE), 1) for k, v in person.items()},
        eol_machine_min=round(eol_min, 1), eol_steps_s=eol_steps, pack_machine_min=pack_machine_min,
        loaded_check=dict(share=LOADED_SHARE, machine_min=loaded_machine_minutes(),
                          machine_min_per_head=round(loaded_machine_minutes() * LOADED_SHARE, 2),
                          operator_min=TIMES["loaded_check"][0] / 60.0),
        allowance=ALLOWANCE, learning=LEARNING,
        labour_hours={str(n): round(op_min * (1 + ALLOWANCE) * f / 60.0, 2) for n, f in LEARNING.items()},
    )
    # capacity: the busier person sets the pace; machine time overlaps (two test stands)
    busy = max(out["per_person_min"].values())
    out["bottleneck"] = max(out["per_person_min"], key=out["per_person_min"].get)
    out["heads_per_day"] = {str(n): round(HOURS_PER_DAY * 60 / (busy * f), 1) for n, f in LEARNING.items()}
    out["days_per_year_needed"] = {str(n): round(n / (HOURS_PER_DAY * 60 / (busy * f)), 0) for n, f in LEARNING.items()}
    out["work_days"] = WORK_DAYS
    return out


def figure(rows, s, fn):
    """Line balance chart in the Canopus "Turned" style (D118): Bruno's stations dark, the helper's light, the test in violet."""
    sys.path.insert(0, os.path.join(ROOT, "tools", "style"))
    import turned as T
    plt = T.mpl()
    per = s["per_station_min"]
    fig, ax = plt.subplots(figsize=(9.0, 4.4))
    left = {"Bruno": 0.0, "helper": 0.0}
    g, m, v, ti, st = T.DAY["gunmetal"], T.DAY["muted"], T.DAY["accent"], T.DAY["titanium"], T.DAY["line"]
    cols = {"S1": ti, "S2": g, "S3": st, "S4": m, "S5": v, "S6": ti}
    txt = {"S1": T.DAY["ink"], "S2": "white", "S3": T.DAY["ink"], "S4": "white", "S5": "white", "S6": T.DAY["ink"]}
    for k, _, w in STATIONS:
        val = per[k] * (1 + ALLOWANCE)
        y = 1 if w == "Bruno" else 0
        ax.barh(y, val, left=left[w], height=0.62, color=cols[k], edgecolor="white", linewidth=1.5)
        if val > 6:
            ax.text(left[w] + val / 2, y, f"{k}\n{val:.0f}", ha="center", va="center", fontsize=8, color=txt[k], weight=600)
        left[w] += val
    ax.barh(1, s["eol_machine_min"], left=left["Bruno"] + 2, height=0.62, color="none", edgecolor=v, hatch="///", linewidth=1)
    ax.text(left["Bruno"] + 2 + s["eol_machine_min"] / 2, 1.42, f"test runs alone, {s['eol_machine_min']:.0f} min", ha="center",
            fontsize=8, color=v)
    ax.set_yticks([0, 1], ["Helper", "Bruno"])
    ax.tick_params(axis="y", length=0, labelsize=9, labelcolor=T.DAY["ink"])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Minutes per head, with 15 % allowance (at the 500-head pace)")
    ax.set_title(f"Two people build a head in {s['with_allowance_min']:.0f} person-minutes: "
                 f"{s['heads_per_day']['500']} heads a day at the 500 pace")
    handles = [plt.Rectangle((0, 0), 1, 1, color=cols[k]) for k, _, _ in STATIONS]
    ax.legend(handles, [f"{k} {n}" for k, n, _ in STATIONS], loc="upper left", bbox_to_anchor=(0.0, -0.2), ncol=3,
              handlelength=1.2, columnspacing=1.6)
    ax.set_ylim(-0.6, 1.7)
    ax.grid(False, axis="y")
    fig.tight_layout()
    fig.savefig(fn, dpi=170)


def selftest(rows, inserts, s):
    from stcad import joints
    n_screws = sum(j[5] for j in joints.JOINTS if j[2] != "-")
    n_rows = sum(r["count"] for r in rows if r["element"] in ("screw", "screw_thumb"))
    assert 8 < s["loaded_check"]["machine_min"] < 16, s["loaded_check"]   # D111: about 12 min on the stand
    assert n_screws == n_rows, (n_screws, n_rows)
    assert inserts == {"M3": 22, "M4": 8, "M5": 4}, inserts
    assert abs(sum(s["per_station_min"].values()) - s["operator_min_per_head"]) < 0.5
    assert 30 < s["eol_machine_min"] < 60          # includes the 30 min PEC run-in (D110)
    assert s["labour_hours"]["100"] > s["labour_hours"]["500"] > s["labour_hours"]["1000"]
    assert len(eol_limits()) >= 20
    print(f"self-test ok: {n_screws} screws from the joint table, inserts {inserts}, "
          f"{s['operator_min_per_head']} operator min per head, test {s['eol_machine_min']} min machine time")


def main():
    rows, inserts = operations()
    s = summary(rows)
    selftest(rows, inserts, s)
    if "--check" in sys.argv:
        return
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "operations.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["station", "operation", "element", "count", "sec_each", "minutes"])
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(OUT, "stations.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["station", "name", "who", "operator min", "with 15 % allowance", "machine min (parallel)"])
        for k, n, who in STATIONS:
            mach = s["eol_machine_min"] if k == "S5" else s["pack_machine_min"] if k == "S1" else 0
            w.writerow([k, n, who, s["per_station_min"][k], round(s["per_station_min"][k] * (1 + ALLOWANCE), 1), mach])
    lim = eol_limits()
    with open(os.path.join(OUT, "eol-limits.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lim[0]))
        w.writeheader()
        w.writerows(lim)
    s["eol_limits"] = len(lim)
    s["eol_limits_pending"] = sum(1 for x in lim if x["pending_p1"])
    s["times"] = {k: dict(seconds=v[0], basis=v[1]) for k, v in TIMES.items()}
    json.dump(s, open(os.path.join(OUT, "line.json"), "w"), indent=1)
    figure(rows, s, os.path.join(ROOT, "docs", "img", "08-line-balance.png"))
    print(json.dumps({k: s[k] for k in ("operator_min_per_head", "with_allowance_min", "per_station_min", "per_person_min",
                                        "labour_hours", "heads_per_day", "days_per_year_needed", "bottleneck")}, indent=1))


if __name__ == "__main__":
    main()
