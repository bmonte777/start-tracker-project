"""The real board-test station (S1, D113) behind window.StNative.jigCommand: one station line in, one JSON object out, the
same lines the simulated station answers (app/shared/jigsim.js) and the station script sends (app/shared/boardtest.js).

Devices:
  * ST-934 jig interface board (Pico 2, firmware/jig/): USB serial, one text line in, one JSON line out. Every ST-934
    command (id, mux, adc, ishunt, relay, vload, spi, smb, pwm, pin, status) is passed through as it is.
  * Korad KA3305P two-channel supply over its USB serial port: 9600 baud, 8N1, commands with no line ending
    (RND 320-KA series remote control syntax V2.0; sigrok wiki "Korad KAxxxxP series"). The two channels are wired in series
    on ST-934's J2: CH1 between GND and MID, CH2 between MID and VIN. "psu set V A" splits V over the two channels;
    "psu cells V1 V2 A" sets the lower and upper cell (the ST-602 cell simulator).
  * esptool (ESP32-S3 over the CP2102N USB-UART on J5), OpenOCD (RP2354A over the Debug Probe on J6), picotool
    (RP2354A in BOOTSEL over USB): run as subprocesses.
  * The ESP32-S3 console on the same USB-UART: "uart <key> [arg]".

Settings: <factory folder>/station.json (ports, tool paths, image files), written with defaults on first use.
Calibration: <factory folder>/station-cal.json, {"<ch>": [gain, offset]} applied to "adc" answers (station-side, D113 notes).
"""
import json
import os
import re
import shlex
import subprocess
import threading
import time

from .paths import factory_dir

DEFAULTS = {
    "jig_port": "auto",            # ST-934: "auto" finds the Pico 2 USB serial that answers "id" with ST-934
    "psu_port": "auto",            # KA3305P: "auto" finds the port that answers *IDN? with KORAD
    "uart_port": "auto",           # CP2102N on J5: "auto" = USB 10C4:EA60
    "uart_baud": 115200,
    "esptool": "esptool",
    "esp_baud": 921600,
    "openocd": "openocd",
    "openocd_args": ["-f", "interface/cmsis-dap.cfg", "-f", "target/rp2350.cfg", "-c", "adapter speed 5000"],
    "picotool": "picotool",
    "images": {
        "bringup": {"esp": [["0x0", "images/bringup/esp32s3-bringup-merged.bin"]], "rp_elf": "images/bringup/rp2354a-bringup.elf",
                    "rp_uf2": "images/bringup/rp2354a-bringup.uf2"},
        "release": {"esp": [["0x0", "images/release/esp32s3-merged.bin"]], "rp_elf": "images/release/rp2354a.elf",
                    "rp_uf2": "images/release/rp2354a.uf2"},
    },
    "timeouts_s": {"jig": 3, "flash_esp": 180, "flash_rp": 120, "uart": 30, "uart_L": 120, "boot": 40},
}

JIG_COMMANDS = {"id", "mux", "adc", "ishunt", "relay", "vload", "spi", "smb", "pwm", "pin", "status", "help"}
PICO_VID = 0x2E8A
CP210X = (0x10C4, 0xEA60)

# What the ESP32-S3 prints on its console (UART0 on J5 and USB port A). Release image: ESP-IDF prints
# "App version: x" at boot; after the RP2354A check, st_app/ota.cpp prints the one line
# "RP2354A firmware 0.1.0 (MOTR), link protocol 1" (st_link_version_line), or "RP2354A firmware check failed: ...".
# Bring-up image: menu item 7 prints the same line; menu item H holds the motor rail ("uart H 10|16|0").
# firmware/tests/unit/test_bringup.cpp reads RE_RP_VER from this file and checks it against the firmware's line.
RE_ESP_VER = re.compile(r"(?:App version:\s*|ESP32-S3 image\s+)(\S+)")
RE_RP_VER = re.compile(r"RP2354A firmware\s+(\d+\.\d+\.\d+[\w.+-]*)")
RE_VERDICT = re.compile(r"\b(PASS|FAIL)\b")


def _serial():
    import serial  # pyserial, imported late so the rest of the app runs without it
    return serial


def load_settings(root=None):
    root = root or factory_dir()
    p = root / "station.json"
    s = json.loads(json.dumps(DEFAULTS))
    if p.exists():
        user = json.loads(p.read_text(encoding="utf-8"))
        for k, v in user.items():
            if isinstance(v, dict) and isinstance(s.get(k), dict):
                s[k].update(v)
            else:
                s[k] = v
    else:
        root.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(DEFAULTS, indent=2), encoding="utf-8")
    s["_root"] = str(root)
    return s


# ---------------------------------------------------------------- ST-934
class Jig:
    def __init__(self, port, timeout=3.0):
        self.port = port
        self.port.timeout = timeout

    def cmd(self, line):
        self.port.reset_input_buffer()
        self.port.write((line.strip() + "\n").encode("ascii"))
        raw = self.port.readline()
        if not raw:
            raise RuntimeError("ST-934 did not answer: check its USB cable")
        try:
            return json.loads(raw.decode("ascii", "replace"))
        except ValueError:
            raise RuntimeError(f"ST-934 answered something that is not JSON: {raw[:60]!r}") from None


# ---------------------------------------------------------------- KA3305P
class Ka3305p:
    """KA3305P remote control: no terminator; a query answers a fixed-length string (V "07.40", A "0.092")."""
    GAP_S = 0.06          # the supply drops a command that follows the last one too closely

    def __init__(self, port):
        self.port = port
        self.port.timeout = 0.4
        self._last = 0.0

    def _w(self, s):
        dt = time.monotonic() - self._last
        if dt < self.GAP_S:
            time.sleep(self.GAP_S - dt)
        self.port.reset_input_buffer()
        self.port.write(s.encode("ascii"))
        self._last = time.monotonic()

    def _q(self, s, n):
        self._w(s)
        data = self.port.read(n)
        extra = self.port.read(self.port.in_waiting or 0) if hasattr(self.port, "in_waiting") else b""
        txt = (data + extra).decode("ascii", "replace")
        m = re.match(r"\s*(\d+\.\d+)", txt)            # ISET? may add one stray byte: keep the number only
        if not m:
            raise RuntimeError(f"KA3305P: no answer to {s}")
        return float(m.group(1))

    def idn(self):
        self._w("*IDN?")
        time.sleep(0.2)
        return self.port.read(64).decode("ascii", "replace").strip()

    def set(self, v, a):
        v1 = round(v / 2, 2)
        self.cells(v1, round(v - v1, 2), a)

    def cells(self, v1, v2, a):
        if not (0 <= v1 <= 30 and 0 <= v2 <= 30 and 0 <= a <= 5):
            raise RuntimeError("psu: 0-30 V and 0-5 A per channel")
        self._w("TRACK0")                               # independent: the series link is the wiring on J2
        for ch, v in ((1, v1), (2, v2)):
            self._w(f"VSET{ch}:{v:05.2f}")
            self._w(f"ISET{ch}:{a:05.3f}")

    def on(self, state):
        self._w("OUT1" if state else "OUT0")             # both channels together

    def meas(self):
        v = self._q("VOUT1?", 5) + self._q("VOUT2?", 5)
        i = self._q("IOUT1?", 5)                          # in series both channels carry the same current
        return {"v": round(v, 3), "i": round(i, 4)}

    def status(self):
        self._w("STATUS?")
        b = self.port.read(1)
        if not b:
            raise RuntimeError("KA3305P: no status")
        s = b[0]
        return {"ch1_cv": bool(s & 1), "ch2_cv": bool(s & 2), "track": (s >> 2) & 3, "out": bool(s & 0x40)}


# ---------------------------------------------------------------- the station
class Station:
    """Owns the three serial ports and runs one station line at a time. open_port(name, baud) is injectable for tests;
    run(argv, timeout) too (subprocess.run by default)."""

    def __init__(self, settings=None, open_port=None, run=None, list_ports=None):
        self.s = settings or load_settings()
        self._open_port = open_port or self._pyserial_open
        self._run = run or self._subprocess_run
        self._list_ports = list_ports or self._pyserial_list
        self._lock = threading.Lock()
        self.jig = self.psu = None
        self._uart = None
        self.cal = self._load_cal()

    # -- ports
    @staticmethod
    def _pyserial_open(name, baud):
        return _serial().Serial(name, baud, timeout=1, write_timeout=2)

    @staticmethod
    def _pyserial_list():
        from serial.tools import list_ports
        return [{"device": p.device, "vid": p.vid, "pid": p.pid, "product": p.product or ""} for p in list_ports.comports()]

    def _load_cal(self):
        p = os.path.join(self.s["_root"], "station-cal.json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return {int(k): tuple(v) for k, v in json.load(f).items()}
        return {}

    def _find(self, want, probe):
        ports = self._list_ports()
        ordered = [p for p in ports if want(p)] + [p for p in ports if not want(p)]
        for p in ordered:
            try:
                h = self._open_port(p["device"], 115200)
                if probe(h):
                    return h
                h.close()
            except Exception:  # noqa: BLE001  (busy or not ours: try the next)
                continue
        return None

    def _jig(self):
        if self.jig is None:
            name = self.s["jig_port"]

            def probe(h):
                return Jig(h, 1.0).cmd("id").get("id") == "ST-934"
            if name == "auto":
                h = self._find(lambda p: p.get("vid") == PICO_VID, probe)
                if h is None:
                    raise RuntimeError("ST-934 not found: plug its USB cable into the station laptop")
            else:
                h = self._open_port(name, 115200)
            self.jig = Jig(h, float(self.s["timeouts_s"]["jig"]))
        return self.jig

    def _psu(self):
        if self.psu is None:
            name = self.s["psu_port"]
            if name == "auto":
                def probe(h):
                    h.baudrate = 9600
                    return Ka3305p(h).idn().upper().startswith("KORAD")
                h = self._find(lambda p: p.get("vid") not in (PICO_VID, CP210X[0]), probe)
                if h is None:
                    raise RuntimeError("KA3305P not found: switch it on and plug its USB cable in")
            else:
                h = self._open_port(name, 9600)
            self.psu = Ka3305p(h)
        return self.psu

    def _uart_port(self):
        name = self.s["uart_port"]
        if name == "auto":
            for p in self._list_ports():
                if (p.get("vid"), p.get("pid")) == CP210X:
                    return p["device"]
            raise RuntimeError("USB-UART (CP2102N) not found: plug it in")
        return name

    def close(self):
        for h in (self.jig and self.jig.port, self.psu and self.psu.port, self._uart):
            try:
                h and h.close()
            except Exception:  # noqa: BLE001
                pass
        self.jig = self.psu = self._uart = None

    # -- subprocesses
    @staticmethod
    def _subprocess_run(argv, timeout):
        flags = 0x08000000 if os.name == "nt" else 0        # CREATE_NO_WINDOW
        r = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, creationflags=flags)
        return r.returncode, (r.stdout or "") + (r.stderr or "")

    def _image(self, name, key):
        imgs = self.s["images"].get(name)
        if not imgs or key not in imgs:
            raise RuntimeError(f"no {key} file for image '{name}' in station.json")
        v = imgs[key]
        fix = (lambda p: p if os.path.isabs(p) else os.path.join(self.s["_root"], p))
        if isinstance(v, list):
            out = [[off, fix(p)] for off, p in v]
            missing = [p for _, p in out if not os.path.exists(p)]
        else:
            out = fix(v)
            missing = [] if os.path.exists(out) else [out]
        if missing:
            raise RuntimeError(f"image file missing: {missing[0]}")
        return out

    def _tool(self, key):
        t = self.s[key]
        return shlex.split(t, posix=os.name != "nt") if isinstance(t, str) else list(t)

    # -- the station line
    def cmd(self, line):
        with self._lock:
            parts = str(line).strip().split()
            if not parts:
                return {"err": "empty"}
            c, a = parts[0].lower(), parts[1:]
            try:
                if c in JIG_COMMANDS:
                    r = self._jig().cmd(" ".join(parts))
                    if c == "adc" and "v" in r and "ch" in r and int(r["ch"]) in self.cal:
                        g, o = self.cal[int(r["ch"])]
                        r["v_raw"] = r["v"]
                        r["v"] = round(r["v"] * g + o, 4)
                    return r
                if c == "psu":
                    return self._psu_cmd(a)
                if c == "flash":
                    return self._flash(a)
                if c == "uart":
                    return self._uart_cmd(a)
                return {"err": f"unknown command {c}"}
            except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as e:
                if isinstance(e, OSError) and c in JIG_COMMANDS:
                    self.jig = None                               # unplugged: find it again next time
                return {"err": str(e) or e.__class__.__name__}

    def _psu_cmd(self, a):
        p = self._psu()
        if a[:1] == ["set"] and len(a) == 3:
            p.set(float(a[1]), float(a[2]))
        elif a[:1] == ["cells"] and len(a) == 4:
            p.cells(float(a[1]), float(a[2]), float(a[3]))
        elif a == ["on"]:
            p.on(True)
        elif a == ["off"]:
            p.on(False)
        elif a == ["meas"]:
            return p.meas()
        elif a == ["status"]:
            return p.status()
        else:
            return {"err": "psu: set <V> <A> | cells <V1> <V2> <A> | on | off | meas"}
        return {"ok": True}

    def _flash(self, a):
        to = self.s["timeouts_s"]
        if len(a) == 2 and a[0] == "esp":
            parts = self._image(a[1], "esp")
            self._release_uart()
            argv = self._tool("esptool") + ["--chip", "esp32s3", "--port", self._uart_port(), "--baud", str(self.s["esp_baud"]),
                                            "write_flash"]
            for off, path in parts:
                argv += [off, path]
            rc, out = self._run(argv, to["flash_esp"])
            verified = rc == 0 and "Hash of data verified" in out
            return {"ok": rc == 0, "verified": verified, "image": a[1], **({} if rc == 0 else {"note": _last(out)})}
        if len(a) == 3 and a[0] == "rp":
            how, name = a[1], a[2]
            if how == "swd":
                elf = self._image(name, "rp_elf").replace("\\", "/")
                rc, out = self._run(self._tool("openocd") + list(self.s["openocd_args"]) + ["-c", f"program {{{elf}}} verify reset exit"],
                                    to["flash_rp"])
                ok = rc == 0 and "Verified OK" in out
                return {"ok": ok, "verified": ok, **({} if ok else {"note": "SWD: " + _last(out)})}
            if how == "usb":
                uf2 = self._image(name, "rp_uf2")
                rc, out = self._run(self._tool("picotool") + ["load", "-v", "-x", uf2], to["flash_rp"])
                ok = rc == 0
                return {"ok": ok, "verified": ok, **({} if ok else {"note": "no RP2350 boot device: " + _last(out)})}
            if how == "esp":
                # The release ESP32-S3 image carries the RP2354A image and writes it over SWD at start-up when the RP is
                # silent or older (st_app/ota.cpp). Reset the ESP32 and read its start-up log.
                lines = self._boot_log(float(to["boot"]), lambda t: bool(RE_RP_VER.search(t)) or "failed" in t.lower())
                bad = [l for l in lines if "failed" in l.lower() or "damaged" in l.lower()]
                ok = not bad and bool(RE_RP_VER.search("\n".join(lines)))
                return {"ok": ok, "verified": ok, "image": name, **({} if ok else {"note": (bad or ["no RP2354A version line in the start-up log"])[-1]})}
        return {"err": "flash esp <image> | flash rp swd|usb|esp <image>"}

    # -- the ESP32-S3 console on J5
    def _open_uart(self):
        if self._uart is None:
            self._uart = self._open_port(self._uart_port(), int(self.s["uart_baud"]))
            self._uart.timeout = 0.2
        return self._uart

    def _release_uart(self):
        if self._uart is not None:
            try:
                self._uart.close()
            finally:
                self._uart = None

    def _read_lines(self, h, until, timeout):
        end, buf, lines = time.monotonic() + timeout, b"", []
        while time.monotonic() < end:
            chunk = h.read(256)
            if not chunk:
                continue
            buf += chunk
            while b"\n" in buf:
                raw, buf = buf.split(b"\n", 1)
                s = raw.decode("utf-8", "replace").rstrip("\r")
                if s.strip():
                    lines.append(s)
                    if until(s):
                        return lines, True
        if buf.strip():
            lines.append(buf.decode("utf-8", "replace").strip())
        return lines, False

    def _boot_log(self, timeout, until=lambda text: False):
        """Reset the ESP32-S3 and read its start-up log until until(text so far) or the timeout."""
        h = self._open_uart()
        h.dtr = False                                          # EN low through RTS, IO0 high: a plain reset (CP2102N auto-boot wiring)
        h.rts = True
        time.sleep(0.1)
        h.rts = False
        seen = []

        def stop(line):
            seen.append(line)
            return until("\n".join(seen))
        lines, _ = self._read_lines(h, stop, timeout)
        return lines

    def _uart_cmd(self, a):
        if not a:
            return {"err": "uart <key> [arg]"}
        key = a[0]
        if key == "v":
            lines = self._boot_log(float(self.s["timeouts_s"]["boot"]), lambda t: bool(RE_ESP_VER.search(t) and RE_RP_VER.search(t)))
            text = "\n".join(lines)
            m1, m2 = RE_ESP_VER.search(text), RE_RP_VER.search(text)
            return {"esp": m1.group(1) if m1 else "", "rp": m2.group(1) if m2 else "", "lines": lines[-6:]}
        if len(key) != 1:
            return {"err": "menu key: one character"}
        h = self._open_uart()
        h.reset_input_buffer()
        h.write(key.encode("ascii"))
        to = float(self.s["timeouts_s"]["uart_L" if key == "L" else "uart"])
        if len(a) > 1:                                         # the item asks a question: answer it
            q, _ = self._read_lines(h, lambda s: "?" in s, 5.0)
            h.write((a[1] + "\r").encode("ascii"))
        lines, done = self._read_lines(h, lambda s: bool(RE_VERDICT.search(s)), to)
        verdicts = [RE_VERDICT.search(l).group(1) for l in lines if RE_VERDICT.search(l)]
        if not done:
            return {"pass": False, "lines": lines[-8:] + ["no PASS or FAIL from the menu"]}
        return {"pass": verdicts[-1] == "PASS", "lines": lines[-8:]}


def _last(out):
    lines = [l.strip() for l in str(out).splitlines() if l.strip()]
    return lines[-1][:160] if lines else "no output"
