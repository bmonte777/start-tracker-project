"""Test-station files (Phase 8): factorySave keeps every run of a serial, writes the running log, refuses bad input."""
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


def args(base="CAN-P2-0001_20261207-1432_PASS"):
    pdf = base64.b64encode(b"%PDF-1.4\n%%EOF\n").decode()
    return {"serial": "CAN-P2-0001", "base": base, "json": json.dumps({"serial": "CAN-P2-0001", "verdict": "PASS"}),
            "pdf_b64": pdf, "label_b64": pdf, "csv_row": "CAN-P2-0001,2026-12-07T14:32:00+00:00,PASS,,2547,48,0,6,S5-A,BM,0.2.0"}


def test_save_twice_keeps_both_and_logs(bridge):
    b, root = bridge
    r1 = b.factorySave(args())
    r2 = b.factorySave(args())
    d = root / "CAN-P2-0001"
    assert Path(r1["folder"]) == d
    assert sorted(p.name for p in d.iterdir()) == sorted(r1["files"] + r2["files"])
    assert "CAN-P2-0001_20261207-1432_PASS-2.json" in r2["files"]
    log = (root / "factory-log.csv").read_text(encoding="utf-8").splitlines()
    assert log[0].startswith("serial,finished,verdict") and len(log) == 3


@pytest.mark.parametrize("bad", [{"serial": "../x"}, {"base": "../../evil"}, {"base": "CAN-P2-0002_20261207-1432_PASS"},
                                 {"pdf_b64": base64.b64encode(b"MZ...").decode()}, {"json": "not json"}])
def test_refuses_bad_input(bridge, bad):
    b, root = bridge
    a = args()
    a.update(bad)
    with pytest.raises(Exception):
        b.factorySave(a)
    assert not any(root.rglob("*.exe"))
