import sqlite3

import pytest

from src.solution import KeyValueTable


def table(name="kv"):
    return KeyValueTable(sqlite3.connect(":memory:"), name)


def test_worked_example():
    t = table()
    t.set("a", "k", "v", 100, ttl=10)
    assert t.get("a", "k", 109) == "v"
    assert t.get("a", "k", 110) is None
    assert t.get("b", "k", 100) is None
    t.set("a", "p", "x", 100)
    assert t.keys("a", 10**9) == ["p"]


def test_invalid_table_and_names():
    with pytest.raises(ValueError):
        table("kv; DROP TABLE x")
    t = table()
    for ns, key in (("", "k"), ("a", ""), (None, "k"), ("a", 1)):
        with pytest.raises(ValueError):
            t.set(ns, key, "v", 0)


def test_delete_and_missing_rows():
    t = table()
    t.set("a", "k", "v", 0)
    assert t.delete("a", "k") is True
    assert t.delete("a", "k") is False
    assert t.get("a", "k", 0) is None


def test_keys_are_sorted_and_namespaced():
    t = table()
    for key in ("b", "a", "c"):
        t.set("ns", key, "v", 0)
    t.set("other", "z", "v", 0)
    t.set("ns", "gone", "v", 0, ttl=5)
    assert t.keys("ns", 5) == ["a", "b", "c"]
    assert t.keys("ns", 4) == ["a", "b", "c", "gone"]
    assert t.keys("other", 0) == ["z"]


def test_count_respects_expiry_boundary():
    t = table()
    t.set("a", "k", "v", 100, ttl=10)
    assert t.count("a", 109) == 1
    assert t.count("a", 110) == 0


def test_writes_are_committed_for_other_connections(tmp_path):
    path = str(tmp_path / "kv.db")
    t = KeyValueTable(sqlite3.connect(path), "kv")
    t.set("a", "k", "v", 0)
    other = sqlite3.connect(path)
    assert other.execute("SELECT value FROM kv WHERE key = 'k'").fetchone()[0] == "v"
