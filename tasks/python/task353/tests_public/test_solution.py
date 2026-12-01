import sqlite3

import pytest

from src.solution import EventStore, VersionConflict


def store():
    return EventStore(sqlite3.connect(":memory:"))


def test_read_and_version():
    s = store()
    s.append("s", "a", {"k": 1}, 0)
    s.append("s", "b", {"k": 2}, 0)
    assert s.read("s") == [(1, "a", {"k": 1}), (2, "b", {"k": 2})]
    assert s.read("s", from_version=2) == [(2, "b", {"k": 2})]
    assert s.version("s") == 2 and s.version("other") == 0


def test_conflict_writes_nothing_and_later_append_succeeds():
    s = store()
    s.append("s", "a", {}, 0)
    with pytest.raises(VersionConflict):
        s.append("s", "b", {}, 0, expected_version=0)
    assert s.version("s") == 1
    assert s.append("s", "b", {}, 0, expected_version=1) == 2


def test_version_conflict_is_runtime_error():
    assert issubclass(VersionConflict, RuntimeError)


def test_project_on_empty_stream_returns_initial():
    s = store()
    assert s.project("nothing", lambda st, t, p: st + 1, 10) == 10


def test_events_are_committed_for_other_connections(tmp_path):
    path = str(tmp_path / "e.db")
    s = EventStore(sqlite3.connect(path))
    s.append("s", "a", {"v": 1}, 7)
    other = sqlite3.connect(path)
    assert other.execute("SELECT stream, type, version FROM events").fetchall() == [("s", "a", 1)]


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
