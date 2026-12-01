import hashlib
import json

import pytest

from src.solution import AuditLog


def three():
    log = AuditLog()
    log.append("alice", "login", {"ip": "1.1.1.1"}, 1)
    log.append("alice", "update", {"x": 1}, 2)
    log.append("bob", "delete", {"id": 7}, 3)
    return log


def test_worked_example(tmp_path):
    log = three()
    assert log.verify() == (True, None)
    log.entries()[1]["details"]["x"] = "tampered"
    assert log.verify() == (False, 1)
    good = three()
    good.export(str(tmp_path / "log.jsonl"))
    assert AuditLog.load(str(tmp_path / "log.jsonl")).entries() == good.entries()


def test_first_entry_hash_matches_manual_computation():
    log = AuditLog()
    h = log.append("a", "b", {"k": [1, 2]}, 5)
    body = json.dumps({"index": 0, "actor": "a", "action": "b", "details": {"k": [1, 2]}, "timestamp": 5}, sort_keys=True)
    assert h == hashlib.sha256(("0" * 64 + body).encode()).hexdigest()
    assert log.entries()[0]["previous_hash"] == "0" * 64


def test_validation_errors_store_nothing():
    log = AuditLog()
    with pytest.raises(ValueError):
        log.append("", "act", {}, 0)
    with pytest.raises(ValueError):
        log.append("a", "", {}, 0)
    with pytest.raises(TypeError):
        log.append("a", "b", ["list"], 0)
    with pytest.raises(TypeError):
        log.append("a", "b", {"x": object()}, 0)
    assert log.entries() == []


def test_chain_links_and_indexes():
    log = three()
    e = log.entries()
    assert [x["index"] for x in e] == [0, 1, 2]
    assert e[1]["previous_hash"] == e[0]["hash"] and e[2]["previous_hash"] == e[1]["hash"]


def test_tampering_with_any_field_is_detected_at_that_index():
    for field, value in (("actor", "mallory"), ("action", "x"), ("timestamp", 99), ("previous_hash", "f" * 64), ("hash", "0" * 64)):
        log = three()
        log.entries()[2][field] = value
        assert log.verify() == (False, 2)


def test_load_rejects_broken_chain(tmp_path):
    log = three()
    log.entries()[0]["details"] = {"changed": True}
    path = str(tmp_path / "bad.jsonl")
    log.export(path)
    with pytest.raises(ValueError) as info:
        AuditLog.load(path)
    assert "0" in str(info.value)


def test_empty_log_verifies_and_round_trips(tmp_path):
    log = AuditLog()
    assert log.verify() == (True, None)
    path = str(tmp_path / "empty.jsonl")
    log.export(path)
    assert AuditLog.load(path).entries() == []


def test_export_writes_one_json_object_per_line(tmp_path):
    log = three()
    path = str(tmp_path / "log.jsonl")
    log.export(path)
    lines = open(path, encoding="utf-8").read().splitlines()
    assert len(lines) == 3
    assert all(json.loads(line)["index"] == i for i, line in enumerate(lines))


def test_tampering_later_entry_leaves_earlier_ones_valid():
    log = three()
    log.entries()[2]["details"] = {}
    assert log.verify() == (False, 2)
    log2 = three()
    log2.entries()[0]["timestamp"] = 0
    assert log2.verify() == (False, 0)


def test_append_returns_hash_stored_in_entry_and_is_hex():
    log = AuditLog()
    h = log.append("a", "b", {}, 0)
    assert h == log.entries()[0]["hash"]
    assert len(h) == 64 and all(c in "0123456789abcdef" for c in h)


def test_details_order_does_not_change_hash():
    a = AuditLog().append("u", "v", {"b": 1, "a": 2}, 0)
    b = AuditLog().append("u", "v", {"a": 2, "b": 1}, 0)
    assert a == b


def test_removed_entry_breaks_the_chain():
    log = three()
    del log.entries()[1]
    assert log.verify() == (False, 1)
