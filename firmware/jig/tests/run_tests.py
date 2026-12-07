#!/usr/bin/env python3
"""ST-934 firmware host checks: build and run the command-layer test (tests/test_cmd.c) with the system C compiler, and check every
pin and scale in src/jig_pins.h against the board's own generator (hardware/electronics/jig-interface/design.py). Exit code = failures."""
import ast
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
JIG = HERE.parent
ROOT = JIG.parents[1]
fails = 0

# 1. the command layer against the fake hardware
with tempfile.TemporaryDirectory() as d:
    exe = pathlib.Path(d) / "test_cmd"
    cc = ["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-O1", "-fsanitize=address,undefined", "-o", str(exe),
          str(HERE / "test_cmd.c"), str(JIG / "src/cmd.c"), "-lm"]
    r = subprocess.run(cc, capture_output=True, text=True)
    if r.returncode:
        cc = [c for c in cc if not c.startswith("-fsanitize")]          # a compiler without the sanitisers
        r = subprocess.run(cc, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr)
        sys.exit(1)
    r = subprocess.run([str(exe)], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode:
        print(r.stderr[-2000:])
        fails += 1

# 2. pins: Pico pin number -> GPIO, and the net on that pin in the board generator
PICO_GPIO = {1: 0, 2: 1, 4: 2, 5: 3, 6: 4, 7: 5, 9: 6, 10: 7, 11: 8, 12: 9, 14: 10, 15: 11, 16: 12, 17: 13, 19: 14, 20: 15,
             21: 16, 22: 17, 24: 18, 25: 19, 26: 20, 27: 21, 29: 22, 31: 26, 32: 27, 34: 28}
src = (ROOT / "hardware/electronics/jig-interface/design.py").read_text()
tree = ast.parse(src)
pico_pins = None
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "PICO_PINS":
        pico_pins = eval(compile(ast.Expression(node.value), "design.py", "eval"), {"NC": None})  # noqa: S307 (our own file)
net_gpio = {net: PICO_GPIO[p] for p, net in pico_pins.items() if p in PICO_GPIO}
pins_h = (JIG / "src/jig_pins.h").read_text()
want = {"MUX_S0": "MUX_S0", "MUX_S1": "MUX_S1", "MUX_S2": "MUX_S2", "MUX_S3": "MUX_S3", "MUX_ENA": "MUX_ENA", "MUX_ENB": "MUX_ENB",
        "SDA": "SDA", "SCL": "SCL", "K1": "K1_DRV", "K2": "K2_DRV", "K3": "K3_DRV", "PWM_IN": "PWM_IN", "CAL_EN": "CAL_EN",
        "AUX1": "AUX1", "AUX2": "AUX2", "MISO": "MISO", "CS": "CS", "SCK": "SCK", "MOSI": "MOSI", "ADC_MUX": "ADC_MUX",
        "ADC_ISH": "ADC_ISH", "ADC_VL": "ADC_VLOAD"}
n_ok = 0
for macro, net in want.items():
    m = re.search(rf"#define JIG_GP_{macro}\s+(\d+)", pins_h)
    got = int(m.group(1)) if m else None
    if net_gpio.get(net) != got:
        print(f"FAIL pin {macro}: firmware GP{got}, board {net} on GP{net_gpio.get(net)}")
        fails += 1
    else:
        n_ok += 1
# peripherals the pins must belong to (RP2350 function table): I2C1 SDA/SCL on GP6/7, SPI0 RX/CS/SCK/TX on 16-19, PWM5 B on GP11, ADC0-2 on 26-28
fixed = {"SDA": 6, "SCL": 7, "MISO": 16, "SCK": 18, "MOSI": 19, "PWM_IN": 11, "ADC_MUX": 26, "ADC_ISH": 27, "ADC_VL": 28}
for macro, gp in fixed.items():
    if int(re.search(rf"#define JIG_GP_{macro}\s+(\d+)", pins_h).group(1)) != gp:
        print(f"FAIL {macro} is not on GP{gp}, the peripheral pin the HAL uses")
        fails += 1
    else:
        n_ok += 1
# mux B channel order and the divider / shunt values in the generator
muxb = None
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "MUXB":
        muxb = eval(compile(ast.Expression(node.value), "design.py", "eval"), {"NC": None})  # noqa: S307
for name, ch in (("DIV_VIN", 16), ("DIV_VDUT", 17), ("DIV_PACKP", 18), ("DIV_MID", 19), ("DIV_PACKN", 20), ("DIV_5V", 21), ("DIV_3V3", 22), ("ID", 31)):
    if muxb[ch - 16] != name:
        print(f"FAIL mux B channel {ch} is {muxb[ch - 16]}, firmware expects {name}")
        fails += 1
    else:
        n_ok += 1
if set(muxb[7:15]) == {"GND"}:
    n_ok += 1
else:
    print("FAIL mux B channels 23-30 are not all ground")
    fails += 1
checks = [("100k", "the divider's upper resistor"), ("LM4040B30", "the 3.000 V reference"), ("INA181A1", "the x20 current amplifier"),
          ('"0R1 3W"', "the 0.1 ohm shunt")]
for token, what in checks:
    if token in src:
        n_ok += 1
    else:
        print(f"FAIL {what} ({token}) not found in design.py")
        fails += 1
print(f"jig pin and scale checks: {n_ok} passed, {fails} failed")
sys.exit(fails)
