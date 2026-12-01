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


def test_repeated_gets_hit_the_cache():
    c = RowCache(make_conn(), "t", 5)
    for _ in range(4):
        assert c.get(2) == {"id": 2, "name": "b"}
    assert stats(c) == (3, 1, 0)


def test_returned_dict_is_a_copy():
    c = RowCache(make_conn(), "t", 3)
    first = c.get(1)
    first["name"] = "mutated"
    first["extra"] = True
    second = c.get(1)
    assert second == {"id": 1, "name": "a"}
    assert second is not first
    assert c.hits == 1


def test_injection_in_table_and_change_keys_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        RowCache(conn, "t; DROP TABLE t", 2)
    c = RowCache(conn, "t", 2)
    with pytest.raises(ValueError):
        c.update(1, {"name = 'x' WHERE 1=1; --": "y"})
    assert conn.execute("SELECT name FROM t WHERE id = 1").fetchone() == ("a",)


def test_hit_refreshes_recency_so_lru_is_evicted():
    c = RowCache(make_conn(), "t", 2)
    c.get(1)
    c.get(2)
    c.get(1)
    c.get(3)
    assert c.evictions == 1
    assert c.get(1) == {"id": 1, "name": "a"}
    assert c.hits == 2
    assert c.get(2) == {"id": 2, "name": "b"}
    assert c.misses == 4


def test_invalidate_all_forces_misses_but_keeps_counters():
    c = RowCache(make_conn(), "t", 3)
    c.get(1)
    c.get(2)
    c.get(1)
    assert stats(c) == (1, 2, 0)
    c.invalidate_all()
    c.get(1)
    c.get(2)
    assert stats(c) == (1, 4, 0)


def test_empty_changes_raises_and_keeps_cache():
    conn = make_conn()
    c = RowCache(conn, "t", 3)
    c.get(1)
    with pytest.raises(ValueError):
        c.update(1, {})
    assert c.get(1) == {"id": 1, "name": "a"}
    assert c.hits == 1


def test_update_inside_a_caller_transaction_keeps_earlier_uncommitted_work():
    conn = make_conn()
    c = RowCache(conn, "t", 2)
    conn.execute("INSERT INTO t VALUES (9, 'nine')")
    assert conn.in_transaction
    with pytest.raises(KeyError):
        c.update(42, {"name": "x"})
    assert conn.in_transaction
    assert conn.execute("SELECT name FROM t WHERE id = 9").fetchone() == ("nine",)
    c.update(1, {"name": "z"})
    assert conn.in_transaction
    conn.commit()
    assert conn.execute("SELECT name FROM t WHERE id IN (1, 9) ORDER BY id").fetchall() == [("z",), ("nine",)]
    assert c.get(1) == {"id": 1, "name": "z"}


def test_sql_error_in_update_leaves_no_open_transaction():
    conn = make_conn()
    c = RowCache(conn, "t", 2)
    with pytest.raises(sqlite3.OperationalError):
        c.update(1, {"nope": "z"})
    assert not conn.in_transaction
    assert c.get(1) == {"id": 1, "name": "a"}
