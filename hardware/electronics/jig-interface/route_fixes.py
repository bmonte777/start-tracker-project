"""ST-934 rev A: hand corrections to the routing result (st-934.routes.json).

Applied by `python3 tools/fixroutes.py jig-interface` after the router and the closing pass, before `layout.py`.
Coordinates: board mm, X right, Y up, seen from the front.
"""
ROUTES = "st-934.routes.json"

STAGES = [
    ("vin-on-top", [
        # The supply current (up to 1.5 A) from the terminal block J2 to the shunt R_SH went down to the back through one
        # 0.3 mm via and up again through another, because the PACKP sense track (0.3 mm) crossed its way on the front.
        # VIN now stays on the front at 1.0 mm; that piece of PACKP goes to the back instead.
        ("drop", "VIN", "B", (-23.4, 32.15), (-25.5, 34.25)), ("drop", "VIN", "B", (-25.5, 34.25), (-25.55, 34.25)),
        ("dropvia", "VIN", (-23.4, 32.15)), ("dropvia", "VIN", (-25.55, 34.25)),
        ("track", "VIN", "F", 1.0, [(-25.55, 34.25), (-23.4, 32.15)]),
        ("drop", "PACKP", "F", (-24.65, 35.15), (-24.65, 28.45)), ("drop", "PACKP", "F", (-24.65, 28.45), (-36.8, 16.3)),
        ("via", "PACKP", (-24.65, 35.15)), ("via", "PACKP", (-25.6, 27.5)),
        ("track", "PACKP", "B", 0.3, [(-24.65, 35.15), (-24.65, 28.45), (-25.6, 27.5)]),
        ("track", "PACKP", "F", 0.3, [(-25.6, 27.5), (-36.8, 16.3)]),
    ]),
]
