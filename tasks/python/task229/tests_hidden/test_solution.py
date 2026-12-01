import sqlite3

import pytest

from src.solution import insert_batch

COLS = ["id", "sku"]


def make_conn(path=":memory:"):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, sku TEXT UNIQUE NOT NULL)")
    conn.commit()
    return conn


def ids(conn):
    return [r[0] for r in conn.execute("SELECT id FROM t ORDER BY id")]


def test_worked_example():
    conn = make_conn()
    result = insert_batch(conn, "t", COLS, [(1, "a"), (2, "b"), (3, "a"), (4, "c")])
    assert result == {"inserted": 3, "failed": [(2, "UNIQUE constraint failed: t.sku")]}
    assert ids(conn) == [1, 2, 4]
    fresh = make_conn()
    with pytest.raises(sqlite3.IntegrityError):
        insert_batch(fresh, "t", COLS, [(1, "a"), (2, "b"), (3, "a"), (4, "c")], on_error="abort")
    assert ids(fresh) == []


def test_empty_rows_returns_zero_counts():
    conn = make_conn()
    assert insert_batch(conn, "t", COLS, []) == {"inserted": 0, "failed": []}
    assert insert_batch(conn, "t", COLS, [], on_error="abort") == {"inserted": 0, "failed": []}
    assert ids(conn) == []


def test_abort_leaves_nothing_even_when_earlier_rows_were_fine():
    conn = make_conn()
    conn.execute("INSERT INTO t VALUES (1, 'pre')")
    conn.commit()
    with pytest.raises(sqlite3.IntegrityError):
        insert_batch(conn, "t", COLS, [(2, "a"), (3, "b"), (4, "pre"), (5, "c")], on_error="abort")
    assert ids(conn) == [1]
    assert not conn.in_transaction


def test_injection_in_identifiers_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        insert_batch(conn, "t; DROP TABLE t", COLS, [(1, "a")])
    with pytest.raises(ValueError):
        insert_batch(conn, "t", ["id", "sku) VALUES (1, 'x'); --"], [(1, "a")])
    with pytest.raises(ValueError):
        insert_batch(conn, "t", [], [])
    assert ids(conn) == []


def test_failed_indexes_are_zero_based_positions_in_rows():
    conn = make_conn()
    rows = [(1, "a"), (1, "b"), (2, "c"), (3, "a"), (4, "d"), (4, "e")]
    result = insert_batch(conn, "t", COLS, rows)
    assert result["inserted"] == 3
    assert [i for i, _ in result["failed"]] == [1, 3, 5]
    assert ids(conn) == [1, 2, 4]


def test_values_are_bound_not_interpreted():
    conn = make_conn()
    evil = "x'); DROP TABLE t; --"
    assert insert_batch(conn, "t", COLS, [(1, evil)]) == {"inserted": 1, "failed": []}
    assert conn.execute("SELECT sku FROM t").fetchone() == (evil,)


def test_inside_caller_transaction_does_not_commit_or_end_it():
    conn = make_conn()
    conn.execute("BEGIN")
    result = insert_batch(conn, "t", ["id", "sku"], [(1, "a"), (2, "b")])
    assert result["inserted"] == 2
    assert conn.in_transaction is True
    conn.rollback()
    assert ids(conn) == []


def test_rows_are_committed_and_visible_to_another_connection(tmp_path):
    path = str(tmp_path / "batch.sqlite")
    conn = make_conn(path)
    insert_batch(conn, "t", ["id", "sku"], [(1, "a"), (2, "b")])
    other = sqlite3.connect(path)
    assert other.execute("SELECT COUNT(*) FROM t").fetchone()[0] == 2
    other.close()
