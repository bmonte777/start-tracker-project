"""ST-501 rev B (production, D105): corrections to rev A's routing result (../mainboard/st-501.routes.json, all of its
stages applied) for the GCT USB4725 sockets and the six parts placed again.

Applied by `python3 tools/fixroutes.py mainboard-prod` to st-501-prod.routes.json, which starts as a copy of rev A's
routes file. The new tracks at the sockets themselves are hand tracks in design.py; this list only takes out the routed
segments that met the old pins or now lead nowhere, and lays the short links to the parts that moved.
Coordinates: board mm, X right, Y up, seen from the front.
"""
ROUTES = "st-501-prod.routes.json"

STAGES = [
    ("usb4725", [
        # port A: the routed CC2 stub over the old pin B5 (the hand track from the new B5 to the via replaces it)
        ("drop", "A_CC2", "F", (-23.9, -16.55), (-23.9, -18.1)),
        # port B: CC1 from the old pin A5 (the hand track joins the routed track at (-39.1, -11.1))
        ("drop", "B_CC1", "F", (-39.2, -14.6), (-39.2, -13.75)), ("drop", "B_CC1", "F", (-39.2, -13.75), (-39.1, -13.65)),
        ("drop", "B_CC1", "F", (-39.1, -13.65), (-39.1, -11.1)),
        # port B: CC2 via at the old pin B5 (the new one is beside the lower right shell slot)
        ("drop", "B_CC2", "F", (-36.85, -16.1), (-36.85, -16.95)), ("drop", "B_CC2", "B", (-36.85, -16.95), (-36.55, -16.65)),
        ("dropvia", "B_CC2", (-36.85, -16.95)),
        # port B: VBUS run through the pin field to the TVS diode D6 (the hand track from B9 replaces it)
        ("drop", "VBUS_B", "F", (-39.55, -19.05), (-39.55, -16.85)), ("drop", "VBUS_B", "F", (-39.55, -16.85), (-39.65, -16.75)),
        ("drop", "VBUS_B", "F", (-39.65, -16.75), (-39.65, -15.35)), ("drop", "VBUS_B", "F", (-39.65, -15.35), (-39.65, -13.75)),
        ("drop", "VBUS_B", "F", (-39.65, -13.75), (-39.6, -13.7)), ("drop", "VBUS_B", "F", (-39.6, -13.7), (-39.6, -13.5)),
        ("drop", "VBUS_B", "F", (-39.6, -13.5), (-39.55, -13.45)), ("drop", "VBUS_B", "F", (-39.55, -13.45), (-39.55, -12.1)),
        ("drop", "VBUS_B", "F", (-39.55, -12.1), (-39.8, -11.85)), ("drop", "VBUS_B", "F", (-39.8, -11.85), (-39.8, -11.8)),
        ("drop", "VBUS_B", "F", (-36.05, -15.35), (-39.65, -15.35)),
        # the new shell slots are oval pads 1.35 x 1.10 (rev A: round 1.1): three routed tracks and one via that passed
        # close to them step away. Port A: I2C_SDA via 0.1 mm east; PDA_SCLC on the inner face round the lower left slot
        ("dropvia", "I2C_SDA", (-21.65, -12.75)), ("drop", "I2C_SDA", "B", (-21.65, -12.8), (-21.65, -12.75)),
        ("drop", "I2C_SDA", "In3", (-21.65, -12.75), (-22.1, -12.3)), ("via", "I2C_SDA", (-21.55, -12.7)),
        ("track", "I2C_SDA", "B", 0.15, [(-21.65, -12.8), (-21.55, -12.7)]),
        ("track", "I2C_SDA", "In3", 0.15, [(-21.55, -12.7), (-21.95, -12.3), (-22.1, -12.3)]),
        ("drop", "PDA_SCLC", "B", (-28.55, -16.65), (-27.15, -16.65)), ("drop", "PDA_SCLC", "B", (-27.15, -16.65), (-26.05, -17.75)),
        ("track", "PDA_SCLC", "B", 0.15, [(-28.55, -16.65), (-26.6, -16.65), (-26.05, -17.2), (-26.05, -17.75)]),
        # port B: D- on the inner face 0.2 mm further from the two left slots, and round the north of the VBUS_B pad
        # (its routed via at (-39.8, -11.8) goes; the three hand vias of that pad stay)
        ("drop", "B_DN", "B", (-38.4, -17.95), (-39.6, -16.75)), ("drop", "B_DN", "B", (-39.6, -16.75), (-39.6, -12.8)),
        ("drop", "B_DN", "B", (-39.6, -12.8), (-40.45, -11.95)), ("drop", "B_DN", "B", (-40.45, -11.95), (-40.45, -11.6)),
        ("dropvia", "VBUS_B", (-39.8, -11.8)),
        ("track", "B_DN", "B", 0.2, [(-38.4, -17.95), (-39.4, -16.95), (-39.4, -12.4), (-40.2, -11.6), (-40.45, -11.6)]),
        # port B: the ground via of R34 moves into R34's pad, clear of the new CC1 track
        ("drop", "GND", "B", (-38.35, -11.4), (-38.35, -12.25)), ("dropvia", "GND", (-38.35, -12.25)), ("via", "GND", (-38.19, -11.2)),
    ]),
    ("moved-parts", [
        # D4, 1.3 mm north-east, pad 1 (A_CC1) at (-17.75, -14.4) next to the CC1 via, pad 2 (GND) at (-17.75, -12.3):
        # its two A_CC1 links start from the new pad; the old ground link and its via go
        ("drop", "A_CC1", "F", (-18.45, -14.6), (-17.95, -14.1)),
        ("track", "A_CC1", "F", 0.15, [(-17.75, -14.4), (-17.95, -14.2), (-17.95, -14.1)]),
        ("drop", "A_CC1", "F", (-18.75, -15.0), (-18.75, -15.85)),
        ("track", "A_CC1", "F", 0.15, [(-17.75, -14.4), (-18.25, -14.4), (-18.75, -14.9), (-18.75, -15.85)]),
        ("drop", "GND", "F", (-18.75, -17.1), (-18.75, -17.5)), ("dropvia", "GND", (-18.75, -17.5)),
        # R21, 0.2 mm north
        ("drop", "PDA_LDO3V3", "F", (-32.05, -12.15), (-31.95, -12.15)),
        ("track", "PDA_LDO3V3", "F", 0.2, [(-32.05, -12.15), (-31.75, -11.85)]),
        ("drop", "PDA_SCLC", "F", (-31.55, -11.1), (-30.95, -11.7)),
        ("track", "PDA_SCLC", "F", 0.15, [(-31.55, -10.95), (-30.95, -11.55), (-30.95, -11.7)]),
        # TP12 (VBUS_A): the old stub goes; the pad now sits on the inner face beside the VBUS_A via at (-30.35, -11.4)
        ("drop", "VBUS_A", "F", (-31.3, -13.7), (-30.35, -12.75)), ("drop", "VBUS_A", "F", (-30.35, -12.75), (-30.35, -11.4)),
        ("track", "VBUS_A", "B", 0.3, [(-30.0, -11.35), (-30.35, -11.4)]),
        # TP15 (PDA_LDO3V3): the branch down between the sockets goes; new stub to the track north of the controller
        ("drop", "PDA_LDO3V3", "F", (-32.05, -12.15), (-32.4, -12.5)), ("drop", "PDA_LDO3V3", "F", (-32.4, -12.5), (-32.4, -15.7)),
        ("drop", "PDA_LDO3V3", "F", (-32.4, -15.7), (-31.75, -16.35)),
        ("track", "PDA_LDO3V3", "F", 0.15, [(-29.05, -6.25), (-29.05, -6.7)]),
        # TP20 (PDB_SDAC): its pad joined the front-face branch to the via of the inner-face run along the west edge;
        # a short track now does that, and the pad gets a stub to the track north of port B
        ("track", "PDB_SDAC", "F", 0.15, [(-44.75, -13.8), (-44.55, -14.0), (-44.55, -14.2)]),
        ("track", "PDB_SDAC", "F", 0.15, [(-44.3, -9.45), (-44.025, -9.725)]),
        # TP21 (PDB_SCLC): the branch from R32 goes; new stub to the track north of port B
        ("drop", "PDB_SCLC", "F", (-43.2, -15.25), (-44.15, -16.2)), ("drop", "PDB_SCLC", "F", (-43.2, -13.25), (-43.2, -15.25)),
        ("drop", "PDB_SCLC", "F", (-44.55, -11.9), (-43.2, -13.25)), ("drop", "PDB_SCLC", "F", (-44.55, -11.4), (-44.55, -11.9)),
        ("track", "PDB_SCLC", "F", 0.15, [(-43.6, -2.6), (-43.85, -2.6)]),
    ]),
]
