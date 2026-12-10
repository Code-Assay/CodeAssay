import sqlite3

import pytest

from src.solution import KeyValueTable


def test_rule02_existing_table_is_used_and_not_created_again():
    """Rule 2: creates it if absent"""
    conn = sqlite3.connect(":memory:")
    first = KeyValueTable(conn, "cache_items")
    first.set("users", "u1", "ann", 50)
    second = KeyValueTable(conn, "cache_items")
    assert second.get("users", "u1", 60) == "ann"

    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE store (namespace TEXT NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL, "
                 "expires_at INTEGER NULL, PRIMARY KEY(namespace, key))")
    conn.execute("INSERT INTO store (namespace, key, value, expires_at) VALUES ('n', 'k', 'kept', NULL)")
    conn.commit()
    t = KeyValueTable(conn, "store")
    assert t.get("n", "k", 7) == "kept"


def test_rule03_table_has_the_stated_columns():
    """Rule 3: with the columns namespace TEXT NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL, expires_at INTEGER NULL"""
    conn = sqlite3.connect(":memory:")
    KeyValueTable(conn, "kv_cols")
    info = conn.execute('PRAGMA table_info("kv_cols")').fetchall()
    columns = {row[1].lower(): (row[2].upper(), row[3]) for row in info}
    assert columns == {
        "namespace": ("TEXT", 1),
        "key": ("TEXT", 1),
        "value": ("TEXT", 1),
        "expires_at": ("INTEGER", 0),
    }


def test_rule04_primary_key_is_namespace_and_key():
    """Rule 4: PRIMARY KEY(namespace, key)"""
    conn = sqlite3.connect(":memory:")
    t = KeyValueTable(conn, "kv_pk")
    t.set("north", "id", "n-value", 10)
    t.set("south", "id", "s-value", 10)
    t.set("east", "id", "e-value", 10, ttl=5)
    assert t.get("north", "id", 12) == "n-value"
    assert t.get("south", "id", 12) == "s-value"
    assert t.get("east", "id", 12) == "e-value"
    info = conn.execute('PRAGMA table_info("kv_pk")').fetchall()
    assert {row[1].lower() for row in info if row[5]} == {"namespace", "key"}


def test_rule06_second_set_replaces_the_row():
    """Rule 6: inserts or replaces the row"""
    t = KeyValueTable(sqlite3.connect(":memory:"), "kv")
    t.set("cfg", "mode", "slow", 10)
    t.set("cfg", "mode", "fast", 20, ttl=30)
    assert t.get("cfg", "mode", 49) == "fast"
    assert t.count("cfg", 49) == 1
    assert t.get("cfg", "mode", 50) is None


def test_rule09_ttl_that_is_not_an_int_raises_value_error():
    """Rule 9: ttl must be an int [...] when given [...] otherwise ValueError"""
    t = KeyValueTable(sqlite3.connect(":memory:"), "kv")
    for bad in (2.0, 7.25, "3", [4]):
        with pytest.raises(ValueError):
            t.set("a", "k", "v", 0, ttl=bad)


def test_rule10_ttl_zero_or_negative_raises_value_error():
    """Rule 10: > 0"""
    t = KeyValueTable(sqlite3.connect(":memory:"), "kv")
    for bad in (0, -5, -3600):
        with pytest.raises(ValueError):
            t.set("jobs", "j1", "queued", 1000, ttl=bad)


def test_rule11_bool_ttl_raises_value_error():
    """Rule 11: (bool excluded)"""
    t = KeyValueTable(sqlite3.connect(":memory:"), "kv")
    for bad in (True, False):
        with pytest.raises(ValueError):
            t.set("session", "token", "abc", 500, ttl=bad)


def test_rule14_value_that_is_not_a_str_raises_type_error():
    """Rule 14: a non-str value raises TypeError"""
    t = KeyValueTable(sqlite3.connect(":memory:"), "kv")
    for bad in (12, 3.5, b"bytes", ["v"], None):
        with pytest.raises(TypeError):
            t.set("a", "k", bad, 0)


def test_rule18_get_deletes_the_expired_row_it_finds():
    """Rule 18: and an expired row found by get is deleted"""
    conn = sqlite3.connect(":memory:")
    t = KeyValueTable(conn, "kv_exp")
    t.set("s", "old", "x", 100, ttl=20)
    assert t.get("s", "old", 120) is None
    left = conn.execute("SELECT COUNT(*) FROM kv_exp WHERE namespace = 's' AND key = 'old'").fetchone()[0]
    assert left == 0


def test_rule23_purge_returns_the_number_of_expired_rows():
    """Rule 23: purge(now) -> number of expired rows deleted"""
    t = KeyValueTable(sqlite3.connect(":memory:"), "kv")
    t.set("a", "k1", "v", 0, ttl=3)
    t.set("a", "k2", "v", 0, ttl=4)
    t.set("b", "k1", "v", 0, ttl=5)
    t.set("b", "k9", "v", 0, ttl=50)
    t.set("c", "k", "v", 0)
    assert t.purge(2) == 0
    assert t.purge(5) == 3


def test_rule24_purge_deletes_the_expired_rows_of_every_namespace():
    """Rule 24: expired rows deleted across all namespaces"""
    conn = sqlite3.connect(":memory:")
    t = KeyValueTable(conn, "kv_purge")
    t.set("a", "gone1", "v", 0, ttl=3)
    t.set("b", "gone2", "v", 0, ttl=5)
    t.set("b", "stays", "v", 0, ttl=6)
    t.set("c", "forever", "v", 0)
    t.purge(5)
    rows = sorted(conn.execute("SELECT namespace, key FROM kv_purge").fetchall())
    assert rows == [("b", "stays"), ("c", "forever")]


def test_rule26_count_looks_at_one_namespace():
    """Rule 26: rows in the namespace"""
    t = KeyValueTable(sqlite3.connect(":memory:"), "kv")
    t.set("red", "a", "1", 0)
    t.set("red", "b", "2", 0)
    t.set("blue", "a", "3", 0)
    t.set("green", "z", "4", 0, ttl=9)
    assert t.count("red", 5) == 2
    assert t.count("blue", 5) == 1
    assert t.count("green", 5) == 1
    assert t.count("none", 5) == 0
