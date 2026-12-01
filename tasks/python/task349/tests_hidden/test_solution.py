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


def test_worked_example():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, name TEXT)")
    conn.execute("INSERT INTO t VALUES (1, 'a')")
    conn.commit()
    result = upsert_rows(conn, "t", ["id"], [{"id": 1, "name": "a"}, {"id": 1, "name": "b"}, {"id": 2, "name": "c"}])
    assert result == {"inserted": 1, "updated": 1, "unchanged": 1, "errors": []}
    assert conn.execute("SELECT id, name FROM t ORDER BY id").fetchall() == [(1, "b"), (2, "c")]


def test_validation_errors_before_any_write():
    conn = make_conn()
    with pytest.raises(ValueError):
        upsert_rows(conn, "t; DROP TABLE t", ["id"], [{"id": 1, "name": "x", "sku": "s9"}])
    with pytest.raises(ValueError):
        upsert_rows(conn, "t", [], [{"id": 1, "name": "x", "sku": "s9"}])
    with pytest.raises(ValueError):
        upsert_rows(conn, "t", ["id"], [{"id": 1, "name": "x", "sku": "s9"}, {"id": 2, "name": "y"}])
    with pytest.raises(ValueError):
        upsert_rows(conn, "t", ["nope"], [{"id": 1, "name": "x", "sku": "s9"}])
    with pytest.raises(ValueError):
        upsert_rows(conn, "t", ["id"], [("id", 1)])
    assert rows(conn) == [(1, "a", "s1")]


def test_unchanged_detection_compares_all_non_key_values():
    conn = make_conn()
    result = upsert_rows(conn, "t", ["id"], [{"id": 1, "name": "a", "sku": "s1"}, {"id": 1, "name": "a", "sku": "s2"}])
    assert (result["unchanged"], result["updated"]) == (1, 1)
    assert rows(conn) == [(1, "a", "s2")]


def test_results_are_committed_for_other_connections(tmp_path):
    path = str(tmp_path / "u.db")
    conn = make_conn(path)
    upsert_rows(conn, "t", ["id"], [{"id": 5, "name": "e", "sku": "s5"}])
    other = sqlite3.connect(path)
    assert other.execute("SELECT name FROM t WHERE id = 5").fetchone() == ("e",)


def test_null_values_are_handled_in_comparison():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE n (id INTEGER PRIMARY KEY, v TEXT)")
    conn.execute("INSERT INTO n VALUES (1, NULL)")
    conn.commit()
    result = upsert_rows(conn, "n", ["id"], [{"id": 1, "v": None}, {"id": 1, "v": "x"}])
    assert (result["unchanged"], result["updated"]) == (1, 1)


def test_invalid_column_name_in_rows_raises_value_error():
    conn = make_conn()
    with pytest.raises(ValueError):
        upsert_rows(conn, "t", ["id"], [{"id": 1, "name": "x", "sku": "s", "bad name": 1}])


def test_null_key_values_match_stored_null_rows():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (k TEXT, v TEXT)")
    conn.commit()
    result = upsert_rows(conn, "t", ["k"], [{"k": None, "v": "a"}, {"k": None, "v": "a"}, {"k": None, "v": "b"}])
    assert result == {"inserted": 1, "updated": 1, "unchanged": 1, "errors": []}
    assert conn.execute("SELECT k, v FROM t").fetchall() == [(None, "b")]
