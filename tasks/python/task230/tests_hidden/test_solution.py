import sqlite3

import pytest

from src.solution import RowCache


def make_conn(rows=((1, "a"), (2, "b"), (3, "c"))):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, name TEXT)")
    conn.executemany("INSERT INTO t VALUES (?, ?)", list(rows))
    conn.commit()
    return conn


def stats(c):
    return (c.hits, c.misses, c.evictions)


def test_worked_example():
    c = RowCache(make_conn(), "t", 2)
    assert c.get(1) == {"id": 1, "name": "a"}
    assert c.get(1) == {"id": 1, "name": "a"}
    assert c.get(2) == {"id": 2, "name": "b"}
    assert c.get(3) == {"id": 3, "name": "c"}
    assert c.get(1) == {"id": 1, "name": "a"}
    assert stats(c) == (1, 4, 2)
    c.update(1, {"name": "z"})
    assert c.get(1) == {"id": 1, "name": "z"}
    assert c.misses == 5


def test_max_entries_one_evicts_on_every_new_row():
    c = RowCache(make_conn(), "t", 1)
    c.get(1)
    c.get(2)
    c.get(1)
    assert stats(c) == (0, 3, 2)
    c.get(1)
    assert stats(c) == (1, 3, 2)


def test_max_entries_below_one_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        RowCache(conn, "t", 0)
    with pytest.raises(ValueError):
        RowCache(conn, "t", -3)
    assert RowCache(conn, "t", 1).get(1) == {"id": 1, "name": "a"}


def test_missing_row_returns_none_and_is_not_cached():
    c = RowCache(make_conn(), "t", 2)
    assert c.get(99) is None
    assert c.get(99) is None
    assert stats(c) == (0, 2, 0)
    c.get(1)
    c.get(2)
    assert c.evictions == 0


def test_update_missing_row_raises_key_error():
    c = RowCache(make_conn(), "t", 2)
    with pytest.raises(KeyError):
        c.update(42, {"name": "x"})
    assert c.get(42) is None


def test_update_persists_and_binds_values():
    conn = make_conn()
    c = RowCache(conn, "t", 3)
    c.get(2)
    evil = "x'; DROP TABLE t; --"
    c.update(2, {"name": evil})
    assert conn.execute("SELECT name FROM t WHERE id = 2").fetchone() == (evil,)
    assert c.get(2) == {"id": 2, "name": evil}
    assert stats(c) == (0, 2, 0)


def test_bool_max_entries_raises_value_error():
    with pytest.raises(ValueError):
        RowCache(sqlite3.connect(":memory:"), "items", True)


def test_update_on_an_idle_connection_commits_for_other_connections(tmp_path):
    path = str(tmp_path / "rows.db")
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, name TEXT)")
    conn.execute("INSERT INTO t VALUES (1, 'a')")
    conn.commit()
    RowCache(conn, "t", 2).update(1, {"name": "z"})
    assert not conn.in_transaction
    other = sqlite3.connect(path)
    assert other.execute("SELECT name FROM t WHERE id = 1").fetchone() == ("z",)
