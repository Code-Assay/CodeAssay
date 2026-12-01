# task370: Audit Log with Hash Chain

## Description

Implement class AuditLog() whose entries form a hash chain. append(actor: str, action: str, details: dict, now: int) -> str creates an entry dict with the keys index (0-based position), actor, action, details, timestamp (now), previous_hash (64 zero characters for the first entry, otherwise the hash of the previous entry), and hash, where hash is hashlib.sha256 of the UTF-8 text previous_hash + json.dumps({'index', 'actor', 'action', 'details', 'timestamp'} as a dict with sort_keys=True), as hex; it stores the entry and returns the hash. Empty actor or action raises ValueError; details must be a dict that json.dumps accepts (TypeError otherwise), and no entry is stored on error. entries() -> the list of stored entry dicts (the same objects, so a caller can tamper with them in tests). verify() -> (ok: bool, first_bad_index or None) recomputes every hash and previous_hash link in order and reports the first entry whose stored hash differs from the recomputation or whose previous_hash differs from the previous entry's stored hash. export(path: str) writes one JSON object per line; load(path) -> AuditLog is a classmethod that reads the lines, rebuilds the log, and raises ValueError naming the first bad index when verify fails. Example: after three appends verify() == (True, None); after entries()[1]['details']['x'] = 'tampered', verify() == (False, 1); and exporting a valid log then loading it gives a log whose entries equal the original.

## Reference solution (src/solution.py)

```python
import hashlib
import json

GENESIS = "0" * 64
_FIELDS = ("index", "actor", "action", "details", "timestamp")


def _digest(previous_hash: str, entry: dict) -> str:
    body = json.dumps({k: entry[k] for k in _FIELDS}, sort_keys=True)
    return hashlib.sha256((previous_hash + body).encode("utf-8")).hexdigest()


class AuditLog:
    def __init__(self) -> None:
        self._entries: list = []

    def append(self, actor: str, action: str, details: dict, now: int) -> str:
        if not isinstance(actor, str) or not actor or not isinstance(action, str) or not action:
            raise ValueError("actor and action must be non-empty str")
        if not isinstance(details, dict):
            raise TypeError("details must be a dict")
        try:
            json.dumps(details, sort_keys=True)
        except (TypeError, ValueError) as exc:
            raise TypeError("details must be JSON-serializable") from exc
        previous = self._entries[-1]["hash"] if self._entries else GENESIS
        entry = {"index": len(self._entries), "actor": actor, "action": action, "details": details,
                 "timestamp": now, "previous_hash": previous}
        entry["hash"] = _digest(previous, entry)
        self._entries.append(entry)
        return entry["hash"]

    def entries(self) -> list:
        return self._entries

    def verify(self) -> tuple:
        previous = GENESIS
        for index, entry in enumerate(self._entries):
            if entry.get("previous_hash") != previous or entry.get("hash") != _digest(previous, entry):
                return False, index
            previous = entry["hash"]
        return True, None

    def export(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as fh:
            for entry in self._entries:
                fh.write(json.dumps(entry, sort_keys=True) + "\n")

    @classmethod
    def load(cls, path: str) -> "AuditLog":
        log = cls()
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    log._entries.append(json.loads(line))
        ok, bad = log.verify()
        if not ok:
            raise ValueError(f"hash chain broken at index {bad}")
        return log
```

## Full test suite (tests/test_solution.py)

```python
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
```
