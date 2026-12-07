"""Cost of the jig interface board ST-934 rev A from its own BOM (hardware/electronics/jig-interface/st-934.model.json),
assembled by JLCPCB, plus the Raspberry Pi Pico 2 H that plugs into its sockets. Used by board_jigs.py (STATION line).

Sources:
  Part prices, stock and basic/extended: LCSC product API and jlcsearch, read 7 Dec 2026 -> st934_lcsc.json (snapshot).
  JLCPCB assembly fees (help centre "PCB assembly price" and "PCB assembly FAQs", read 7 Dec 2026): Economic set-up USD 8.18,
    stencil USD 4.93, extended part USD 3.07 per unique part (the higher of the published figures), SMT USD 0.0016 per joint,
    hand-soldered through-hole USD 3.50 + USD 0.0173 per joint.
    https://jlcpcb.com/help/article/pcb-assembly-price  https://jlcpcb.com/help/article/98-pcb-assembly-faqs
  Bare board 100 x 90 mm, 4 layers (inner ground and 3.3 V planes), 5 pieces: estimate. JLCPCB advertises 1-4 layer boards
    "from USD 2" for 5 x 100 x 100 mm and raised FR4 prices on 3 Aug 2026 (jlcpcb.com/pcb-campaign,
    jlcpcb.com/news/jlcpcb-fr4-pcb-price-adjustment-august2026); USD 20 is taken until the Gerber upload quote. Shipping: estimate.
  Raspberry Pi Pico 2 H SC1632: TME, EUR 5.36 net at 1 (search result of the TME product page, 7 Dec 2026)
    https://www.tme.eu/lu/en/details/sc1632/raspberry-pi-embedded/raspberry-pi/raspberry-pi-pico-2-h/
One order: 5 bare boards, 2 assembled (JLCPCB's smallest assembly batch; the second is the station's spare).
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MODEL = os.path.join(ROOT, "hardware", "electronics", "jig-interface", "st-934.model.json")
USD_EUR = round(1 / 1.0801, 4)        # ECB 4 Dec 2026, as the cost model

ASSEMBLED = 2
FEES = dict(setup=8.18, stencil=4.93, extended_each=3.07, smt_joint=0.0016, tht_setup=3.50, tht_joint=0.0173)
BARE_5 = 20.00                         # USD, 5 x 4-layer 100 x 90 mm, est (quote at the Gerber upload)
SHIPPING = 20.00                       # USD, est
PICO2H = (5.36, "TME (LU page), net", "https://www.tme.eu/lu/en/details/sc1632/raspberry-pi-embedded/raspberry-pi/raspberry-pi-pico-2-h/")
THT_PREFIX = ("PinSocket", "IDC-Header", "TerminalBlock", "Relay_")


def pads(fp):
    """Solder joints per part, from the footprint name."""
    name = fp.split(":")[-1]
    for key, n in (("1x20", 20), ("2x20", 40), ("1x03", 3), ("HK4100F", 6), ("SSOP-24", 24), ("SOIC-8", 8), ("SOT-23-6", 6),
                   ("SOT-353", 5), ("SOT-23", 3)):
        if key in name:
            return n
    return 2


def estimate():
    model = json.load(open(MODEL))
    lcsc = json.load(open(os.path.join(HERE, "st934_lcsc.json")))
    need, smt, tht = {}, 0, 0
    for p in model["parts"]:
        code = p.get("fields", {}).get("LCSC")
        if not code or not p.get("bom", True) or p.get("dnp"):
            continue
        need[code] = need.get(code, 0) + 1
        j = pads(p["footprint"])
        if any(t in p["footprint"] for t in THT_PREFIX):
            tht += j
        else:
            smt += j
    lines, parts = [], 0.0
    for code, n in sorted(need.items()):
        d = lcsc[code]
        qty = max(n * ASSEMBLED + (2 if n * ASSEMBLED < 20 else 5), d["minbuy"] or 1)   # a few spare, as JLCPCB asks
        price = [pr for brk, pr in d["prices"] if brk <= qty][-1] if any(brk <= qty for brk, _ in d["prices"]) else d["prices"][0][1]
        cost = qty * price
        parts += cost
        lines.append(dict(lcsc=code, mpn=d["model"], per_board=n, bought=qty, usd_each=price, usd=round(cost, 2), basic=d["basic"], stock=d["stock"]))
    extended = sum(1 for l in lines if not l["basic"])
    fees = (FEES["setup"] + FEES["stencil"] + extended * FEES["extended_each"] + smt * ASSEMBLED * FEES["smt_joint"]
            + FEES["tht_setup"] + tht * ASSEMBLED * FEES["tht_joint"])
    usd = BARE_5 + parts + fees + SHIPPING
    eur = usd * USD_EUR
    return dict(lines=lines, parts_usd=round(parts, 2), fees_usd=round(fees, 2), extended=extended, smt_joints=smt, tht_joints=tht,
                bare_usd=BARE_5, ship_usd=SHIPPING, order_usd=round(usd, 2), order_eur=round(eur, 2), boards=ASSEMBLED,
                pico2h_eur=PICO2H[0], low_stock=[l["mpn"] for l in lines if l["stock"] < 50 * l["per_board"]])


if __name__ == "__main__":
    e = estimate()
    for l in e["lines"]:
        print(f"{l['lcsc']:10} {l['mpn'][:26]:26} x{l['per_board']:2} buy {l['bought']:4} @ {l['usd_each']:.4f} = {l['usd']:6.2f} {'basic' if l['basic'] else 'EXT'}")
    print(f"parts USD {e['parts_usd']}, fees USD {e['fees_usd']} ({e['extended']} extended, {e['smt_joints']} SMT + {e['tht_joints']} THT joints per board), "
          f"bare {e['bare_usd']}, shipping {e['ship_usd']} -> USD {e['order_usd']} = EUR {e['order_eur']} for {e['boards']} boards; Pico 2 H EUR {e['pico2h_eur']}")
    print("low stock:", e["low_stock"])
