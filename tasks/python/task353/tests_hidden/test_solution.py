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


def test_streams_are_independent_and_sorted():
    s = store()
    s.append("zeta", "a", {}, 0)
    s.append("alpha", "a", {}, 0)
    s.append("alpha", "b", {}, 0)
    assert s.streams() == ["alpha", "zeta"]
    assert s.version("alpha") == 2 and s.version("zeta") == 1


def test_payload_stored_with_sorted_keys_and_round_trips():
    conn = sqlite3.connect(":memory:")
    s = EventStore(conn)
    s.append("s", "t", {"b": [1, 2], "a": {"z": None}}, 5)
    assert conn.execute("SELECT payload, recorded_at FROM events").fetchone() == ('{"a": {"z": null}, "b": [1, 2]}', 5)
    assert s.read("s")[0][2] == {"a": {"z": None}, "b": [1, 2]}


def test_expected_version_zero_for_new_stream():
    s = store()
    assert s.append("n", "a", {}, 0, expected_version=0) == 1
    with pytest.raises(VersionConflict):
        s.append("n", "b", {}, 0, expected_version=0)


def test_projection_sees_events_in_order():
    s = store()
    for i in range(5):
        s.append("s", "n", {"i": i}, i)
    assert s.project("s", lambda st, t, p: st + [p["i"]], []) == [0, 1, 2, 3, 4]
