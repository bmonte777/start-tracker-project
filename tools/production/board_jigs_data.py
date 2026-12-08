"""Probe classes and bought-part prices for the board jigs (tools/production/board_jigs.py).

Sources, all read on 7 Dec 2026 (TME Portugal prices are net, without VAT; 'page' = read on the shop's own page):
  INGUN GKS-100 / GKS-050 data: maker datasheets (barrel, stroke, preload, force at working stroke, grid)
    https://us.ingun.com/media/a4/46/6e/1752239080/INGUN_GKS-100_306_229_A_2200_GKS-100-0532_EN_Datasheet.pdf
    https://ingun.com/media/e1/f8/ec/1752227927/INGUN_GKS-050_297_050_A_2000_GKS-050-0025_EN_Datasheet.pdf
    https://ingun.com/media/d2/19/7b/1752274247/INGUN_KS-050_E08_KS-050E08_EN_Datasheet.pdf  (hole 0.98-1.00 mm)
    https://ingun.com/KS-100-30-G/KS-10030G  (KS-100 30 G: hole 1.69-1.70 mm in FR4)
  Prices: TME Portugal product pages (see the url in each entry).
  ST-930 frame (read 7 Dec 2026): Destaco 603/608 catalogue MC-SLA 5-6
    https://s3.us-west-2.amazonaws.com/catsy.1004/603_608+Series+-+Catalog+Pages+-+EN+A4+-+3217.pdf ; THK LMF table
    https://tech.thk.com/en/products/pdfs/en_a04_052.pdf ; INGUN KS-100 30 G / KS-050 30 E08 datasheets (lengths).
"""
TME = "https://www.tme.eu/pt/details/"

# One class per probe family. pitch_min: the smallest centre distance two probes of this class can stand at (the
# grid the maker gives; for the 3 mm power tip, the tip itself plus 0.5 mm). hole_d: the receptacle's mounting hole.
# stroke_w / stroke_max: recommended working stroke and maximum stroke (datasheet). f_w: spring force at working stroke.
PROBE_CLASSES = {
    "std": dict(probe="INGUN GKS-100 214 130 A 2000", tip="4-point crown, 1.3 mm, steel, gold", grid=2.54,
                pitch_min=2.54, hole_d=1.70, receptacle="INGUN KS-100 30 G", stroke_w=4.3, stroke_max=6.35, f_w=2.0,
                amps=5, use="1.0 mm round test points"),
    "power": dict(probe="INGUN GKS-100 306 300 A 3000", tip="serrated, 3.0 mm, CuBe, gold", grid=2.54,
                  pitch_min=3.5, hole_d=1.70, receptacle="INGUN KS-100 30 G", stroke_w=4.3, stroke_max=6.35, f_w=3.0,
                  amps=8, use="battery and pack pads (up to 3 A; two probes per pad where room)"),
    "fine": dict(probe="INGUN GKS-050 214 050 A 2000", tip="4-point crown, 0.5 mm, steel, gold", grid=1.27,
                 pitch_min=1.27, hole_d=1.00, receptacle="INGUN KS-050 30 E08", stroke_w=4.3, stroke_max=6.35, f_w=2.0,
                 amps=2, use="Tag-Connect TC2030 pads (1.27 mm) and test points closer than 2.54 mm"),
}

# (item, unit price EUR net at the quantity break, break, shop, url, read)
PART_PRICES = {
    "INGUN GKS-100 214 130 A 2000": (2.81, 10, "TME PT", TME + "gks-100-0008/test-probes/ingun/gks-100-214-130-a-2000/", "page"),
    "INGUN GKS-100 306 300 A 3000": (2.63, 10, "TME PT", TME + "gks-100-0244/test-probes/ingun/gks-100-306-300-a-3000/", "page"),
    "INGUN GKS-050 214 050 A 2000": (3.23, 10, "TME PT", TME + "gks-050-0002/", "page"),
    "INGUN KS-100 30 G": (0.61, 10, "TME PT", TME + "ks-10030g/test-probe-sockets/ingun/ks-100-30-g/", "page"),
    "INGUN KS-050 30 E08": (1.96, 10, "TME PT (0 in stock on 7 Dec: order early)", TME + "ks-05030e08/", "page"),
    # ST-930 frame, rev B (8 Dec 2026). The Destaco DE201 (201-U) of rev A is dropped: 440 N and 15.9 mm under its bar
    # (Destaco catalogue MC-VHD 11-12) cannot drive the platen's 30+ mm stroke (Q100 → D123).
    "Destaco 603-M straight-line toggle clamp": (74.37, 1, "Partao (DE603M, in stock)", "https://partao.com/destaco-de603m-clamp-destaco.html", "page"),
    "LMF12UU flanged linear bushing": (4.88, 1, "DHM (IT)", "https://www.dhm-online.com/en/linear-bushings-with-round-flange/315-round-flange-linear-bearing-lmf12uu.html", "page"),
    "Raspberry Pi Debug Probe SC0889": (11.11, 1, "TME PT", TME + "sc0889/", "page"),
    "Pololu 1317 CP2102N USB-UART (DTR + RTS)": (13.27, 1, "DigiKey PT", "https://www.digikey.pt/en/products/detail/pololu/1317/18069949", "page"),
    "TI EV2400 gauge interface": (234.36, 1, "DigiKey PT", "https://www.digikey.pt/en/products/detail/texas-instruments/EV2400/2749408", "page"),
    "OWON SPE3102 bench supply, USB SCPI": (92.55, 3, "TME PT", TME + "spe3102/", "page"),
    # two channels: the ST-602 jig needs two cells in series (equipment list E07 alternative, read 7 Dec 2026)
    "Korad KA3305P two-channel programmable supply": (217.65, 1, "welectron (DE)", "", "listed in CAN-RFQ-002 as the E07 alternative; VAT basis and page to recheck at order"),
    "OWON XDM1041 bench DMM, USB SCPI": (109.21, 1, "TME PT", TME + "xdm1041/", "page"),
    "Raspberry Pi Pico 2 H SC1632": (5.36, 1, "TME (LU page)", "https://www.tme.eu/lu/en/details/sc1632/raspberry-pi-embedded/raspberry-pi/raspberry-pi-pico-2-h/",
                                     "search result"),
}
# Comparison: custom fixtures bought ready-made (7 Dec 2026)
SERVICES = [
    ("Makerfabs, pogo jig from Gerber + pad list", "from USD 55; no published price for about 30 probes",
     "https://makerfabs.com/testing-jig-fixture-customizing-service.html", "page"),
    ("Alibaba seller, bakelite/aluminium fixture with toggle clamp", "USD 600 (1-9), 500 (10-19)",
     "https://www.alibaba.com/product-introduction/PCB-Testing-Jig-PCBA-Test-Fixture_1600801782174.html", "page"),
    ("Blue Clover Devices miniMAX (110 x 60 mm area)", "USD 1,300 replacement cassette (page); about 1,800 fixture (snippet)",
     "https://bcdevices.com/products/3d-printed-test-fixture-mini-copy-1", "page / snippet"),
]
