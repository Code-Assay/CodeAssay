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


def test_tampering_with_any_field_is_detected_at_that_index():
    for field, value in (("actor", "mallory"), ("action", "x"), ("timestamp", 99), ("previous_hash", "f" * 64), ("hash", "0" * 64)):
        log = three()
        log.entries()[2][field] = value
        assert log.verify() == (False, 2)


def test_empty_log_verifies_and_round_trips(tmp_path):
    log = AuditLog()
    assert log.verify() == (True, None)
    path = str(tmp_path / "empty.jsonl")
    log.export(path)
    assert AuditLog.load(path).entries() == []


def test_tampering_later_entry_leaves_earlier_ones_valid():
    log = three()
    log.entries()[2]["details"] = {}
    assert log.verify() == (False, 2)
    log2 = three()
    log2.entries()[0]["timestamp"] = 0
    assert log2.verify() == (False, 0)


def test_details_order_does_not_change_hash():
    a = AuditLog().append("u", "v", {"b": 1, "a": 2}, 0)
    b = AuditLog().append("u", "v", {"a": 2, "b": 1}, 0)
    assert a == b
