"""window.StNative on Windows (app/shared/native.js calls POST /bridge/st/<method> with a JSON object):
setTheme, setHead, discoverAlpaca, discoverMdns, bleScan, bleConnect, bleWrite, bleRead, bleDisconnect, keepAwake,
notify, openSettings, location; factorySave, factoryOpenFolder (test station, Phase 8)."""
import base64
import re
import asyncio
import json
import os
import socket
import threading
import time

from . import head_client
from .paths import factory_dir

SERIAL_RE = re.compile(r"^CAN-[A-Z0-9]{2,6}-\d{4}$")
CSV_HEADER = "serial,finished,verdict,reason,head_time_s,pass,fail,record,station,operator,fw"
# Board test at S1 (D113): board serials are the JLCPCB 2D code or a station label such as ST501-P2-0001
BOARD_SERIAL_RE = re.compile(r"^[A-Z0-9][A-Z0-9_.\-]{3,39}$")
BOARD_CSV_HEADER = "serial,board,jig,finished,verdict,reason,machine_s,pass,fail,record,rp_path,head_serial,station,operator,simulated"

SERVICE = "5354524b-0100-4d2a-9b1e-000000000001"


class _Loop:
    """One asyncio loop in a thread for bleak (BLE)."""
    def __init__(self):
        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self.loop.run_forever, daemon=True, name="ble").start()

    def run(self, coro, timeout=60):
        return asyncio.run_coroutine_threadsafe(coro, self.loop).result(timeout)


class StBridge:
    def __init__(self):
        self._ble = None
        self._clients = {}

    def setTheme(self, a):
        return None

    def setHead(self, a):
        head_client.set_base(a.get("http"))

    def discoverAlpaca(self, a):
        ms = int(a.get("timeoutMs", 2000))
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        s.settimeout(0.3)
        for target in ("255.255.255.255", "127.0.0.1"):           # the simulator on this PC answers on localhost
            try:
                s.sendto(b"alpacadiscovery1", (target, 32227))
            except OSError:
                pass
        found, end = {}, time.monotonic() + ms / 1000
        while time.monotonic() < end:
            try:
                data, (host, _) = s.recvfrom(512)
                port = json.loads(data).get("AlpacaPort")
                if port:
                    found[host] = port
            except (socket.timeout, ValueError):
                continue
        s.close()
        return [{"host": h, "port": p} for h, p in found.items()]

    def discoverMdns(self, a):
        try:
            from zeroconf import ServiceBrowser, Zeroconf
        except ImportError:
            return []
        found = []

        class L:
            def add_service(self, zc, t, name):
                info = zc.get_service_info(t, name, 1500)
                if info and info.parsed_addresses():
                    found.append({"host": info.parsed_addresses()[0], "port": info.port})

            def update_service(self, *x):
                pass

            def remove_service(self, *x):
                pass

        zc = Zeroconf()
        try:
            ServiceBrowser(zc, "_startracker._tcp.local.", L())
            time.sleep(int(a.get("timeoutMs", 2000)) / 1000)
        finally:
            zc.close()
        return found

    # BLE first set-up (bleak). Windows asks for the pairing code in its own dialog when the head requests it.
    def _loop(self):
        if self._ble is None:
            self._ble = _Loop()
        return self._ble

    def bleScan(self, a):
        from bleak import BleakScanner

        async def scan():
            devs = await BleakScanner.discover(timeout=int(a.get("ms", 6000)) / 1000, return_adv=True)
            out = []
            for d, adv in devs.values():
                name = adv.local_name or d.name or ""
                if name.startswith("Canopus-") or SERVICE in [u.lower() for u in adv.service_uuids]:
                    out.append({"id": d.address, "name": name or d.address, "rssi": adv.rssi, "uuids": adv.service_uuids})
            return out
        return self._loop().run(scan(), 30)

    def bleConnect(self, a):
        from bleak import BleakClient

        async def conn():
            c = BleakClient(a["id"])
            await c.connect(timeout=20)
            try:
                await c.pair()                       # Windows shows its pairing dialog: type the code on the head's screen
            except Exception:  # noqa: BLE001  (already paired, or pairing happens on the first encrypted write)
                pass
            self._clients[a["id"]] = c
        self._loop().run(conn(), 90)

    def bleWrite(self, a):
        c = self._clients.get(a["id"])
        if c is None:
            raise RuntimeError("not paired: press Pair first")
        self._loop().run(c.write_gatt_char(a["ch"], a["text"].encode("utf-8"), response=True), 30)

    def bleRead(self, a):
        c = self._clients.get(a["id"])
        if c is None:
            raise RuntimeError("not paired")
        return bytes(self._loop().run(c.read_gatt_char(a["ch"]), 15)).decode("utf-8", "replace")

    def bleDisconnect(self, a):
        c = self._clients.pop(a["id"], None)
        if c is not None:
            self._loop().run(c.disconnect(), 10)

    def keepAwake(self, a):
        # Windows: ask the system not to sleep while a job runs (ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
        if os.name == "nt":
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x00000001 if a.get("on") else 0))
        return None

    def notify(self, a):
        return None

    def openSettings(self, a):
        target = {"bluetooth": "ms-settings:bluetooth", "location": "ms-settings:privacy-location"}.get(a.get("what"), "ms-settings:network-wifi")
        if hasattr(os, "startfile"):
            os.startfile(target)  # noqa: S606
        return None

    def location(self, a):
        raise RuntimeError("this PC has no location: type it in Settings, or send it from the phone app")

    def astap(self, a):
        """ASTAP for long lenses (D74): {"action": "status"} or {"action": "install"}."""
        from . import astap
        return astap.bridge(a)

    # ---- test station (Phase 8, deliverable 8 part 2): reports per serial, a running log, the label PDF
    def factorySave(self, a):
        """{serial, base, json, pdf_b64, label_b64, csv_row} -> {folder, files}. Never overwrites: each run has its own stem."""
        serial = str(a.get("serial", "")).upper()
        if not SERIAL_RE.match(serial):
            raise RuntimeError("invalid serial number")
        base = str(a.get("base", ""))
        if not re.match(r"^CAN-[A-Z0-9]{2,6}-\d{4}_\d{8}-\d{4}_[A-Z]+$", base) or not base.startswith(serial + "_"):
            raise RuntimeError("invalid report name")
        root = factory_dir()
        d = root / serial
        d.mkdir(parents=True, exist_ok=True)
        stem, n = base, 1
        while (d / f"{stem}.json").exists():
            n += 1
            stem = f"{base}-{n}"
        files = []
        json.loads(a["json"])                                  # refuse anything that is not a report
        (d / f"{stem}.json").write_text(a["json"], encoding="utf-8")
        files.append(f"{stem}.json")
        for key, name in (("pdf_b64", f"{stem}.pdf"), ("label_b64", f"{stem}_label.pdf")):
            if a.get(key):
                data = base64.b64decode(a[key])
                if not data.startswith(b"%PDF-"):
                    raise RuntimeError("not a PDF")
                (d / name).write_bytes(data)
                files.append(name)
        row = str(a.get("csv_row", "")).replace("\r", " ").replace("\n", " ")
        if row:
            log = root / "factory-log.csv"
            new = not log.exists()
            with open(log, "a", encoding="utf-8", newline="") as f:
                if new:
                    f.write(CSV_HEADER + "\r\n")
                f.write(row + "\r\n")
        return {"folder": str(d), "files": files}

    def boardSave(self, a):
        """Board test (S1, D113): {serial, base, json, pdf_b64, csv_row} -> {folder, files}, in <factory>/Boards/<serial>/.
        Never overwrites; the running log is <factory>/Boards/board-log.csv."""
        serial = str(a.get("serial", "")).upper()
        if not BOARD_SERIAL_RE.match(serial) or ".." in serial:
            raise RuntimeError("invalid board serial")
        base = str(a.get("base", ""))
        if not base.startswith(serial + "_") or not re.match(r"^_\d{8}-\d{4}_(PASS|FAIL|ABORTED)$", base[len(serial):]):
            raise RuntimeError("invalid report name")
        json.loads(a["json"])
        root = factory_dir() / "Boards"
        d = root / serial
        d.mkdir(parents=True, exist_ok=True)
        stem, n = base, 1
        while (d / f"{stem}.json").exists():
            n += 1
            stem = f"{base}-{n}"
        (d / f"{stem}.json").write_text(a["json"], encoding="utf-8")
        files = [f"{stem}.json"]
        if a.get("pdf_b64"):
            data = base64.b64decode(a["pdf_b64"])
            if not data.startswith(b"%PDF-"):
                raise RuntimeError("not a PDF")
            (d / f"{stem}.pdf").write_bytes(data)
            files.append(f"{stem}.pdf")
        row = str(a.get("csv_row", "")).replace("\r", " ").replace("\n", " ")
        if row:
            log = root / "board-log.csv"
            new = not log.exists()
            with open(log, "a", encoding="utf-8", newline="") as f:
                if new:
                    f.write(BOARD_CSV_HEADER + "\r\n")
                f.write(row + "\r\n")
        return {"folder": str(d), "files": files}

    def boardOpenFolder(self, a):
        serial = str(a.get("serial", "")).upper()
        root = factory_dir() / "Boards"
        d = root / serial if BOARD_SERIAL_RE.match(serial) and ".." not in serial else root
        if not d.is_dir():
            d = root
        if hasattr(os, "startfile"):
            os.startfile(str(d))  # noqa: S606
        return str(d)

    def jigCommand(self, a):
        """One station line to the real station: ST-934 (USB serial), the KA3305P supply, esptool / OpenOCD / picotool and the
        ESP32-S3 console (jig_station.py). Answers one JSON object; {"err": ...} when a device fails."""
        if getattr(self, "_station", None) is None:
            from .jig_station import Station
            self._station = Station()
        return self._station.cmd(str(a.get("line", "")))

    def jigClose(self, a):
        """Release the station's serial ports (the page calls it when it closes, or to re-scan after a cable change)."""
        st = getattr(self, "_station", None)
        if st is not None:
            st.close()
            self._station = None

    def factoryOpenFolder(self, a):
        serial = str(a.get("serial", "")).upper()
        d = factory_dir() / serial if SERIAL_RE.match(serial) else factory_dir()
        if not d.is_dir():
            d = factory_dir()
        if hasattr(os, "startfile"):
            os.startfile(str(d))  # noqa: S606
        return str(d)
