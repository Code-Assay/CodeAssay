import hashlib
import json
import string

import pytest

from src.solution import AuditLog


def test_rule02_index_is_the_zero_based_position():
    """Rule 2: index (0-based position)"""
    log = AuditLog()
    for n, action in enumerate(["open", "read", "write", "close"]):
        log.append("carol", action, {"n": n}, 10 + n)
    assert [entry["index"] for entry in log.entries()] == [0, 1, 2, 3]


def test_rule03_timestamp_holds_now():
    """Rule 3: timestamp (now)"""
    log = AuditLog()
    log.append("dave", "start", {}, 1700000000)
    log.append("dave", "stop", {}, 1700000042)
    assert [entry["timestamp"] for entry in log.entries()] == [1700000000, 1700000042]


def test_rule04_first_entry_has_64_zero_characters_as_previous_hash():
    """Rule 4: previous_hash (64 zero characters for the first entry"""
    log = AuditLog()
    log.append("erin", "create", {"id": 3}, 8)
    assert log.entries()[0]["previous_hash"] == "0" * 64


def test_rule06_hash_is_sha256_of_previous_hash_and_json_body():
    """Rule 6: hash is hashlib.sha256 of the UTF-8 text previous_hash + json.dumps({'index', 'actor', 'action', 'details', 'timestamp'} as a dict"""
    log = AuditLog()
    log.append("erin", "create", {"id": 3, "tags": ["a", "b"]}, 8)
    log.append("frank", "approve", {"ok": True}, 9)
    body0 = json.dumps({"index": 0, "actor": "erin", "action": "create", "details": {"id": 3, "tags": ["a", "b"]}, "timestamp": 8}, sort_keys=True)
    body1 = json.dumps({"index": 1, "actor": "frank", "action": "approve", "details": {"ok": True}, "timestamp": 9}, sort_keys=True)
    expected0 = hashlib.sha256(("0" * 64 + body0).encode("utf-8")).hexdigest()
    expected1 = hashlib.sha256((expected0 + body1).encode("utf-8")).hexdigest()
    assert log.entries()[0]["hash"].lower() == expected0
    assert log.entries()[1]["hash"].lower() == expected1


def test_rule08_hash_is_a_hex_string():
    """Rule 8: as hex"""
    log = AuditLog()
    log.append("gina", "upload", {"size": 2048}, 31)
    log.append("gina", "share", {"with": ["hank"]}, 32)
    for entry in log.entries():
        assert len(entry["hash"]) == 64
        assert all(c in string.hexdigits for c in entry["hash"])


def test_rule10_append_returns_the_hash_of_the_new_entry():
    """Rule 10: and returns the hash"""
    log = AuditLog()
    returned = [log.append("ivan", "step", {"n": n}, 50 + n) for n in range(3)]
    assert returned == [entry["hash"] for entry in log.entries()]


def test_rule14_details_that_json_dumps_rejects_raise_type_error():
    """Rule 14: that json.dumps accepts (TypeError otherwise)"""
    details = {"name": "loop"}
    details["self"] = details
    log = AuditLog()
    with pytest.raises(TypeError):
        log.append("judy", "save", details, 4)


def test_rule21_verify_reports_the_first_of_two_bad_entries():
    """Rule 21: reports the first entry"""
    log = AuditLog()
    for n in range(5):
        log.append("kate", "edit", {"rev": n}, 100 + n)
    log.entries()[3]["action"] = "erase"
    log.entries()[1]["actor"] = "mallory"
    assert log.verify() == (False, 1)


def test_rule22_export_writes_one_json_object_per_line(tmp_path):
    """Rule 22: export(path: str) writes one JSON object per line"""
    log = AuditLog()
    for n in range(4):
        log.append("lena", "tick", {"n": n}, n)
    path = tmp_path / "audit.jsonl"
    log.export(str(path))
    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 4
    assert all(isinstance(json.loads(line), dict) for line in lines)


def test_rule24_load_raises_value_error_for_a_broken_chain(tmp_path):
    """Rule 24: and raises ValueError [...] when verify fails"""
    log = AuditLog()
    for n in range(4):
        log.append("mona", "pay", {"amount": 10 * n}, 200 + n)
    log.entries()[2]["details"]["amount"] = 999
    path = str(tmp_path / "broken.jsonl")
    log.export(path)
    with pytest.raises(ValueError):
        AuditLog.load(path)


def test_rule25_load_error_names_the_bad_index(tmp_path):
    """Rule 25: naming the first bad index"""
    log = AuditLog()
    for n in range(5):
        log.append("nora", "move", {"to": "shelf"}, 300 + n)
    log.entries()[3]["actor"] = "oscar"
    path = str(tmp_path / "broken.jsonl")
    log.export(path)
    with pytest.raises(ValueError) as info:
        AuditLog.load(path)
    assert "3" in str(info.value)
