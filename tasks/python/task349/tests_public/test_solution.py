import sqlite3

import pytest

from src.solution import upsert_rows


def make_conn(path=":memory:"):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, name TEXT, sku TEXT UNIQUE)")
    conn.execute("INSERT INTO t VALUES (1, 'a', 's1')")
    conn.commit()
    return conn


def rows(conn):
    return conn.execute("SELECT id, name, sku FROM t ORDER BY id").fetchall()


def test_empty_rows_returns_zero_counts():
    conn = make_conn()
    assert upsert_rows(conn, "t", ["id"], []) == {"inserted": 0, "updated": 0, "unchanged": 0, "errors": []}


def test_constraint_error_is_isolated_to_its_row():
    conn = make_conn()
    result = upsert_rows(conn, "t", ["id"], [
        {"id": 2, "name": "b", "sku": "s1"},   # duplicate sku
        {"id": 3, "name": "c", "sku": "s3"},
    ])
    assert result["inserted"] == 1 and len(result["errors"]) == 1 and result["errors"][0][0] == 0
    assert "UNIQUE" in result["errors"][0][1]
    assert rows(conn) == [(1, "a", "s1"), (3, "c", "s3")]


def test_composite_key_columns():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE p (a INTEGER, b INTEGER, v TEXT, PRIMARY KEY(a, b))")
    conn.commit()
    result = upsert_rows(conn, "p", ["a", "b"], [{"a": 1, "b": 1, "v": "x"}, {"a": 1, "b": 2, "v": "y"}, {"a": 1, "b": 1, "v": "z"}])
    assert result == {"inserted": 2, "updated": 1, "unchanged": 0, "errors": []}
    assert conn.execute("SELECT v FROM p ORDER BY a, b").fetchall() == [("z",), ("y",)]


def test_rows_with_only_key_columns_are_inserted_or_unchanged():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE k (id INTEGER PRIMARY KEY)")
    conn.commit()
    result = upsert_rows(conn, "k", ["id"], [{"id": 1}, {"id": 1}, {"id": 2}])
    assert result == {"inserted": 2, "updated": 0, "unchanged": 1, "errors": []}


def test_error_indexes_refer_to_positions_in_rows():
    conn = make_conn()
    result = upsert_rows(conn, "t", ["id"], [
        {"id": 7, "name": "g", "sku": "s7"},
        {"id": 8, "name": "h", "sku": "s7"},
        {"id": 9, "name": "i", "sku": "s7"},
    ])
    assert [e[0] for e in result["errors"]] == [1, 2]
    assert result["inserted"] == 1


def test_counts_accumulate_over_several_rows():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, name TEXT)")
    conn.executemany("INSERT INTO t VALUES (?, ?)", [(1, "a"), (2, "b"), (3, "c")])
    conn.commit()
    same = [{"id": 1, "name": "a"}, {"id": 2, "name": "b"}, {"id": 3, "name": "c"}]
    assert upsert_rows(conn, "t", ["id"], same)["unchanged"] == 3
    changed = [{"id": 1, "name": "x"}, {"id": 2, "name": "y"}, {"id": 3, "name": "c"}]
    result = upsert_rows(conn, "t", ["id"], changed)
    assert result["updated"] == 2 and result["unchanged"] == 1


def test_open_caller_transaction_raises_before_any_row_and_is_kept():
    conn = make_conn()
    conn.execute("INSERT INTO t VALUES (2, 'b', 's2')")
    assert conn.in_transaction
    with pytest.raises(sqlite3.OperationalError):
        upsert_rows(conn, "t", ["id"], [{"id": 3, "name": "c", "sku": "s3"}])
    assert conn.in_transaction
    assert rows(conn) == [(1, "a", "s1"), (2, "b", "s2")]
