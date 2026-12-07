"""User-guide figures (docs/09-user-guide.md), redrawn in the Canopus "Turned" style (D118).

Writes docs/img/09-button-map.{png,svg}, 09-connection-order.{png,svg}, 09-polar-alignment.{png,svg}.
The content is the earlier figures' content unchanged; only the drawing is new.

Run from the repo root:  python3 tools/figures/user_guide_figures.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import turned_draw as D  # noqa: E402
from turned_draw import T, Circle, FancyBboxPatch, Polygon  # noqa: E402


def button_map():
    fig, ax = D.canvas(672, 352)
    D.title(ax, "Two buttons change page, one acts, one holds night mode", y=22)
    # the OLED, 8 lines
    ax.add_patch(FancyBboxPatch((204, 46), 264, 116, boxstyle="round,pad=0,rounding_size=7", fc=T.FIG["bg"],
                                ec=T.FIG["node_line"], lw=0.9))
    ax.add_patch(FancyBboxPatch((214, 55), 244, 17, boxstyle="round,pad=0,rounding_size=3", fc=T.GV_GROUP["active"], ec="none"))
    D.text(ax, 221, 63.5, "tracking bat 83%", size=10)
    for y, s in ((88, "RA 05h16m41.4s"), (104, "Dec +45 59 53"), (120, "Az 312.40 Alt 41.20"), (146, "4: stop tracking")):
        D.text(ax, 221, y, s, size=10)
    ax.add_patch(Circle((494, 104), 7, fc=T.GV_GROUP["active"], ec=T.FIG["data"], lw=1.2))
    D.text(ax, 511, 104, "Status light", size=10)
    # buttons
    acts = ("hold 3 s: night mode", "previous page", "next page", "the page action (line 8)")
    for i, (x, act) in enumerate(zip((21, 177, 332, 488), acts), 1):
        cx = x + 67.5
        D.line(ax, [(cx, 199), (cx, 226)], color=T.FIG["node_line"], lw=0.8)
        ax.add_patch(Circle((cx, 185), 14, fc=T.FIG["bg"], ec=T.FIG["node_line"], lw=0.9))
        D.text(ax, cx, 185, str(i), size=10, weight=600, ha="center")
        D.box(ax, x, 226, 135, 49, f"Button {i}", act, align="center")
    D.box(ax, 21, 293, 601, 39, "Hold 1 and 4 together for 1 s: every axis ramps to rest and holds", kind="fault", align="center")
    D.save(fig, "docs/img/09-button-map")


def connection_order():
    fig, ax = D.canvas(672, 352)
    D.title(ax, "The app tries four ways in turn and confirms each with the head", y=25)
    tries = ("1  The last head you used", "2  mDNS on your network (canopus.local)", "3  Alpaca discovery, UDP 32227",
             "4  The head's own Wi-Fi, 192.168.4.1")
    ys = (67, 131, 195, 258)
    for y, s in zip(ys, tries):
        D.box(ax, 21, y, 262, 42, None, kind="default")
        D.text(ax, 35, y + 21, s, size=10)
        D.arrow(ax, [(283, y + 21), (346, y + 21)])
    D.text(ax, 314, 78, "found", size=9, color=T.DAY["muted"], ha="center")
    for y in ys[:-1]:
        D.arrow(ax, [(152, y + 42), (152, y + 63)], label="not found", at=(161, y + 53))
    D.box(ax, 347, 67, 141, 233, "Confirm", "asks the head for\nits info page and\nWebSocket address", align="center", kind="plain")
    D.arrow(ax, [(488, 184), (529, 184)], kind="data", lw=1.3)
    D.box(ax, 530, 162, 121, 43, "Connected", kind="active", align="center")
    D.text(ax, 21, 329, "Link lost: the app tries again after 1, 2, 5, 5 … s and catches up with the head when it is back.",
           size=9.5, color=T.DAY["muted"])
    D.save(fig, "docs/img/09-connection-order")


def polar_alignment():
    fig, ax = D.canvas(672, 254)
    D.title(ax, "Measure, adjust, measure again until the polar axis is within 2′", y=25)
    for x, w, s in ((21, 149, "Wedge = latitude"), (191, 148, "Aim at the pole"), (347, 148, "Measure: 3 solves")):
        D.box(ax, x, 76, w, 42, s, align="center")
    D.arrow(ax, [(170, 97), (190, 97)])
    D.arrow(ax, [(339, 97), (346, 97)])
    D.arrow(ax, [(421, 118), (421, 171)])
    ax.add_patch(Polygon([(421, 172), (477, 203.5), (421, 235), (365, 203.5)], closed=True, fc=T.FIG["bg"],
                         ec=T.FIG["node_line"], lw=0.9))
    D.text(ax, 421, 203.5, "Within 2′?", size=10, weight=600, ha="center")
    D.box(ax, 502, 182, 149, 42, "Lock the knobs", kind="active", align="center")
    D.arrow(ax, [(477, 203.5), (501, 203.5)], kind="data", lw=1.3, label="yes", at=(489, 193), ha="center")
    D.box(ax, 182, 182, 149, 42, "Turn screw or tripod", align="center")
    D.arrow(ax, [(365, 203.5), (332, 203.5)], label="no", at=(348, 193), ha="center")
    D.arrow(ax, [(256, 182), (256, 145), (368, 145), (368, 119)], label="measure again", at=(312, 134), ha="center")
    D.text(ax, 256, 239, "latitude screw ≈ 55′ per turn", size=9.5, color=T.DAY["muted"], ha="center")
    D.save(fig, "docs/img/09-polar-alignment")


if __name__ == "__main__":
    button_map()
    connection_order()
    polar_alignment()
