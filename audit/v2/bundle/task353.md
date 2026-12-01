# task353: Append-Only Event Table with Projections

## Description

Implement class VersionConflict(RuntimeError) and class EventStore(conn) that creates, if absent, the table events(seq INTEGER PRIMARY KEY AUTOINCREMENT, stream TEXT NOT NULL, type TEXT NOT NULL, payload TEXT NOT NULL, version INTEGER NOT NULL, recorded_at INTEGER NOT NULL) with a unique index on (stream, version). append(stream: str, type: str, payload: dict, now: int, expected_version: int | None = None) -> int computes the current version of the stream as the number of its events, raises VersionConflict without writing when expected_version is given and differs from it, encodes the payload with json.dumps(payload, sort_keys=True) (a payload that is not a dict or is not JSON-serializable raises TypeError before any write), inserts the event with version current + 1, commits, and returns the new version; it commits only when the connection had no open transaction when append was called, and inside a caller transaction it works through a savepoint, leaves that transaction open, and a conflict or failure undoes only its own write; empty stream or type raises ValueError. read(stream, from_version: int = 1) -> list of (version, type, payload dict) with version >= from_version in version order. version(stream) -> int (0 for an unknown stream). project(stream, reducer, initial) folds the events in order with reducer(state, type, payload) and returns the final state. streams() -> sorted list of distinct stream names. Example: append('acct-1', 'opened', {}, 1) == 1; append('acct-1', 'deposited', {'amount': 5}, 2, expected_version=1) == 2; append('acct-1', 'x', {}, 3, expected_version=1) raises VersionConflict; project('acct-1', lambda s, t, p: s + p.get('amount', 0), 0) == 5.

## Reference solution (src/solution.py)

```python
import json


class VersionConflict(RuntimeError):
    """The stream's version differs from the version the caller expected."""


class EventStore:
    def __init__(self, conn) -> None:
        self._conn = conn
        conn.execute("CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY AUTOINCREMENT, stream TEXT NOT NULL, "
                     "type TEXT NOT NULL, payload TEXT NOT NULL, version INTEGER NOT NULL, recorded_at INTEGER NOT NULL)")
        conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS events_stream_version ON events (stream, version)")
        conn.commit()

    def version(self, stream: str) -> int:
        return self._conn.execute("SELECT COUNT(*) FROM events WHERE stream = ?", (stream,)).fetchone()[0]

    def append(self, stream: str, type: str, payload: dict, now: int, expected_version=None) -> int:
        if not isinstance(stream, str) or not stream or not isinstance(type, str) or not type:
            raise ValueError("stream and type must be non-empty str")
        if not isinstance(payload, dict):
            raise TypeError("payload must be a dict")
        try:
            encoded = json.dumps(payload, sort_keys=True)
        except (TypeError, ValueError) as exc:
            raise TypeError("payload must be JSON-serializable") from exc
        started = not self._conn.in_transaction
        self._conn.execute("SAVEPOINT es_append")
        try:
            current = self.version(stream)
            if expected_version is not None and expected_version != current:
                raise VersionConflict(f"expected version {expected_version}, stream is at {current}")
            self._conn.execute("INSERT INTO events (stream, type, payload, version, recorded_at) VALUES (?, ?, ?, ?, ?)",
                               (stream, type, encoded, current + 1, now))
        except Exception:
            self._conn.execute("ROLLBACK TO SAVEPOINT es_append")
            self._conn.execute("RELEASE SAVEPOINT es_append")
            if started:
                self._conn.commit()
            raise
        self._conn.execute("RELEASE SAVEPOINT es_append")
        if started:
            self._conn.commit()
        return current + 1

    def read(self, stream: str, from_version: int = 1) -> list:
        rows = self._conn.execute("SELECT version, type, payload FROM events WHERE stream = ? AND version >= ? ORDER BY version",
                                  (stream, from_version)).fetchall()
        return [(v, t, json.loads(p)) for v, t, p in rows]

    def project(self, stream: str, reducer, initial):
        state = initial
        for _, type_, payload in self.read(stream):
            state = reducer(state, type_, payload)
        return state

    def streams(self) -> list:
        return [r[0] for r in self._conn.execute("SELECT DISTINCT stream FROM events ORDER BY stream")]
```

## Full test suite (tests/test_solution.py)

```python
import sqlite3

import pytest

from src.solution import EventStore, VersionConflict


def store():
    return EventStore(sqlite3.connect(":memory:"))


def test_worked_example():
    s = store()
    assert s.append("acct-1", "opened", {}, 1) == 1
    assert s.append("acct-1", "deposited", {"amount": 5}, 2, expected_version=1) == 2
    with pytest.raises(VersionConflict):
        s.append("acct-1", "x", {}, 3, expected_version=1)
    assert s.project("acct-1", lambda st, t, p: st + p.get("amount", 0), 0) == 5


def test_read_and_version():
    s = store()
    s.append("s", "a", {"k": 1}, 0)
    s.append("s", "b", {"k": 2}, 0)
    assert s.read("s") == [(1, "a", {"k": 1}), (2, "b", {"k": 2})]
    assert s.read("s", from_version=2) == [(2, "b", {"k": 2})]
    assert s.version("s") == 2 and s.version("other") == 0


def test_validation_errors_write_nothing():
    s = store()
    with pytest.raises(ValueError):
        s.append("", "t", {}, 0)
    with pytest.raises(ValueError):
        s.append("s", "", {}, 0)
    with pytest.raises(TypeError):
        s.append("s", "t", ["list"], 0)
    with pytest.raises(TypeError):
        s.append("s", "t", {"x": object()}, 0)
    assert s.version("s") == 0


def test_conflict_writes_nothing_and_later_append_succeeds():
    s = store()
    s.append("s", "a", {}, 0)
    with pytest.raises(VersionConflict):
        s.append("s", "b", {}, 0, expected_version=0)
    assert s.version("s") == 1
    assert s.append("s", "b", {}, 0, expected_version=1) == 2


def test_streams_are_independent_and_sorted():
    s = store()
    s.append("zeta", "a", {}, 0)
    s.append("alpha", "a", {}, 0)
    s.append("alpha", "b", {}, 0)
    assert s.streams() == ["alpha", "zeta"]
    assert s.version("alpha") == 2 and s.version("zeta") == 1


def test_version_conflict_is_runtime_error():
    assert issubclass(VersionConflict, RuntimeError)


def test_payload_stored_with_sorted_keys_and_round_trips():
    conn = sqlite3.connect(":memory:")
    s = EventStore(conn)
    s.append("s", "t", {"b": [1, 2], "a": {"z": None}}, 5)
    assert conn.execute("SELECT payload, recorded_at FROM events").fetchone() == ('{"a": {"z": null}, "b": [1, 2]}', 5)
    assert s.read("s")[0][2] == {"a": {"z": None}, "b": [1, 2]}


def test_project_on_empty_stream_returns_initial():
    s = store()
    assert s.project("nothing", lambda st, t, p: st + 1, 10) == 10


def test_expected_version_zero_for_new_stream():
    s = store()
    assert s.append("n", "a", {}, 0, expected_version=0) == 1
    with pytest.raises(VersionConflict):
        s.append("n", "b", {}, 0, expected_version=0)


def test_events_are_committed_for_other_connections(tmp_path):
    path = str(tmp_path / "e.db")
    s = EventStore(sqlite3.connect(path))
    s.append("s", "a", {"v": 1}, 7)
    other = sqlite3.connect(path)
    assert other.execute("SELECT stream, type, version FROM events").fetchall() == [("s", "a", 1)]


def test_projection_sees_events_in_order():
    s = store()
    for i in range(5):
        s.append("s", "n", {"i": i}, i)
    assert s.project("s", lambda st, t, p: st + [p["i"]], []) == [0, 1, 2, 3, 4]


def test_append_inside_a_caller_transaction_keeps_earlier_uncommitted_work():
    conn = sqlite3.connect(":memory:")
    s = EventStore(conn)
    s.append("s", "a", {}, 0)
    conn.execute("INSERT INTO events (stream, type, payload, version, recorded_at) VALUES ('side', 'x', '{}', 1, 0)")
    assert conn.in_transaction
    with pytest.raises(VersionConflict):
        s.append("s", "b", {}, 0, expected_version=0)
    assert conn.in_transaction
    assert s.version("side") == 1
    assert s.append("s", "b", {}, 0, expected_version=1) == 2
    assert conn.in_transaction
    conn.commit()
    assert s.streams() == ["s", "side"] and s.version("s") == 2
```
