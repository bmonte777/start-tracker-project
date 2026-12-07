"""Board test at S1 (Phase 8, D113): boardSave keeps every run of a board serial, writes the board log, refuses bad input."""
import base64
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture()
def bridge(tmp_path, monkeypatch):
    monkeypatch.setenv("CANOPUS_FACTORY_DIR", str(tmp_path))
    from startracker_desktop.st_bridge import StBridge
    return StBridge(), tmp_path


def args(serial="ST501-P2-0001", base=None):
    pdf = base64.b64encode(b"%PDF-1.4\n%%EOF\n").decode()
    return {"serial": serial, "base": base or f"{serial}_20261207-1432_PASS", "json": json.dumps({"serial": serial, "verdict": "PASS"}),
            "pdf_b64": pdf, "csv_row": f"{serial},ST-501,ST-931,2026-12-07T14:32:00+00:00,PASS,,182.4,20,0,1,menu,,S1-A,BM,0"}


def test_board_save_twice_keeps_both_and_logs(bridge):
    b, root = bridge
    r1 = b.boardSave(args())
    r2 = b.boardSave(args())
    d = root / "Boards" / "ST501-P2-0001"
    assert Path(r1["folder"]) == d
    assert "ST501-P2-0001_20261207-1432_PASS-2.json" in r2["files"]
    log = (root / "Boards" / "board-log.csv").read_text(encoding="utf-8").splitlines()
    assert log[0].startswith("serial,board,jig") and len(log) == 3


def test_board_save_takes_a_jlcpcb_code(bridge):
    b, root = bridge
    b.boardSave(args("JLC2412345678A"))
    assert (root / "Boards" / "JLC2412345678A").is_dir()


@pytest.mark.parametrize("bad", [{"serial": "../x"}, {"serial": "A..B"}, {"base": "../../evil"}, {"base": "ST501-P2-0002_20261207-1432_PASS"},
                                 {"base": "ST501-P2-0001_20261207-1432_PASS.exe"},
                                 {"pdf_b64": base64.b64encode(b"MZ...").decode()}, {"json": "not json"}])
def test_board_save_refuses_bad_input(bridge, bad):
    b, root = bridge
    a = args()
    a.update(bad)
    with pytest.raises(Exception):
        b.boardSave(a)
    assert not any(root.rglob("*.exe"))


def test_jig_command_with_no_station_answers_an_error(bridge, monkeypatch):
    b, root = bridge
    from startracker_desktop import jig_station
    monkeypatch.setattr(jig_station.Station, "_pyserial_list", staticmethod(lambda: []))
    r = b.jigCommand({"line": "id"})
    assert "ST-934 not found" in r["err"]
    assert (root / "station.json").exists()
