#!/usr/bin/env python3
"""P2 order plan and order guides (deliverable 12, next part; 7 Dec 2026, ninth Claude Code session).

Everything the P2 pilot (six heads, D115) needs beyond the P0/P1 orders, one line per thing to buy, grouped into
supplier orders, with the point-and-click guide for each order. Nothing here is ordered before gate G0 (the P1
report). Every price that rests on a P1 result is marked "pending P1" with the reason.

Reads:
  tools/production/p2_pilot.py              parts with P2 quantities, small-lot estimates, test kit, shipping
  tools/production/equipment_rfq.py         line equipment, one set (D108, CAN-RFQ-002)
  hardware/production/board-jigs/board-jigs-cost.csv   board jigs ST-930-934 (D113)
  hardware/production/fixtures/fixtures.csv            fixtures ST-901-922
Writes (hardware/production/pilot/):
  p2-order-plan.csv / .xlsx / .json         every line: order, supplier, qty, price, basis, pending P1, lead time
  p2-order-guides.md / .html / .pdf         the order guides, Turned (D118), Day/Night on screen

    python3 tools/production/p2_order_plan.py           write the files
    python3 tools/production/p2_order_plan.py --check   self-test only
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "hardware", "production", "pilot")
DATE = "7 Dec 2026"
REPO = "https://github.com/bmonte777/start-tracker-project"
sys.path.insert(0, HERE)
import p2_pilot as P  # noqa: E402
from equipment_rfq import LINES as EQ_LINES, total as eq_total  # noqa: E402

PEND = "◆ P1"

# ------------------------------------------------------------------ the supplier orders
# key: (letter, supplier, wave, site, lead time)
WAVES = {
    1: "1 - at G0, day 0: long lead, scarce or quoted",
    2: "2 - at G0, once the drawings are released: made parts",
    3: "3 - at G0: stock items, to arrive by pilot day 1",
    4: "4 - during the pilot",
}
ORDERS = {
    "reducers": ("A", "Strain-wave set maker chosen from CAN-RFQ-001 (Laifual, Leaderdrive, Homwing or Fenghua)", 1,
                 "the supplier's reply to CAN-RFQ-001", "from the quote: this is L, the longest lead time of the pilot"),
    "jlc_parts": ("B", "JLCPCB parts account (JLCPCB library + Global Sourcing)", 1, "https://jlcpcb.com/parts",
                  "library parts at once; sourced parts 2-3 weeks to reach the account (P1 plan); TPS25751DREFR scarce (D90)"),
    "equipment": ("C", "Line equipment, one set (CAN-RFQ-002: Bechtle, Bürklin, RS or keenlab, or the shops listed)", 1,
                  "hardware/production/rfq/equipment/", "from the quote; most lines are stock items"),
    "foam": ("D", "Foam converter chosen from CAN-RFQ-004 (Epoli, Polyformes or GWP) + RAJA boxes", 1,
             "hardware/production/rfq/foam/", "foam from the quote; RAJA boxes from stock"),
    "nozzle": ("E", "IPX4 spray nozzle, Shenzhen Chuangxin (Made-in-China)", 1,
               "https://szcx2016.en.made-in-china.com/", "about 2-4 weeks with courier freight (est)"),
    "jlcpcb": ("F", "JLCPCB boards (PCB + assembly)", 2, "https://jlcpcb.com/", "5-7 days + assembly, once the parts of order B are in the account"),
    "jlccnc": ("G", "JLCCNC machined parts", 2, "https://jlccnc.com/", "from the instant quote"),
    "jlc3dp": ("H", "JLC3DP printed parts (MJF PA12, TPU)", 2, "https://jlc3dp.com/", "about 72 h build + shipping (P1 plan)"),
    "stepperonline": ("I", "StepperOnline, Germany warehouse", 3, "https://www.omc-stepperonline.com/", "ships within 24 h from the DE warehouse (P1 plan)"),
    "drive": ("J", "Pulleys, belts and pins (Misumi Europe; Gates belt distributor)", 3, "https://eu.misumi-ec.com/",
              "stock items, 1-2 weeks (est); the 60T pulley is made to the set maker's drawing"),
    "seals": ("K", "Simply Bearings (V-rings, O-ring)", 3, "https://simplybearings.co.uk/", "stock items, about 1 week (est)"),
    "rs": ("L", "RS Portugal (O-ring cord for the D98 seals, RTV silicone, thread locker and grease)", 3, "https://pt.rs-online.com/", "stock items, 1-3 days"),
    "fasteners": ("M", "Accu (stainless screws and washers) and Fastener Express (7075 screws)", 3,
                  "https://accu-components.com/", "Accu 1-3 days; Fastener Express from the USA, 1-2 weeks (est)"),
    "inserts": ("N", "3DJake Portugal (Ruthex heat-set inserts)", 3, "https://www.3djake.pt/", "stock items, 1-3 days"),
    "camera": ("O", "Camera hardware: Arca clamp, bushings, coin screws, bubble levels", 3, "", "stock items, 1-2 weeks (est); shop picked at G0"),
    "electronics": ("P", "Loose electronics: GNSS antenna, OLED, harness parts, shutter jack", 3, "", "stock items, 1-2 weeks (est)"),
    "packs": ("Q", "NKON (cells, nickel strip) and the blade connectors", 3, "https://www.nkon.nl/", "cells from stock (EU); connectors: part number first"),
    "accessories": ("R", "Accessories in the box: hex keys, USB-C cables, quick-start cards, QR labels", 3, "", "stock items; Onlineprinters about 1 week"),
    "jig_parts": ("S", "Board-jig bought parts: TME (INGUN probes, Pico 2 H, Debug Probe), DigiKey, welectron, partao", 3,
                  "https://www.tme.eu/pt/", "INGUN KS-050 sockets had 0 in stock at TME on 7 Dec: order first"),
    "testkit": ("T", "P2 test kit, EU shops (Thomann, expondo, paulimot, local hardware store)", 3, "", "stock items, 1-2 weeks"),
    "munbyn": ("U", "Munbyn EU (box label printer)", 3, "https://de.munbyn.com/", "stock item"),
    "eurosender": ("V", "Eurosender (transit test and field-use shipping)", 4, "https://www.eurosender.com/", "booked on the pilot day it is needed"),
    "gaskets": ("W", "Gasket converter chosen from CAN-RFQ-005 (Stokvis Celix, Marian Europe or Dr. Dietrich Müller)", 1,
                "hardware/production/rfq/gaskets/", "from the quote: samples about 2-3 weeks (est); added 8 Dec 2026"),
}

# Which order each production part goes to.
PART_ORDER = {
    **{i: "reducers" for i in ("ST-221", "ST-222", "ST-223", "ST-224")},
    **{i: "jlc_parts" for i in ("ST-502", "ST-503", "ST-504", "ST-505", "ST-506", "ST-507", "ST-508", "ST-509", "ST-510",
                                "ST-511", "ST-513", "ST-514", "ST-515", "ST-517", "ST-518", "ST-519", "ST-521", "ST-603", "ST-604")},
    **{i: "jlcpcb" for i in ("ST-501", "ST-520", "ST-602")},
    **{i: "stepperonline" for i in ("ST-203", "ST-214")},
    **{i: "drive" for i in ("ST-204", "ST-205", "ST-206", "ST-209", "ST-304", "ST-306", "ST-308", "ST-309", "ST-333")},
    **{i: "seals" for i in ("ST-213", "ST-218", "ST-219", "ST-329")},
    **{i: "rs" for i in ("ST-323", "ST-324", "ST-328", "ST-614", "ST-708")},
    **{i: "gaskets" for i in ("ST-325", "ST-327", "ST-610", "ST-613")},
    **{i: "inserts" for i in ("ST-760", "ST-761", "ST-762")},
    **{i: "camera" for i in ("ST-307", "ST-314", "ST-321", "ST-330", "ST-332")},
    **{i: "electronics" for i in ("ST-512", "ST-516", "ST-530", "ST-531", "ST-532", "ST-326")},
    **{i: "packs" for i in ("ST-601", "ST-607", "ST-608", "ST-609")},
    **{i: "accessories" for i in ("ST-801", "ST-802", "ST-803", "ST-805")},
    "ST-804": "foam",
}

# Supplier part numbers for the order (from the board BOMs and the confirmed LCSC catalogue; never typed from memory).
PN = {
    "ST-502": "C2913202 (ESP32-S3-WROOM-1-N16R8)", "ST-503": "C41378174 (RP2354A)", "ST-504": "C2150710 (TMC2209-LA-T, reel; D106)",
    "ST-505": "C2862876 (BQ25792RQMR)", "ST-506": "TPS25751DREFR (Global Sourcing)", "ST-507": "TPS25752ASRSMR (Global Sourcing)",
    "ST-508": "TPS55288RPMR (Global Sourcing)", "ST-509": "C5219223 (TPS61288RQQR)", "ST-510": "C3032935 (TPS62932DRLR)",
    "ST-511": "MAX-M10S-00B (Global Sourcing; MAX-M10M-00B is the D90 alternate)",
    "ST-513": "RV-3028-C7 32.768kHz 1ppm TA QC + MS621FE-FL11E (Global Sourcing)", "ST-514": "LSM6DSVTR (Global Sourcing)",
    "ST-515": "C404329 (MMC5983MA)", "ST-517": "USB4725-03-C (Global Sourcing, or consigned from DigiKey)",
    "ST-518": "C318884 (TS-1187A-B-A-B)", "ST-519": "C72043 green x2, C2286 red, C72041 blue (in the ST-501 BOM)",
    "ST-521": "C2932578 (MT6835GT-STD-R)", "ST-603": "C2845123 (BQ40Z50RSMR-R2)",
    "ST-604": "C414622 (BQ294700DSGR) + ITV4030L0815NR (DigiKey; Mouser MOQ 5,000)",
    "ST-501": "hardware/electronics/fab/st-501-prod/ (rev B, D105)", "ST-520": "hardware/electronics/fab/st-520/",
    "ST-602": "hardware/electronics/fab/st-602/",
    "ST-203": "17HE15-1504S", "ST-214": "17HS19-2004S1", "ST-206": "Gates 2MGT 9 mm, 200 or 202 mm (D132)",
    "ST-213": "VA75 (NBR)", "ST-218": "VA65 (NBR) = V-65A", "ST-219": "VA65 (NBR) = V-65A", "ST-329": "O-ring 80 x 2 NBR 70",
    "ST-314": "Sunwayfoto DDC-60i", "ST-601": "Molicel INR-21700-P50B", "ST-804": "RAJA CAD4535AES + foam insert (CAN-RFQ-004)",
    "ST-760": "Ruthex M3 standard", "ST-761": "Ruthex M4 standard", "ST-762": "Ruthex M5 standard",
}
for _i in ("ST-323", "ST-324", "ST-328"):
    PN[_i] = "RS PRO 159-1490 (3 mm NBR cord, 8.5 m reel)"
for _i in ("ST-325", "ST-327", "ST-610"):
    PN[_i] = f"{_i} rev D, die-cut HT-800 1.6 (CAN-RFQ-005, hardware/production/drawings/{_i}-rev-D.dxf)"
PN["ST-613"] = "ST-613 rev A overlay (hardware/production/drawings/ST-613-rev-A.dxf)"
PN["ST-614"] = "Momentive RTV162, 82.8 ml tube"
LINKS = {
    "ST-323": "https://pt.rs-online.com/web/p/o-ring-cords/1591490",
}

# Prices that rest on a P1 result (the brief: mark them "pending P1"), with the reason.
REDUCER_WHY = "rows 1, 18: P0 M3 and the P1 report decide component sets or the housed fall-back; sample price from CAN-RFQ-001"
CNC_WHY = "G0 item 4: drawing revised after the P1 report (deliverable 2); small-lot price from the P1 JLCCNC invoice (row 17)"
MJF_WHY = "row 17: first real MJF/TPU price with the P1 JLC3DP invoice; files from deliverable 2 where the part changes (D98 grooves)"
BOARD_WHY = "row 17: board price from the P1 JLCPCB invoice (small-lot factor 1.8 is an estimate)"


def pending_for(pid, cls):
    if cls == "reducer":
        return REDUCER_WHY
    if pid == "ST-205":
        return "row 18: bored to the set maker's input drawing (D85)"
    if cls == "cnc":
        return CNC_WHY
    if cls == "printed" and not pid.startswith("ST-76"):
        return MJF_WHY
    if cls == "board":
        return BOARD_WHY
    return ""


def part_lines():
    out = []
    for l in P.lines():
        pid, cls = l["id"], l["cls"]
        order = PART_ORDER.get(pid) or {"cnc": "jlccnc", "printed": "jlc3dp", "fastener": "fasteners"}.get(cls)
        if order is None:
            raise SystemExit(f"no order for {pid} ({cls})")
        unit = round(l["unit100"] * l["factor"], 2)
        out.append(dict(order=order, id=pid, item=l["name"], qty=l["qty_p2"], pn=PN.get(pid, ""),
                        link=LINKS.get(pid) or (l["source"] if l["source"].startswith("http") else ""),
                        unit_eur=unit, line_eur=l["est"],
                        basis=f"parts list @100 x {l['factor']} small-lot (est)" if l["factor"] != 1.0 else "parts list @100",
                        pending=pending_for(pid, cls), note=l["supplier"]))
    return out


def equipment_lines():
    out = []
    for no, name, qty, sta, spec, model, shop, eur, url, basis, alt in EQ_LINES:
        out.append(dict(order="equipment", id=no, item=f"{name} ({sta})", qty=qty, pn=model, link=url, unit_eur=eur,
                        line_eur=round(eur * qty, 2), basis=f"CAN-RFQ-002, {basis}", pending="", note=f"{shop}; alternative: {alt}"))
    return out


def jig_lines():
    out = []
    for r in csv.DictReader(open(os.path.join(ROOT, "hardware/production/board-jigs/board-jigs-cost.csv"), encoding="utf-8")):
        item, jig = r["item"], r["jig"]
        if "JLCCNC" in item:
            order, pid = "jlccnc", item.split()[0] if item.startswith("ST-9") else jig
        elif item.startswith("ST-934 rev A"):
            order, pid = "jlcpcb", "ST-934"
        else:
            order, pid = "jig_parts", jig
        if order == "jlccnc":
            note = "STEP + PDF in hardware/production/board-jigs/ (price: estimate until the instant quote)"
        else:
            note = ""
        out.append(dict(order=order, id=pid, item=f"{jig}: {item}" if not item.startswith(jig) else item, qty=int(r["qty"]),
                        pn="hardware/electronics/fab/st-934/" if pid == "ST-934" else "", link=r["url"],
                        unit_eur=float(r["eur_each"]), line_eur=float(r["eur"]), basis=f"board jigs, {r['basis']}", pending="", note=note))
    return out


def fixture_lines():
    out = []
    for r in csv.DictReader(open(os.path.join(ROOT, "hardware/production/fixtures/fixtures.csv"), encoding="utf-8")):
        pid, proc = r["id"], r["process"]
        order = "jlc3dp" if "JLC3DP" in proc else ("jlccnc" if "JLCCNC" in proc else "jig_parts")
        qty = int(r["qty"])
        out.append(dict(order=order, id=pid, item=f"{r['name']} (fixture, {r['station']})", qty=qty,
                        pn=f"hardware/production/fixtures/step/{pid}.step" if order != "jig_parts" else "specification only",
                        link="", unit_eur=round(float(r["line_eur"]) / qty, 2), line_eur=float(r["line_eur"]),
                        basis=f"fixtures, {r['unit_basis']}",
                        pending="pockets re-cut from the deliverable 2 housing drawing (after P1)" if pid in ("ST-901", "ST-902") else "",
                        note="drawn when ST-609 has a part number" if pid == "ST-922" else r["material"]))
    return out


def kit_lines():
    shop = {"IPX3": "nozzle", "Freight": "nozzle"}
    out = []
    for a, q, e, bs, t, src in P.TEST_KIT:
        if a.startswith(P.KIT_AT_P1):
            continue
        order = next((v for k, v in shop.items() if a.startswith(k)), "testkit")
        out.append(dict(order=order, id="kit", item=a, qty=q, pn="", link=src if src.startswith("http") else "", unit_eur=e,
                        line_eur=round(q * e, 2), basis=f"P2 test kit, {bs}", pending="", note=f"tests {t}"))
    out.append(dict(order="munbyn", id="tool", item="Box label printer Munbyn RW403B (4 in, 203 dpi)", qty=1, pn="RW403B",
                    link="https://de.munbyn.com/products/munbyn-403b-thermodrucker-black", unit_eur=69.96, line_eur=69.96,
                    basis="packaging README, page", pending="", note="labels: ST-803 / the 4 x 6 roll"))
    for a, e, _w in P.TEST_COSTS:
        out.append(dict(order="eurosender", id="ship", item=a, qty=1, pn="", link="https://www.eurosender.com/",
                        unit_eur=e, line_eur=e, basis="packaging README, page", pending="", note=""))
    return out


LEAD = {k: v[4] for k, v in ORDERS.items()}


def all_lines():
    ls = part_lines() + equipment_lines() + jig_lines() + fixture_lines() + kit_lines()
    for x in ls:
        x["lead"] = LEAD[x["order"]]
    key = {k: v[0] for k, v in ORDERS.items()}
    return sorted(ls, key=lambda x: (key[x["order"]],))


def summary(ls):
    rows = []
    for k, (letter, sup, wave, site, lead) in sorted(ORDERS.items(), key=lambda kv: kv[1][0]):
        mine = [x for x in ls if x["order"] == k]
        rows.append(dict(order=letter, key=k, supplier=sup, wave=WAVES[wave], lines=len(mine),
                         eur=round(sum(x["line_eur"] for x in mine), 2),
                         pending_lines=sum(1 for x in mine if x["pending"]),
                         pending_eur=round(sum(x["line_eur"] for x in mine if x["pending"]), 2), lead=lead, site=site))
    return rows


# ------------------------------------------------------------------ the guides
DOWNLOAD = ("Files come from the repo on github.com: open **bmonte777/start-tracker-project**, click through to the folder, "
            "click the file, then **Download raw file** (the arrow at the top right). For a whole folder: open it on the repo's "
            "front page, click the green **Code** button, then **Download ZIP**, and take the folder out of the ZIP.")
SHOP = ["Open the shop's page from the **Link** column (or search the part number in the shop's search box).",
        "Set the quantity from the **Qty** column and click **Add to cart** (Adicionar ao carrinho).",
        "Repeat for every line of this order, then open the cart and check the count of lines and the total against this guide.",
        "Pay. Forward me the order confirmation e-mail; I put the real prices into the cost model."]

GUIDE = {
    "reducers": dict(
        why="The longest lead time of the pilot (L). Order the day G0 passes, and only from the supplier whose CAN-RFQ-001 samples "
            "passed the incoming check. If P0/P1 showed that component sets are not good enough, P2 uses housed LHT units in "
            "the P1 cartridge design instead (D87 fall-back): then this order changes and I rewrite it.",
        files=["hardware/production/rfq/reducers/ (the RFQ you sent: its line numbers are quoted below)"],
        steps=["Open the supplier's last reply to CAN-RFQ-001 (Alibaba message or e-mail).",
               "Reply with this text, filling in the prices from their quote: \"Please confirm a sample order under CAN-RFQ-001: "
               "13 component sets size 17 ratio 100 and 7 component sets size 14 ratio 100 (hollow), with 13 + 7 crossed-roller "
               "output bearings as quoted, delivered DAP Lisbon. Please send the proforma invoice with the lead time, and the input-"
               "side drawing if not yet sent.\"",
               "If they do not supply the bearings: order 13 RB4010 and 7 RB3010 class P5 crossed-roller bearings from the "
               "Yogie listing in the parts list instead (link in the table), same quantities.",
               "When the proforma invoice comes, send it to me before paying: I check the part numbers, the ratio, the bore "
               "and the delivery terms against the RFQ."],
        check="Quantities 13 + 7 sets and 13 + 7 bearings (one spare cartridge of each size). Hollow, ratio 100.",
        send="The proforma invoice, then the shipping notice."),
    "jlc_parts": dict(
        why="The chips JLCPCB places on the 7 mainboards, 19 cartridge boards and 7 battery boards. They must be in your JLCPCB "
            "parts account before order F. TPS25751DREFR is scarce (D90): G0 item 6 is to have it in hand already.",
        files=["hardware/electronics/fab/st-501-prod/st-501-prod-bom.csv", "hardware/electronics/fab/st-520/st-520-bom.csv",
               "hardware/electronics/fab/st-602/st-602-bom.csv"],
        steps=["Open **jlcpcb.com**, sign in, click your account name, then **Parts Manager**.",
               "Library parts (numbers starting with C): click **JLCPCB Parts**, type the number, e.g. `C2150710`, click **Search**, "
               "set the quantity from the table and click **Buy** (or **Add to cart**). Do this for every C-number line.",
               "Other parts: click **Global Sourcing Parts** (or **Order Parts**), type the part number, e.g. `TPS25751DREFR`, "
               "click **Search**, set the quantity and click **Add to cart**. Do this for every line marked Global Sourcing.",
               "USB4725-03-C: if Global Sourcing does not find it, buy 14 at DigiKey Portugal (search `USB4725-03-C`) and send "
               "them to JLCPCB as consigned parts: in Parts Manager click **Consigned Parts**, then **Add**, and follow the "
               "shipping address JLCPCB shows.",
               "ITV4030L0815NR (battery-board fuse) is not placed by JLCPCB: buy 7 at DigiKey Portugal with the USB-C sockets "
               "if needed; I solder them at S1 (as on P1).",
               "Pay. The parts appear under **My Parts Lib** when they reach JLCPCB (2-3 weeks for sourced parts)."],
        check="Every line's quantity is for 7 mainboards (6 + 1 spare), 19 cartridge boards (18 + 1) or 7 battery boards. "
              "TMC2209 must be C2150710 (reel, D106), MT6835 C2932578 (D84).",
        send="A screenshot of **My Parts Lib** once everything has arrived."),
    "equipment": dict(
        why="The line equipment is bought at G0 (D108), once. Either the CAN-RFQ-002 winner supplies all of it, or you buy "
            "the lines from the shops listed (prices read 7 Dec).",
        files=["hardware/production/rfq/equipment/ (the RFQ, the Excel form and the shop list)"],
        steps=["If a CAN-RFQ-002 quote came back: forward it to me; I compare it with the shop prices below and tell you "
               "which to accept. Accept by replying to the supplier with their quote number.",
               "Otherwise buy line by line from the shops in the table: " + " ".join(SHOP)],
        check="24 lines, EUR 4,010 before VAT at the shop prices. E13 (belt-tension app) is free. E26 is the board-label tape (D119).",
        send="The quote or the order confirmations."),
    "foam": dict(
        why="The 8 shipping boxes with their foam inserts (D115: one per head + two for the drop and transit tests).",
        files=["hardware/production/rfq/foam/ (CAN-RFQ-004 and the DXF/STEP files)", "hardware/production/packaging/README.md"],
        steps=["Foam: reply to the CAN-RFQ-004 supplier I recommended after the quotes, ordering 8 sets of layers L0-L7 at the "
               "quoted price. Send me their order confirmation and the cushion curve if they have not sent it.",
               "Boxes: open **raja.pt**, search `CAD4535AES`, set the quantity to 8 (or the smallest pack above 8), **Adicionar ao "
               "carrinho**, pay."],
        check="8 boxes and 8 foam sets. The foam price in this plan (with the box) is the upper estimate until the quote.",
        send="Both confirmations."),
    "nozzle": dict(
        why="The IPX4 test (T12) on head 0002. Comes from China, so it goes out early.",
        files=[],
        steps=["Open the listing from the table and click **Contact Now** (or **Send inquiry**).",
               "Send: \"Please quote 1 hand-held IPX3/IPX4 spray nozzle to IEC 60529 with pressure gauge and removable shield, "
               "shipped by courier to Lisbon, Portugal. Please confirm in writing what is included (nozzle, gauge, shield, "
               "valve, hose fittings) and the delivery time.\"",
               "Send me the reply; pay only after I have checked what is included."],
        check="Pressure gauge and removable shield included (the pilot sets the flow by weighing the water, so no flow meter).",
        send="The seller's reply and the tracking number."),
    "jlcpcb": dict(
        why="The production boards for the six heads (7 mainboards rev B, 19 cartridge boards, 7 battery boards) and two ST-934 "
            "jig interface boards. Order after the parts of order B are in your account.",
        files=["hardware/electronics/fab/st-501-prod/: st-501-prod-gerbers.zip, st-501-prod-bom.csv, st-501-prod-cpl.csv",
               "hardware/electronics/fab/st-520/: st-520-gerbers.zip, st-520-bom.csv, st-520-cpl.csv",
               "hardware/electronics/fab/st-602/: st-602-gerbers.zip, st-602-bom.csv, st-602-cpl.csv",
               "hardware/electronics/fab/st-934/: st-934-gerbers.zip, st-934-bom.csv, st-934-cpl.csv"],
        steps=["On jlcpcb.com click **Order now**, then **Add gerber file**, and choose `st-501-prod-gerbers.zip`. Check **Layers** shows 6.",
               "ST-501 rev B: **PCB Qty** 10, **PCB Thickness** 1.6, **Surface Finish** ENIG, **Inner Copper Weight** 1 oz (D61), "
               "**Via Covering** *Epoxy Filled & Capped* (D51). Leave the rest as offered.",
               "Switch **PCB Assembly** on: **Assembly Side** *Both Sides*, **PCBA Qty** 7, **Tooling holes** *Added by JLCPCB*. Click **Next**.",
               "Upload the BOM and CPL and click **Process BOM & CPL**. U3, U6, U7, U21, U23, U24, BT1, J3 and J4 must match the "
               "parts in your account (J3/J4 = USB4725-03-C). A line with no match: send me a screenshot.",
               "On the placement view check that each chip's red pin-1 dot sits on the board's pin-1 mark. **Save to cart**.",
               "ST-520: same steps, 2 layers, lead-free HASL, **PCB Qty** 20, **Assembly Side** *Both Sides*, **PCBA Qty** 19. U1 must show C2932578.",
               "ST-602: 2 layers, lead-free HASL, **PCB Qty** 10, **PCBA Qty** 7. U1 C2845123, U2 C414622; F1 (the fuse) stays "
               "unticked: it is fitted by hand.",
               "ST-934: 4 layers, lead-free HASL, **PCB Qty** 5, **PCBA Qty** 2, **Assembly Side** *Top Side*. If LM4040B30 shows "
               "short stock, pick LM4040C30IDCKR (C701882) instead: same SC-70 pads, 0.5 % (the station's calibration takes it out).",
               "Pay for all four together. Forward me the order confirmation e-mail."],
        check="PCBA 7 / 19 / 7 / 2. The board prices in this plan are estimates (◆ P1, row 17) until the order page shows them.",
        send="The order confirmation and, later, the shipping notice."),
    "jlccnc": dict(
        why="The machined product parts, the jig plates and the fixtures. The product drawings for P2 are the DFM revisions of "
            "deliverable 2, released after the P1 report: until then the files listed are the P1 revisions and must not be ordered.",
        files=["hardware/fab/cnc/ (P1 revisions: ST-207, 208, 215, 301, 302, 303 rev D, 305, 312 rev D, 313 rev D, 331); "
               "the cartridge housings ST-210/211 in aluminium come with deliverable 2",
               "hardware/production/board-jigs/step/ and drawings/ (frame ST-930-1 to -8; jigs ST-931-1 to ST-933-3, ST-932-4)",
               "hardware/production/fixtures/step/ and drawings/ (ST-901 to ST-905)"],
        steps=["Open **jlccnc.com**, click **Instant quote**, drag in the STEP files of one group (product, jigs, fixtures).",
               "Product parts: **Material** *Aluminum 6061-T6*; **Surface finish** *Bead blasting + Anodizing, black* (production "
               "colour, D88); ST-301 *Hard anodizing*. **Tolerance** *ISO 2768-m* and **Upload 2D drawing** = the matching PDF. "
               "**Threads** *Yes, as per drawing*. Quantities from the table.",
               "Jig plates ST-931/932/933 -1 to -3: **Material** *POM (Acetal), white or black*, no finish, ISO 2768-m with the PDF. "
               "ST-932-4 spindle: *Stainless steel 304*.",
               "Frame ST-930-1 to -8: *Aluminum 6061-T6*, *Anodizing, clear*, ISO 2768-m with the PDF; quantities: -4, -5 and -6 "
               "two each, the rest one each.",
               "Fixtures ST-901 to ST-904: *Aluminum 6061-T6*, *Anodizing, clear*; ST-905: *Stainless steel 304*, no finish.",
               "Click **Add to cart**. If the page asks about a thread or a tolerance, send me a screenshot before answering. Pay."],
        check="Do not order the product parts or ST-901/902 before I tell you the deliverable 2 files are released (◆ P1). "
              "Check that the frame's stop sleeves ST-930-6 come as a pair of equal length (84.20 +-0.02).",
        send="The quote page as a PDF (the instant quote's **Download quote**), then the order confirmation."),
    "jlc3dp": dict(
        why="The MJF PA12 body, tower, covers, bezels, carriers and pack shells (dyed black, D88), the TPU parts, and the four "
            "MJF fixtures. Same rule as order G: product files from deliverable 2 where the part changes.",
        files=["hardware/cad/stl/ (product parts)", "hardware/fab/cnc/ST-310-MJF.step, ST-311-MJF.step (body and tower)",
               "hardware/production/fixtures/stl/ (ST-911, ST-912, ST-913, ST-921)"],
        steps=["Open **jlc3dp.com**, click **Instant quote** and upload the files of the table.",
               "MJF parts: **Technology** *MJF*, **Material** *PA12-HP Nylon*, **Color** *Black (dyed)*. Quantities from the table "
               "(ST-315 bezel: 8, two for the seal-land squeeze test, D105).",
               "ST-316, ST-320, ST-322: **Material** *TPU 95A* (the technology the page offers for it), black.",
               "Fixtures ST-911 to ST-921: MJF PA12, grey or black (colour does not matter), quantity 1.",
               "Leave the finish as standard, click **Add to cart** and pay. Tell me if any part is far above the table."],
        check="Body and tower 6 each. MJF prices are per gram, so the estimate is close; the real figure is in the cart (◆ P1 row 17).",
        send="The cart total or the order confirmation."),
    "stepperonline": dict(
        why="Motors for 19 cartridges (18 + 1 spare of each size).",
        files=[],
        steps=["Open the motor page from the table, choose the **Germany** warehouse (DE), set the quantity, **Add to cart**.",
               "Repeat for the second motor. Pay."],
        check="13 x 17HE15-1504S (altitude, roll + spares), 7 x 17HS19-2004S1 (azimuth + spare).", send="The order confirmation."),
    "drive": dict(
        why="Pulleys, belts, magnets and the wedge pins. The 60T pulley (ST-205) is bored to the set maker's input drawing: "
            "its price and its order wait on that drawing (◆ P1, row 18).",
        files=["hardware/bom/production-parts-list.csv (the Supplier and Source columns)"],
        steps=SHOP + ["ST-205: do not order until I send its drawing; it may go to JLCCNC instead (order G)."],
        check="19 of each pulley and belt (6 x 3 + 1 spare cartridge).", send="The order confirmations."),
    "seals": dict(why="V-rings for azimuth (VA-75) and altitude and roll (VA-65 = V-65A, D104), and the roll O-ring.",
                  files=[], steps=SHOP, check="NBR, not FKM (the listing links show FKM; pick NBR on the page).", send="The confirmation."),
    "rs": dict(why="3.0 mm NBR 70 cord for the D98 cord seals (cut to length and joined at S3), RTV silicone for the pack "
                   "connector, Loctite and grease.",
               files=[], steps=SHOP + ["Cord: two 8.5 m reels of RS PRO 159-1490 cover all 8 heads' cord seals (the rows ST-323, "
                                       "ST-324 and ST-328 are the same cord; buy the reels, not 24 pieces). Add Loctite 406 to join "
                                       "the ends.", "RTV: one 82.8 ml tube of Momentive RTV162 (ST-614) is enough for every pilot pack."],
               check="2 reels of cord and 1 tube of RTV162; the per-gasket rows are for the cost model only.", send="The confirmation."),
    "gaskets": dict(
        why="The die-cut silicone foam gaskets: bezel ST-327, door ST-325 (D126, D128) and pack ST-610 (D129), and the pack "
            "window overlay ST-613 (D130).",
        files=["hardware/production/rfq/gaskets/ (CAN-RFQ-005 and the DXF/STEP files)", "hardware/production/drawings/ST-613-rev-A.pdf"],
        steps=["Gaskets: reply to the CAN-RFQ-005 supplier I recommended after the quotes, ordering 10 sets (line S of the RFQ) "
               "at the quoted price. Ask them to measure the sheet thickness (1.6 +-0.25).",
               "Overlay ST-613: ask the same converter whether it also prints and cuts it; if not, I name a label printer at G0."],
        check="10 sets of three gaskets; 10 overlays. Prices in this plan are the cost-model estimates until the quote.",
        send="The order confirmation and the thickness they measured."),
    "fasteners": dict(why="Screws and washers for six heads + 20 % (stainless at Accu, 7075 aluminium at Fastener Express).",
                      files=["hardware/bom/production-parts-list.csv"], steps=SHOP,
                      check="Round each quantity up to the shop's pack size.", send="Both confirmations."),
    "inserts": dict(why="Heat-set inserts for the MJF parts (pressed with E01/E02 at S1).", files=[], steps=SHOP,
                    check="Packs of 100: M3 6 packs, M4 1, M5 1.", send="The confirmation."),
    "camera": dict(why="Arca clamps (Sunwayfoto DDC-60i), 3/8\"-16 bushings, coin screws, bubble levels.", files=[],
                   steps=["I name the shop for these at G0 (prices are the parts-list figures)."] + SHOP,
                   check="6 clamps; 12 bushings.", send="The confirmations."),
    "electronics": dict(why="Parts that are not on a board: GNSS antenna, OLED module, the JST harness parts, the shutter jack, the OLED window.",
                        files=["hardware/electronics/ harness purchase list (as for P1)"],
                        steps=["Same shops as the P1 order (order plan wave 3), six heads' worth."] + SHOP,
                        check="OLED pin order VCC-GND-SCL-SDA (\"VGSS\").", send="The confirmations."),
    "packs": dict(why="28 cells for 7 packs, nickel strip, and the blade connectors (no part number yet: I choose it before G0; "
                      "ST-922 waits on it too).", files=[], steps=SHOP,
                  check="Molicel P50B, one lot. The cells are matched within 30 mV at S1.", send="The confirmation."),
    "accessories": dict(why="What goes in each box: hex keys, USB-C cable, quick-start card, QR labels.",
                        files=["hardware/production/packaging/quick-start-card.pdf"],
                        steps=["Quick-start card: **onlineprinters.pt**, *Postcards A6*, 4/4 colour, 300 g/m², upload the PDF, quantity 50 (smallest run)."] + SHOP,
                        check="6 of each, 50 cards.", send="The confirmations."),
    "jig_parts": dict(why="Probes, sockets, the Pico 2 H, Debug Probe, USB-UART and the Korad supply for the board-test station (D113).",
                      files=["hardware/production/board-jigs/board-jigs-cost.csv"],
                      steps=["TME first: open **tme.eu/pt**, search each INGUN number, set the quantity, **Add to cart**; the KS-050 "
                             "sockets were out of stock on 7 Dec: if still out, put them on back-order and tell me."] + SHOP,
                      check="Probe counts per jig as in board-jigs-cost.csv.", send="The confirmations."),
    "testkit": dict(why="Stand, clamp, scale, hose and feeler gauges for T12, MASS and SEAL.", files=[], steps=SHOP,
                    check="The fan, anemometer, heated box and logger come from the P1 order (D120): not here.", send="The confirmations."),
    "munbyn": dict(why="Prints the 100 x 150 mm box labels at S6.", files=[], steps=SHOP, check="RW403B, EU plug.", send="The confirmation."),
    "eurosender": dict(why="Transit test for 0002 (pilot step D) and field use of 0004-0006 (step E).", files=[],
                       steps=["On the day: open **eurosender.com**, enter Lisbon and the destination, 1 package, 10 kg, "
                              "45 x 35 x 30 cm (the RAJA box), pick the cheapest door-to-door offer, pay."],
                       check="Book the return leg at the same time.", send="The tracking numbers."),
}


def esc_md(s):
    return str(s).replace("|", "/")


def build_md(ls, summ, tot):
    L = []
    a = L.append
    a("# Canopus — P2 order plan and order guides")
    a("")
    a(f"Deliverable 12 of Phase 8, next part. {DATE}. Six P2 heads (D115). **Nothing here is ordered before gate G0** (the P1 "
      f"report, `hardware/production/pilot/README.md` section 4). Lines whose price rests on a P1 result are marked **{PEND}**, "
      "with the reason in the plan (`p2-order-plan.csv`, column *Pending P1*).")
    a("")
    a(f"**Total before VAT: EUR {tot['all']:,.0f}** in {len(ls)} lines and {len(summ)} orders: parts for six heads EUR "
      f"{tot['parts']:,.0f}; line equipment, jigs, fixtures and label printer EUR {tot['oneoff']:,.0f}; test kit EUR "
      f"{tot['kit']:,.0f}; shipping EUR {tot['ship']:,.0f}. EUR {tot['pending']:,.0f} of it ({tot['pending'] / tot['all'] * 100:.0f} %) "
      f"is {PEND}. Not in it: what P1 already bought and P2 reuses (bench tools, the T10/T11 gear of D120), and freight and "
      "duty on the reducer sets and the nozzle.")
    a("")
    a("## 1. The orders")
    a("")
    a("| Order | Supplier | Wave | Lines | EUR | " + PEND + " lines | Lead time |")
    a("|---|---|---|---|---|---|---|")
    for r in summ:
        a(f"| **{r['order']}** | {esc_md(r['supplier'])} | {r['wave'][:1]} | {r['lines']} | {r['eur']:,.2f} | "
          f"{r['pending_lines'] or '—'} | {esc_md(r['lead'])} |")
    a("")
    a("Waves: " + "; ".join(f"**{k}** {v[4:]}" for k, v in WAVES.items()) + ".")
    a("")
    a("## 2. Before any order")
    a("")
    for t in ["The P1 report is signed and the pending-P1 numbers are filled (G0 items 1-3).",
              "I have told you the deliverable 2 drawings are released (G0 item 4): only then orders G and H.",
              "The quotes are back: reducers CAN-RFQ-001, equipment CAN-RFQ-002, foam CAN-RFQ-004 (G0 item 5). I put them into "
              "this plan first, so the table you order from has the quoted prices.",
              "TPS25751DREFR for 7 mainboards is in your JLCPCB account (G0 item 6, D90).",
              "Order in wave order: A to E on day 0, then B's parts must arrive before F; G and H when released; I to U any time "
              "to arrive by pilot day 1; V during the pilot."]:
        a(f"- {t}")
    a("")
    a("**Files from the repo.** " + DOWNLOAD)
    a("")
    a("**Prices.** EUR before VAT. *parts list @100 × factor* = the 100-head price from the production parts list (6-7 Dec "
      "2026) times the small-lot factor of `p2_pilot.py` (an estimate). The order page or the quote gives the real figure: send "
      "it to me and I update the plan and the cost model.")
    for r in summ:
        g = GUIDE[r["key"]]
        a("")
        a(f"## Order {r['order']} — {r['supplier']}")
        a("")
        a(f"**Wave {r['wave'][:1]}.** {g['why']} **Lead time:** {r['lead']}." + (f" **Where:** {r['site']}" if r["site"] else ""))
        if g["files"]:
            a("")
            a("**Files:**")
            a("")
            for f in g["files"]:
                a(f"- `{f}`")
        a("")
        a("**Steps:**")
        a("")
        for i, s in enumerate(g["steps"], 1):
            a(f"- **{i}.** {s}")
        a("")
        a("| ID | Item | Qty | Part no. / file | EUR | " + PEND + " |")
        a("|---|---|---|---|---|---|")
        for x in [x for x in ls if x["order"] == r["key"]]:
            item = esc_md(x["item"])
            if x["link"]:
                item = f"[{item}]({x['link']})"
            a(f"| {x['id']} | {item} | {x['qty']} | {esc_md(x['pn']) or '—'} | {x['line_eur']:,.2f} | {'◆' if x['pending'] else ''} |")
        a(f"| | **Order {r['order']}** | | | **{r['eur']:,.2f}** | |")
        a("")
        a(f"**Check before paying:** {g['check']} **Send me:** {g['send']}")
    a("")
    a(f"## Why the {PEND} lines are pending")
    a("")
    for w in sorted({x["pending"] for x in ls if x["pending"]}):
        ids = ", ".join(sorted({x["id"] for x in ls if x["pending"] == w}))
        a(f"- **{w}** — {ids}")
    a("")
    a("## Sources")
    a("")
    a("Every price and link comes from a file in the repo, each with its own sources and reading date: "
      "`hardware/bom/production-parts-list.csv` (6-7 Dec 2026), `tools/production/equipment_rfq.py` (7 Dec), "
      "`hardware/production/board-jigs/board-jigs-cost.csv` (7 Dec), `hardware/production/fixtures/fixtures.csv` (7 Dec), "
      "`tools/production/p2_pilot.py` (test kit and shipping, 7 Dec). New this time: the O-ring cord, "
      "[RS PRO 159-1490](https://pt.rs-online.com/web/p/o-ring-cords/1591490) (3 mm NBR, 8.5 m reel; read 7 Dec 2026, "
      "also listed by [Rubix](https://uk.rubix.com/en/o-ring-cord/p-G1530022130) and "
      "[Polymax](https://www.polymax.co.uk/nbr-cord-3-mm-dia-70-shore-a) per metre). Generated by `tools/production/p2_order_plan.py`.")
    return "\n".join(L) + "\n"


def totals(ls):
    s = lambda f: round(sum(x["line_eur"] for x in ls if f(x)), 2)  # noqa: E731
    parts_ids = {l["id"] for l in P.lines()}
    return dict(all=s(lambda x: True), parts=s(lambda x: x["id"] in parts_ids and x["id"] not in ("kit",)),
                oneoff=s(lambda x: x["order"] in ("equipment", "munbyn") or x["basis"].startswith(("board jigs", "fixtures"))),
                kit=s(lambda x: x["id"] == "kit"), ship=s(lambda x: x["order"] == "eurosender"),
                pending=s(lambda x: bool(x["pending"])))


def selftest(ls, summ, tot):
    errs = []
    b = P.budget(P.lines())
    if abs(tot["all"] - b["total_est"]) > 1.0:
        errs.append(f"plan total {tot['all']} vs P2 budget {b['total_est']}")
    if abs(tot["parts"] - b["parts_est"]) > 0.5:
        errs.append(f"parts {tot['parts']} vs {b['parts_est']}")
    if abs(tot["oneoff"] - b["one_off"]) > 0.5:
        errs.append(f"one-off {tot['oneoff']} vs {b['one_off']}")
    if abs(tot["kit"] - b["test_kit"]) > 0.5 or abs(tot["ship"] - b["tests"]) > 0.5:
        errs.append("test kit or shipping")
    ids = [l["id"] for l in P.lines()]
    got = [x["id"] for x in ls if x["id"] in set(ids)]
    if sorted(got) != sorted(ids):
        errs.append("every production part exactly once")
    if abs(eq_total(EQ_LINES) - sum(x["line_eur"] for x in ls if x["order"] == "equipment")) > 0.01:
        errs.append("equipment total")
    for x in ls:
        if x["id"] in ("ST-221", "ST-222", "ST-205", "ST-210", "ST-211", "ST-310", "ST-311", "ST-501") and not x["pending"]:
            errs.append(f"{x['id']} must be pending P1")
        if x["order"] in ("equipment", "testkit", "fasteners", "stepperonline") and x["pending"]:
            errs.append(f"{x['id']} should not be pending P1")
        if x["qty"] in (0, None) or x["line_eur"] < 0:
            errs.append(f"{x['id']} qty/price")
    for k in ORDERS:
        if k not in GUIDE or not GUIDE[k]["steps"]:
            errs.append(f"no guide for {k}")
        if not any(x["order"] == k for x in ls):
            errs.append(f"order {k} has no lines")
    for g in GUIDE.values():
        for f in g["files"]:
            p = f.split(" ")[0].rstrip(":").rstrip(",")
            if p.startswith(("hardware/", "docs/", "tools/")) and not os.path.exists(os.path.join(ROOT, p)):
                errs.append(f"missing file {p}")
    q = {x["id"]: x["qty"] for x in ls}
    if q["ST-502"] != q["ST-501"] or q["ST-521"] != q["ST-520"]:
        errs.append("chips for the spare boards")
    return errs


COLS = [("Order", "order"), ("Supplier", "supplier"), ("Wave", "wave"), ("ID", "id"), ("Item", "item"), ("Qty", "qty"),
        ("Part no. / file", "pn"), ("Link", "link"), ("Unit EUR", "unit_eur"), ("Line EUR", "line_eur"), ("Price basis", "basis"),
        ("Pending P1", "pending"), ("Lead time", "lead"), ("Note", "note")]


def rows_out(ls):
    out = []
    for x in ls:
        letter, sup, wave, _s, _l = ORDERS[x["order"]]
        out.append({**x, "order": letter, "supplier": sup, "wave": WAVES[wave],
                    "pending": f"{PEND}: {x['pending']}" if x["pending"] else ""})
    return out


def write_xlsx(path, rows, summ, tot):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    sys.path.insert(0, os.path.join(ROOT, "tools", "style"))
    import turned as T
    hdr = PatternFill("solid", fgColor=T.DAY["gunmetal"].lstrip("#"))
    pend = PatternFill("solid", fgColor=T.DAY["warn_soft"].lstrip("#"))
    wb = Workbook()
    ws = wb.active
    ws.title = "Orders"
    head = ["Order", "Supplier", "Wave", "Lines", "EUR before VAT", "Pending P1 lines", "Pending P1 EUR", "Lead time"]
    ws.append(head)
    for r in summ:
        ws.append([r["order"], r["supplier"], r["wave"], r["lines"], r["eur"], r["pending_lines"], r["pending_eur"], r["lead"]])
    ws.append(["", "Total", "", sum(r["lines"] for r in summ), f"=SUM(E2:E{len(summ) + 1})", "", f"=SUM(G2:G{len(summ) + 1})", ""])
    ws2 = wb.create_sheet("Lines")
    ws2.append([c for c, _ in COLS])
    for i, r in enumerate(rows, start=2):
        ws2.append([r[k] for _, k in COLS])
        ws2.cell(i, 10).value = f"=F{i}*I{i}" if r["qty"] and abs(r["qty"] * r["unit_eur"] - r["line_eur"]) < 0.05 else r["line_eur"]
        if r["pending"]:
            for c in range(1, len(COLS) + 1):
                ws2.cell(i, c).fill = pend
    for sh, widths in ((ws, [7, 60, 40, 7, 14, 10, 14, 60]), (ws2, [7, 40, 30, 10, 60, 7, 40, 40, 10, 11, 34, 50, 40, 40])):
        for c, w in enumerate(widths, 1):
            sh.column_dimensions[chr(64 + c)].width = w
            sh.cell(1, c).font = Font(bold=True, color="FFFFFF")
            sh.cell(1, c).fill = hdr
        sh.freeze_panes = "A2"
        for row in sh.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(vertical="top", wrap_text=cell.column in (2, 5, 12))
    for c in ("E", "G"):
        for cell in ws[c][1:]:
            cell.number_format = "#,##0.00"
    for c in ("I", "J"):
        for cell in ws2[c][1:]:
            cell.number_format = "#,##0.00"
    ws.append([])
    ws.append(["", f"P2 order plan, {DATE}. Generated by tools/production/p2_order_plan.py. Pending P1 rows are shaded."])
    wb.save(path)


def main():
    ls = all_lines()
    summ = summary(ls)
    tot = totals(ls)
    errs = selftest(ls, summ, tot)
    for e in errs:
        print("FAIL", e)
    if "--check" in sys.argv:
        print("self-test", "FAIL" if errs else "OK", f"({len(ls)} lines, {len(summ)} orders, EUR {tot['all']:,.2f})")
        return 1 if errs else 0
    rows = rows_out(ls)
    with open(os.path.join(OUT, "p2-order-plan.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([c for c, _ in COLS])
        for r in rows:
            w.writerow([f"{r[k]:.2f}" if k in ("unit_eur", "line_eur") else r[k] for _, k in COLS])
    write_xlsx(os.path.join(OUT, "p2-order-plan.xlsx"), rows, summ, tot)
    json.dump(dict(date=DATE, totals=tot, orders=summ, waves=WAVES, selftest="FAIL" if errs else "OK"),
              open(os.path.join(OUT, "p2-order-plan.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    md = build_md(ls, summ, tot)
    open(os.path.join(OUT, "p2-order-guides.md"), "w", encoding="utf-8").write(md)
    from pack_plan import md_to_html, print_pdf
    hp = os.path.join(OUT, "p2-order-guides.html")
    page = md_to_html(md, "Canopus — P2 order plan and order guides").replace(">Production plan<", ">P2 pilot · order guides<")
    open(hp, "w", encoding="utf-8").write(page)
    print_pdf(hp, os.path.join(OUT, "p2-order-guides.pdf"))
    print(json.dumps(tot, indent=1))
    for r in summ:
        print(f"{r['order']} {r['eur']:>10,.2f}  {r['lines']:>3}  pending {r['pending_lines']:>3}  {r['supplier'][:60]}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
