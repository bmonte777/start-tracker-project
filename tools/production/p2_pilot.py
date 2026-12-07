#!/usr/bin/env python3
"""P2 pilot build: order quantities, budget and test matrix (deliverable 12, draft).

Reads the production parts list (component-set case, D87) and the tooling files, and writes:

  hardware/production/pilot/p2-order-quantities.csv  every line, quantity for the pilot, price floor and estimate
  hardware/production/pilot/p2-tests.csv             what each pilot head is used for and what it measures
  hardware/production/pilot/p2-pilot.json            batch, budget and schedule (read by the plan)

Prices: the "Unit EUR @100" column of the parts list is the floor (P2 buys fewer than 100).
The estimate multiplies it by a small-lot factor per process (FACTOR, all estimates) until the
P2 quotes replace them. Everything here waits on the P1 report before it is ordered (gate G0).

    python3 tools/production/p2_pilot.py           write the files
    python3 tools/production/p2_pilot.py --check   self-test only
"""
import csv
import json
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PARTS = os.path.join(ROOT, "hardware", "bom", "production-parts-list.csv")
OUT = os.path.join(ROOT, "hardware", "production", "pilot")
DATE = "7 Dec 2026"

HEADS = 6            # Q92 (pending approval): six heads, CAN-P2-0001 to -0006 (D112)
PACKS = 7            # one pack per head + one for the 100-cycle test on the rack
BOXES = 8            # one per head + two to re-pack after the drop and transit tests
SPARE_CARTRIDGE = 1  # one spare of every cartridge line (one spare cartridge of each size)
SPARE_BOARD = 1      # one spare of every board line
FASTENER_MARGIN = 1.2
EXTRA = {"ST-315": 2}  # two extra bezels for the USB-C seal-land squeeze test (D105)

# Small-lot factor over the 100-head price, per process. All estimates (est).
FACTOR = {
    "reducer": (1.5, "component sets and bearings bought as samples (est); CAN-RFQ-001 sample prices replace it"),
    "cnc": (1.5, "6061 CNC: spec 8.4 has one bracket at EUR 107 against EUR 70 each at 100 (1.53x)"),
    "printed": (1.0, "MJF PA12 and TPU at JLC3DP are priced per gram with no volume step"),
    "board": (1.8, "boards made and assembled in 7-19 pieces: set-up and stencil spread over few boards (est)"),
    "fastener": (1.5, "fasteners and seals bought in small packs (est)"),
    "packaging": (1.0, "box and foam already priced at single-unit rates (packaging README)"),
    "bought": (1.2, "other bought parts at small-quantity list prices (est)"),
}

# One-off buys at gate G0 (all already priced in the repo).
ONE_OFF = [
    ("Line and test-station equipment, one set (D108, CAN-RFQ-002)", 3985.80, "hardware/production/rfq/equipment/"),
    ("Board test and programming jigs ST-930 to ST-934 (Q90)", 1168.91, "hardware/production/board-jigs/"),
    ("Assembly and test fixtures ST-901 to ST-922 incl. payload dummy ST-904/905", 648.00, "hardware/production/fixtures/"),
    ("Box label printer Munbyn RW403B", 69.96, "hardware/production/packaging/"),
]
# Type-test costs priced in the repo; the rest are listed unpriced in the plan.
TEST_COSTS = [
    ("Transit test: CAN-P2-0002 boxed, Portugal to Germany and back (Eurosender 10 kg, 2 x EUR 27.33)", 54.66,
     "hardware/production/packaging/README.md"),
]

# Head allocation (Q92) and the tests on each. "every" rows run on all six heads.
TESTS = [
    # id, heads, test, method, pass mark, depends on the P1 report?
    ("FAI", "parts", "First-article inspection of every made part",
     "First piece of each made part from each supplier measured against its drawing: the critical sizes of the stack-ups "
     "(S1 encoder gap, S2 offset, S4-S6 pulleys, S7 set concentricity, S9 clamp seat, S10/S11 bezel windows, cord grooves)",
     "Inside drawing tolerance; stack-ups re-run with the measured values still pass", "partly: drawings rev from deliverable 2"),
    ("BRD", "boards", "Board test on the pogo-pin jigs (Q90)", "ST-931/932/933 on every ST-501, ST-520 and ST-602",
     "All board-test limits; first-pass yield recorded", "partly: 2 limits pending P1 (idle current, gauge accuracy)"),
    ("PACK", "packs", "Pack build and rack test (D109)", "Cell match, weld, gauge programmed, 90 min on the rack",
     "Cells within 30 mV, gauge answers, SoH 100 %", "yes: 30 mV limit (row 9)"),
    ("EOL", "every", "End-of-line test with the PEC run-in (D110)", "factory.start on the test stand, 42.5 min",
     "All end-of-line limits; P2 logs every value", "yes: 18 of 34 limits pending P1"),
    ("LOAD", "every", "Loaded sample check (D111; every P2 head: Q93)", "Payload dummy ST-904/905 centred, then +30 mm; 10 min tracking",
     "balance.shift >= 0.030; tracking under the limit", "yes: row 20"),
    ("TIME", "every", "Stopwatch on every operation", "Operator times per operation into operations.csv format",
     "None: replaces TIMES in assembly_line.py", "no"),
    ("MASS", "every", "Weigh head, wedge and pack", "0.01 kg scale", "Head <= 5.1 kg production target (D91); record", "no"),
    ("SEAL", "0001-0006", "USB-C seal-land squeeze (D105)", "Feeler and gasket imprint on 8 bezels (6 + 2 extra)",
     "Squeeze >= 0.45 mm on every bezel; sets the seal-land height", "no"),
    ("T1-T5", "0001", "Backlash, periodic error, PEC, tracking, go-to (spec T1-T5)", "Spec section 11 methods, on production parts",
     "Spec limits; compare with P1", "yes: P1 values are the baseline"),
    ("T7-T8", "0001", "Stiffness and power-off holding (spec T7, T8)", "Spec methods", "Spec limits; MJF body against P1", "yes"),
    ("T11", "0001", "Wind (spec T11)", "Fan at 3 and 5 m/s", "<= 1\" RMS added at 3 m/s", "yes"),
    ("T12", "0002", "Sealing IPX4 (spec T12, D89)",
     "Hand-held spray nozzle, 10 L/min, from every direction, 10 min; open and look; then again after the transit test",
     "No water inside", "no"),
    ("DROP", "0002", "Boxed drop test", "Head boxed as shipped; 10 drops from 1.0 m (bottom, top, 4 sides, 3 edges, 1 corner); full EOL after",
     "No damage; EOL passes; foam not bottomed", "no"),
    ("SHIP", "0002", "Transit test", "Boxed, Eurosender Portugal-Germany-Portugal; EOL after; T12 again", "EOL passes; no water inside", "no"),
    ("T6", "0003", "Speed and torque at 20 and -20 C (spec T6)", "Spec method in the freezer", "Spec limits", "yes"),
    ("T9-T10", "0003", "Power, runtime, 40 C box (spec T9, T10)", "Spec methods", ">= 12 h tracking; inside <= 55 C", "yes"),
    ("LIFE", "0003", "Endurance, 500 h", "Slew cycles and sidereal tracking around the clock; T1 and T2 again after",
     "Backlash and periodic error within 20 % of the start", "no"),
    ("CYCLE", "pack 7", "Pack cycle test", "100 charge-discharge cycles on the rack", "Capacity >= 90 % of new", "no"),
    ("FIELD", "0004-0006", "Field use, 6 weeks (Q94)",
     "Lent to three outside users with different payloads (P1/P2, P3, P4/P5); issue form; EOL on return",
     "No hardware fault; every issue logged", "no"),
]

# Schedule from gate G0, in working days after the last kit part arrives (L = longest lead time from the quotes).
SCHEDULE = [
    ("G0", "P2 start: P1 report signed, quotes back, drawings released; order kits, equipment, jigs, fixtures", "day -L", "P1 report"),
    ("A", "Goods in, first-article inspection, boards on the jigs, 7 packs built and on the rack", "days 1-3", ""),
    ("B", "CAN-P2-0001 built slowly at each station, photographed and timed; EOL, loaded check", "days 4-5", ""),
    ("G1", "First-article review: FAI results, 0001 test report, stack-ups re-run; release 0002-0006", "day 6", ""),
    ("C", "CAN-P2-0002 to -0006 built as a flow by two people, timed; EOL and loaded check each; boxed", "days 7-9", ""),
    ("D", "Type tests: 0001 T1-T5/T7/T8/T11; 0002 T12, drop, transit; 0003 T6/T9/T10 then 500 h; pack 7 cycles", "days 10-40", ""),
    ("E", "Field use of 0004-0006 (6 weeks), in parallel with D", "days 10-40", ""),
    ("G2", "Pilot sign-off: production limits, D87 confirmed, line times, costs; order the first 100 (batch YYMM)", "about day 42", ""),
]


def classify(row):
    pid, proc, grp = row["ID"], row["Production process / material"], row["Group"]
    if pid in ("ST-221", "ST-222", "ST-223", "ST-224"):
        return "reducer"
    if grp.startswith("Accessories"):
        return "packaging"
    if "CNC" in proc or "turned" in proc:
        return "cnc"
    if "MJF" in proc or "TPU" in proc or proc == "printed":
        return "printed"
    if "FR-4" in proc:
        return "board"
    if grp.startswith("Fasteners") or "O-ring" in proc or proc == "NBR":
        return "fastener"
    return "bought"


def p2_qty(row):
    q = float(row["Qty per head"] or 0)
    grp, pid = row["Group"], row["ID"]
    if grp.startswith("Battery"):
        n = q * PACKS
    elif grp.startswith("Accessories"):
        n = q * BOXES if pid == "ST-804" else q * HEADS
    elif grp.startswith("Axis"):
        n = q * HEADS + SPARE_CARTRIDGE
    elif grp.startswith("Electronics") and "FR-4" in row["Production process / material"]:
        n = q * HEADS + SPARE_BOARD
    elif grp.startswith("Fasteners") or classify(row) == "fastener":
        n = math.ceil(q * HEADS * FASTENER_MARGIN)
    else:
        n = q * HEADS
    n += EXTRA.get(pid, 0)
    return n if n != int(n) else int(n)


def lines():
    out = []
    for row in csv.DictReader(open(PARTS, encoding="utf-8")):
        if row["Case"] not in ("all", "sets"):
            continue
        cls = classify(row)
        f = FACTOR[cls][0]
        unit = float(row["Unit EUR @100"] or 0)
        n = p2_qty(row)
        out.append(dict(id=row["ID"], name=row["Name"], group=row["Group"], qty_head=row["Qty per head"], qty_p2=n,
                        cls=cls, unit100=unit, factor=f, floor=round(unit * n, 2), est=round(unit * n * f, 2),
                        supplier=row["Supplier"], source=row["Source"]))
    return out


def budget(ls):
    by = {}
    for l in ls:
        g = by.setdefault(l["group"], [0.0, 0.0])
        g[0] += l["floor"]
        g[1] += l["est"]
    parts_floor = sum(l["floor"] for l in ls)
    parts_est = sum(l["est"] for l in ls)
    one_off = sum(a for _, a, _ in ONE_OFF)
    tests = sum(a for _, a, _ in TEST_COSTS)
    return dict(groups={k: [round(a, 2), round(b, 2)] for k, b2 in by.items() for a, b in [b2]},
                parts_floor=round(parts_floor, 2), parts_est=round(parts_est, 2),
                per_head_floor=round(parts_floor / HEADS, 2), per_head_est=round(parts_est / HEADS, 2),
                one_off=round(one_off, 2), tests=round(tests, 2),
                total_floor=round(parts_floor + one_off + tests, 2), total_est=round(parts_est + one_off + tests, 2))


def selftest(ls, b):
    errs = []
    ids = {l["id"] for l in ls}
    for need in ("ST-221", "ST-222", "ST-223", "ST-224", "ST-315", "ST-804"):
        if need not in ids:
            errs.append(f"missing line {need}")
    if any(l["id"] in ("ST-201", "ST-202") for l in ls):
        errs.append("housed units must not be in the P2 list (component sets, D87/D88)")
    q = {l["id"]: l["qty_p2"] for l in ls}
    if q.get("ST-221") != 2 * HEADS + SPARE_CARTRIDGE:
        errs.append(f"ST-221 qty {q.get('ST-221')}")
    if q.get("ST-315") != HEADS + 2:
        errs.append(f"ST-315 qty {q.get('ST-315')}")
    if q.get("ST-804") != BOXES:
        errs.append(f"ST-804 qty {q.get('ST-804')}")
    if not b["parts_floor"] < b["parts_est"]:
        errs.append("estimate must be above the floor")
    if abs(b["per_head_floor"] * HEADS - b["parts_floor"]) > 0.05:
        errs.append("per-head floor")
    heads = set()
    for t in TESTS:
        if t[1].startswith("00"):
            a, _, z = t[1].partition("-")
            heads.update(range(int(a), int(z or a) + 1))
    if heads != set(range(1, HEADS + 1)):
        errs.append(f"allocation covers heads {sorted(heads)}")
    return errs


def main():
    ls = lines()
    b = budget(ls)
    errs = selftest(ls, b)
    for e in errs:
        print("FAIL", e)
    if "--check" in sys.argv:
        print("self-test", "FAIL" if errs else "OK", f"({len(ls)} lines)")
        return 1 if errs else 0
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "p2-order-quantities.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ID", "Name", "Group", "Qty per head", "Qty for P2", "Price class", "Unit EUR @100 (floor)",
                    "Small-lot factor (est)", "Line EUR floor", "Line EUR estimate", "Supplier", "Source", "Read"])
        for l in ls:
            w.writerow([l["id"], l["name"], l["group"], l["qty_head"], l["qty_p2"], l["cls"], f"{l['unit100']:.2f}",
                        l["factor"], f"{l['floor']:.2f}", f"{l['est']:.2f}", l["supplier"], l["source"], "parts list, 6-7 Dec 2026"])
    with open(os.path.join(OUT, "p2-tests.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Test", "Heads", "What", "Method", "Pass mark", "Depends on the P1 report"])
        w.writerows(TESTS)
    data = dict(date=DATE, rev="A (draft)", heads=HEADS, packs=PACKS, boxes=BOXES,
                serials=[f"CAN-P2-{i:04d}" for i in range(1, HEADS + 1)],
                factors={k: dict(factor=v[0], why=v[1]) for k, v in FACTOR.items()},
                one_off=[dict(item=a, eur=b_, where=c) for a, b_, c in ONE_OFF],
                test_costs=[dict(item=a, eur=b_, where=c) for a, b_, c in TEST_COSTS],
                budget=b, schedule=[dict(step=s, what=w_, when=t, needs=n) for s, w_, t, n in SCHEDULE],
                selftest="FAIL" if errs else "OK")
    json.dump(data, open(os.path.join(OUT, "p2-pilot.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(b, indent=1))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
