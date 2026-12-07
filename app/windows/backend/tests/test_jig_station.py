"""The board-test station driver (jig_station.py) against fake serial ports: a fake ST-934 that runs the real command layer's
answer shapes, a fake KA3305P that keeps the protocol (no terminator, fixed-length replies, the stray ISET byte), a fake
ESP32-S3 console, and fake esptool / OpenOCD / picotool runs. No hardware."""
import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from startracker_desktop import jig_station as js  # noqa: E402


class FakePort:
    """Enough of pyserial.Serial for the driver: write, read, readline, in_waiting, reset_input_buffer, timeout, dtr, rts."""
    def __init__(self, name):
        self.name, self.timeout, self.baudrate = name, 1, 115200
        self.rx = bytearray()
        self.written = []
        self.closed = False
        self.dtr = self.rts = False

    def write(self, data):
        self.written.append(bytes(data))
        self.answer(bytes(data))
        return len(data)

    def answer(self, data):
        pass

    def read(self, n=1):
        out, self.rx[:n] = bytes(self.rx[:n]), b""
        return out

    def readline(self):
        i = self.rx.find(b"\n")
        if i < 0:
            out, self.rx[:] = bytes(self.rx), b""
            return out
        out, self.rx[:i + 1] = bytes(self.rx[:i + 1]), b""
        return out

    @property
    def in_waiting(self):
        return len(self.rx)

    def reset_input_buffer(self):
        self.rx.clear()

    def close(self):
        self.closed = True


class FakeJig(FakePort):
    def __init__(self, name, plate="ST-931"):
        super().__init__(name)
        self.plate, self.lines, self.ch = plate, [], -1

    def answer(self, data):
        line = data.decode().strip()
        self.lines.append(line)
        c = line.split()
        r = {"err": f"unknown command {c[0]}"}
        if c[0] in ("mux", "relay", "adc", "spi", "smb", "pin", "ishunt", "vload", "pwm"):
            r = {"err": f"{c[0]}: bad arguments"}
        if c[0] == "id":
            r = {"id": "ST-934", "fw": "1.0.0", "plate": self.plate, "ratio": 0.091}
        elif c[0] == "mux" and len(c) == 2:
            self.ch = int(c[1], 0)
            r = {"ok": True, "ch": self.ch}
        elif c[0] == "adc":
            r = {"v": 7.3561, "raw": 913.0, "ch": self.ch}
        elif c[0] == "relay" and len(c) == 3:
            r = {"ok": True, "k": int(c[1]), "on": int(c[2])}
        elif c[0] == "spi":
            r = {"rx": "000012345600"}
        self.rx += (json.dumps(r) + "\n").encode()


class FakeKorad(FakePort):
    """KA3305P: commands without terminator; queries answer 5 characters; ISET? adds a stray sixth byte."""
    def __init__(self, name):
        super().__init__(name)
        self.vset, self.iset, self.out, self.track, self.load_ohm = {1: 0.0, 2: 0.0}, {1: 0.0, 2: 0.0}, False, 0, 80.0
        self.cmds = []

    def answer(self, data):
        s = data.decode()
        assert not s.endswith(("\r", "\n")), "the KA3305P takes no line ending"
        self.cmds.append(s)
        if s == "*IDN?":
            self.rx += b"KORAD KA3305P V5.8 SN:12345678"
        elif m := re.fullmatch(r"VSET([12]):(\d\d\.\d\d)", s):
            self.vset[int(m[1])] = float(m[2])
        elif m := re.fullmatch(r"ISET([12]):(\d\.\d\d\d)", s):
            self.iset[int(m[1])] = float(m[2])
        elif m := re.fullmatch(r"OUT([01])", s):
            self.out = m[1] == "1"
        elif m := re.fullmatch(r"TRACK([012])", s):
            self.track = int(m[1])
        elif m := re.fullmatch(r"VOUT([12])\?", s):
            self.rx += f"{self.vset[int(m[1])] if self.out else 0:05.2f}".encode()
        elif re.fullmatch(r"IOUT[12]\?", s):
            i = (self.vset[1] + self.vset[2]) / self.load_ohm if self.out else 0
            self.rx += f"{min(i, self.iset[1]):05.3f}".encode()
        elif m := re.fullmatch(r"ISET([12])\?", s):
            self.rx += f"{self.iset[int(m[1])]:05.3f}K".encode()
        elif s == "STATUS?":
            self.rx += bytes([0x01 | 0x02 | (0x40 if self.out else 0)])


class FakeConsole(FakePort):
    """The ESP32-S3 console on J5: the bring-up menu, and a start-up log after a reset by RTS."""
    def __init__(self, name, fail_key=None, boot=None):
        super().__init__(name)
        self.fail_key, self.boot = fail_key, boot or ["I (312) app_init: App version:      0.6.0",
                                                      "I (1200) ota: RP2354A silent: rewriting its last good image",
                                                      "I (5200) ota: RP2354A firmware 0.6.0 (MOTR), link protocol 1"]
        self.asked = None

    def answer(self, data):
        k = data.decode()
        if k == "H":                                           # bring-up menu item H as in st_sys/bringup.cpp
            self.rx += b"--- C1  hold motor rail 0/10/16 V (station) ---\r\nvolts? 0 = off, 10 or 16 (held 120 s, or until 0)  [Enter = 0]\r\n"
            self.asked = "H"
        elif self.asked == "H" and k.endswith("\r"):
            v = k.strip()
            ok = v in ("0", "10", "16")
            self.rx += (f"{v}\r\nPASS  motor rail held at {v} V: VMOT {v}.04 V; off after 120 s or on 0\r\n" if ok
                        else f"{v}\r\nFAIL  rail hold: volts must be 0, 10 or 16 (got {v})\r\n").encode()
            self.asked = None
        elif k in "128L":
            v = "FAIL" if k == self.fail_key else "PASS"
            self.rx += f"running {k}\r\nnoise line\r\n{v}  item {k}\r\nchoose: ".encode()

    @property
    def rts(self):
        return self._rts

    @rts.setter
    def rts(self, v):
        if getattr(self, "_rts", False) and not v:            # released: the chip starts
            self.rx += ("\r\n".join(self.boot) + "\r\n").encode()
        self._rts = v


@pytest.fixture()
def station(tmp_path):
    def make(plate="ST-931", console=None, runs=None, ports=None):
        settings = js.load_settings(tmp_path)
        settings["timeouts_s"].update(boot=1.5, uart=1.5, uart_L=1.5)
        img = tmp_path / "images"
        for name in ("bringup", "release"):
            (img / name).mkdir(parents=True, exist_ok=True)
            for f in ("esp32s3-merged.bin", "esp32s3-bringup-merged.bin", "rp2354a.elf", "rp2354a-bringup.elf", "rp2354a.uf2", "rp2354a-bringup.uf2"):
                (img / name / f).write_bytes(b"x")
        opened = {}
        devices = {"COM3": lambda: FakeJig("COM3", plate), "COM4": lambda: FakeKorad("COM4"), "COM5": lambda: console or FakeConsole("COM5")}

        def open_port(name, baud):
            if name not in devices:
                raise OSError("no such port")
            opened[name] = opened.get(name) or devices[name]()
            opened[name].baudrate = baud
            return opened[name]
        calls = []

        def run(argv, timeout):
            calls.append(argv)
            return (runs or {}).get(Path(argv[0]).name, (0, "ok"))
        listing = ports if ports is not None else [{"device": "COM4", "vid": 0x0416, "pid": 0x5011, "product": "USB serial"},
                            {"device": "COM3", "vid": js.PICO_VID, "pid": 0x0009, "product": "ST-934 jig interface"},
                            {"device": "COM5", "vid": 0x10C4, "pid": 0xEA60, "product": "CP2102N"}]
        st = js.Station(settings, open_port=open_port, run=run, list_ports=lambda: listing)
        return st, opened, calls
    return make


def test_settings_file_is_written_with_defaults(tmp_path):
    s = js.load_settings(tmp_path)
    assert (tmp_path / "station.json").exists() and s["jig_port"] == "auto"
    (tmp_path / "station.json").write_text(json.dumps({"psu_port": "COM9", "timeouts_s": {"jig": 5}}))
    s = js.load_settings(tmp_path)
    assert s["psu_port"] == "COM9" and s["timeouts_s"]["jig"] == 5 and s["timeouts_s"]["uart"] == 30


def test_jig_lines_pass_through_and_the_jig_is_found_by_id(station):
    st, opened, _ = station()
    assert st.cmd("id") == {"id": "ST-934", "fw": "1.0.0", "plate": "ST-931", "ratio": 0.091}
    assert st.cmd("mux 4") == {"ok": True, "ch": 4}
    assert st.cmd("adc")["v"] == pytest.approx(7.3561)
    assert opened["COM3"].lines == ["id", "id", "mux 4", "adc"]          # one "id" to find it, then the script's lines
    assert "COM4" not in opened                                          # the supply is not touched for jig lines


def test_adc_calibration_is_applied_station_side(station, tmp_path):
    (tmp_path / "station-cal.json").write_text(json.dumps({"4": [1.002, -0.003]}))
    st, _, _ = station()
    st.cmd("mux 4")
    r = st.cmd("adc")
    assert r["v_raw"] == pytest.approx(7.3561) and r["v"] == pytest.approx(7.3561 * 1.002 - 0.003, abs=1e-4)


def test_ka3305p_set_splits_over_the_two_channels_in_series(station):
    st, opened, _ = station()
    assert st.cmd("psu set 7.40 0.30") == {"ok": True}
    k = opened["COM4"]
    assert k.track == 0 and k.vset == {1: 3.70, 2: 3.70} and k.iset == {1: 0.30, 2: 0.30}
    assert "VSET1:03.70" in k.cmds and "ISET2:0.300" in k.cmds
    assert st.cmd("psu on") == {"ok": True} and k.out
    m = st.cmd("psu meas")
    assert m["v"] == pytest.approx(7.40) and m["i"] == pytest.approx(0.0925, abs=0.001)
    st.cmd("psu set 3.30 0.05")
    assert k.vset == {1: 1.65, 2: 1.65}
    st.cmd("psu cells 3.70 3.65 0.10")
    assert k.vset == {1: 3.70, 2: 3.65}
    assert st.cmd("psu off") == {"ok": True} and not k.out
    assert st.cmd("psu status")["track"] == 0


def test_ka3305p_stray_iset_byte_and_limits(station):
    st, opened, _ = station()
    st.cmd("psu set 7.40 1.00")
    assert st._psu()._q("ISET1?", 5) == pytest.approx(1.0)               # "1.000K": the stray byte is dropped
    assert "err" in st.cmd("psu set 70 1")
    assert "err" in st.cmd("psu cells 3.7 3.7 6")
    assert "err" in st.cmd("psu dance")


def test_ka3305p_found_by_idn_when_auto(station):
    st, opened, _ = station()
    st.cmd("psu off")
    assert opened["COM4"].baudrate == 9600 and opened["COM4"].cmds[0] == "*IDN?"


def test_missing_devices_answer_err_not_raise(station):
    st, _, _ = station(ports=[])
    assert "ST-934 not found" in st.cmd("id")["err"]
    assert "KA3305P not found" in st.cmd("psu on")["err"]


def test_flash_esp_runs_esptool_and_needs_its_verify_line(station):
    st, _, calls = station(runs={"esptool": (0, "Writing at 0x00000000...\nHash of data verified.\n")})
    r = st.cmd("flash esp bringup")
    assert r == {"ok": True, "verified": True, "image": "bringup"}
    argv = calls[-1]
    assert argv[:6] == ["esptool", "--chip", "esp32s3", "--port", "COM5", "--baud"] and "write_flash" in argv
    assert argv[-1].endswith("esp32s3-bringup-merged.bin") and argv[-2] == "0x0"
    st2, _, _ = station(runs={"esptool": (2, "A fatal error occurred: Failed to connect to ESP32-S3")})
    r = st2.cmd("flash esp release")
    assert r["ok"] is False and "Failed to connect" in r["note"]


def test_flash_rp_over_swd_and_usb(station):
    st, _, calls = station(runs={"openocd": (0, "** Programming Finished **\n** Verified OK **\n"), "picotool": (0, "Loading into Flash: [==] 100%\nVerifying Flash: OK")})
    assert st.cmd("flash rp swd bringup") == {"ok": True, "verified": True}
    assert calls[-1][0] == "openocd" and "target/rp2350.cfg" in calls[-1] and calls[-1][-1].startswith("program {") and calls[-1][-1].endswith("} verify reset exit")
    assert st.cmd("flash rp usb bringup") == {"ok": True, "verified": True}
    assert calls[-1][:4] == ["picotool", "load", "-v", "-x"]
    st2, _, _ = station(runs={"openocd": (1, "Error: Failed to connect multidrop rp2350.dap0")})
    r = st2.cmd("flash rp swd bringup")
    assert r["ok"] is False and r["note"].startswith("SWD:")


def test_flash_refuses_unknown_and_missing_images(station, tmp_path):
    st, _, _ = station()
    assert "no esp file for image 'golden'" in st.cmd("flash esp golden")["err"]
    (tmp_path / "images" / "release" / "rp2354a.elf").unlink()
    assert "image file missing" in st.cmd("flash rp swd release")["err"]
    assert "err" in st.cmd("flash rp jtag release")


def test_bringup_menu_keys_read_pass_and_fail(station):
    st, _, _ = station(console=FakeConsole("COM5", fail_key="2"))
    assert st.cmd("uart 1") == {"pass": True, "lines": ["running 1", "noise line", "PASS  item 1"]}
    assert st.cmd("uart 2")["pass"] is False
    r = st.cmd("uart H 10")
    assert r["pass"] is True and r["lines"][-1].startswith("PASS  motor rail held at 10 V")
    assert st.cmd("uart H 12")["pass"] is False


def test_versions_from_the_start_up_log_and_flash_rp_through_the_esp(station):
    st, opened, _ = station()
    v = st.cmd("uart v")
    assert v["esp"] == "0.6.0" and v["rp"] == "0.6.0"
    assert st.cmd("flash rp esp release")["ok"] is True
    st2, _, _ = station(console=FakeConsole("COM5", boot=["I (300) app_init: App version: 0.6.0", "E (9000) ota: new RP2354A image failed: restoring"]))
    r = st2.cmd("flash rp esp release")
    assert r["ok"] is False and "failed" in r["note"]


def test_rp_version_only_from_the_version_line(station):
    # the old loose pattern would take a number from any line that names the RP2354A; the release image prints one line
    boot = ["I (300) app_init: App version: 0.6.0", "W (3300) ota: RP2354A silent: rewriting its last good image",
            "I (3400) wifi: 1.2.3 driver", "E (6400) ota: RP2354A firmware check failed: no answer on the link"]
    st, _, _ = station(console=FakeConsole("COM5", boot=boot))
    v = st.cmd("uart v")
    assert v["esp"] == "0.6.0" and v["rp"] == ""
    r = st.cmd("flash rp esp release")
    assert r["ok"] is False and "check failed" in r["note"]
    assert js.RE_RP_VER.search("I (5200) ota: RP2354A firmware 0.1.0 (MOTR), link protocol 1").group(1) == "0.1.0"


def test_bridge_jig_command_uses_the_station(tmp_path, monkeypatch):
    monkeypatch.setenv("CANOPUS_FACTORY_DIR", str(tmp_path))
    from startracker_desktop.st_bridge import StBridge
    b = StBridge()

    class Dummy:
        def __init__(self):
            self.lines = []

        def cmd(self, line):
            self.lines.append(line)
            return {"ok": True}

        def close(self):
            self.lines.append("closed")
    b._station = Dummy()
    assert b.jigCommand({"line": "relay 1 1"}) == {"ok": True}
    b.jigClose({})
    assert b._station is None


def test_the_station_script_lines_all_have_a_route(station):
    """Every line form boardtest.js sends is handled (answered without 'unknown command')."""
    src = (Path(__file__).resolve().parents[3] / "shared" / "boardtest.js").read_text(encoding="utf-8")
    heads = set(re.findall(r"cmd\(['`](\w+)", src)) | {"mux", "relay", "uart", "psu"}
    st, _, _ = station(runs={"esptool": (0, "Hash of data verified."), "openocd": (0, "Verified OK")})
    for h in sorted(heads):
        r = st.cmd(h)
        assert "unknown command" not in r.get("err", ""), h
