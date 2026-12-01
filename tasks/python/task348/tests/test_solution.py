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


def test_replace_updates_value_and_expiry():
    t = table()
    t.set("a", "k", "one", 0, ttl=5)
    t.set("a", "k", "two", 0)
    assert t.get("a", "k", 1000) == "two"
    assert t.count("a", 1000) == 1


def test_invalid_table_and_names():
    with pytest.raises(ValueError):
        table("kv; DROP TABLE x")
    t = table()
    for ns, key in (("", "k"), ("a", ""), (None, "k"), ("a", 1)):
        with pytest.raises(ValueError):
            t.set(ns, key, "v", 0)


def test_expired_row_is_deleted_on_get():
    conn = sqlite3.connect(":memory:")
    t = KeyValueTable(conn, "kv")
    t.set("a", "k", "v", 0, ttl=1)
    assert t.get("a", "k", 1) is None
    assert conn.execute("SELECT COUNT(*) FROM kv").fetchone()[0] == 0


def test_delete_and_missing_rows():
    t = table()
    t.set("a", "k", "v", 0)
    assert t.delete("a", "k") is True
    assert t.delete("a", "k") is False
    assert t.get("a", "k", 0) is None


def test_ttl_and_value_validation():
    t = table()
    for bad in (0, -1, True, 1.5):
        with pytest.raises(ValueError):
            t.set("a", "k", "v", 0, ttl=bad)
    with pytest.raises(TypeError):
        t.set("a", "k", 5, 0)


def test_keys_are_sorted_and_namespaced():
    t = table()
    for key in ("b", "a", "c"):
        t.set("ns", key, "v", 0)
    t.set("other", "z", "v", 0)
    t.set("ns", "gone", "v", 0, ttl=5)
    assert t.keys("ns", 5) == ["a", "b", "c"]
    assert t.keys("ns", 4) == ["a", "b", "c", "gone"]
    assert t.keys("other", 0) == ["z"]


def test_purge_removes_only_expired_rows_across_namespaces():
    t = table()
    t.set("a", "k1", "v", 0, ttl=10)
    t.set("b", "k2", "v", 0, ttl=20)
    t.set("b", "k3", "v", 0)
    assert t.purge(10) == 1
    assert t.purge(10) == 0
    assert t.purge(20) == 1
    assert t.count("b", 20) == 1


def test_count_respects_expiry_boundary():
    t = table()
    t.set("a", "k", "v", 100, ttl=10)
    assert t.count("a", 109) == 1
    assert t.count("a", 110) == 0


def test_same_key_in_two_namespaces_is_independent():
    t = table()
    t.set("a", "k", "va", 0)
    t.set("b", "k", "vb", 0)
    assert t.get("a", "k", 0) == "va" and t.get("b", "k", 0) == "vb"
    t.delete("a", "k")
    assert t.get("b", "k", 0) == "vb"


def test_writes_are_committed_for_other_connections(tmp_path):
    path = str(tmp_path / "kv.db")
    t = KeyValueTable(sqlite3.connect(path), "kv")
    t.set("a", "k", "v", 0)
    other = sqlite3.connect(path)
    assert other.execute("SELECT value FROM kv WHERE key = 'k'").fetchone()[0] == "v"


def test_bool_ttl_is_rejected_and_writes_nothing():
    t = table()
    for bad in (True, False):
        with pytest.raises(ValueError):
            t.set("a", "k", "v", 0, ttl=bad)
    assert t.get("a", "k", 0) is None
