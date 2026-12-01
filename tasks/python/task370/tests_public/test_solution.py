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


def test_first_entry_hash_matches_manual_computation():
    log = AuditLog()
    h = log.append("a", "b", {"k": [1, 2]}, 5)
    body = json.dumps({"index": 0, "actor": "a", "action": "b", "details": {"k": [1, 2]}, "timestamp": 5}, sort_keys=True)
    assert h == hashlib.sha256(("0" * 64 + body).encode()).hexdigest()
    assert log.entries()[0]["previous_hash"] == "0" * 64


def test_chain_links_and_indexes():
    log = three()
    e = log.entries()
    assert [x["index"] for x in e] == [0, 1, 2]
    assert e[1]["previous_hash"] == e[0]["hash"] and e[2]["previous_hash"] == e[1]["hash"]


def test_load_rejects_broken_chain(tmp_path):
    log = three()
    log.entries()[0]["details"] = {"changed": True}
    path = str(tmp_path / "bad.jsonl")
    log.export(path)
    with pytest.raises(ValueError) as info:
        AuditLog.load(path)
    assert "0" in str(info.value)


def test_export_writes_one_json_object_per_line(tmp_path):
    log = three()
    path = str(tmp_path / "log.jsonl")
    log.export(path)
    lines = open(path, encoding="utf-8").read().splitlines()
    assert len(lines) == 3
    assert all(json.loads(line)["index"] == i for i, line in enumerate(lines))


def test_append_returns_hash_stored_in_entry_and_is_hex():
    log = AuditLog()
    h = log.append("a", "b", {}, 0)
    assert h == log.entries()[0]["hash"]
    assert len(h) == 64 and all(c in "0123456789abcdef" for c in h)


def test_removed_entry_breaks_the_chain():
    log = three()
    del log.entries()[1]
    assert log.verify() == (False, 1)
