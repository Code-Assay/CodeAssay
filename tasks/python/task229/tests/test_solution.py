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


def test_all_rows_valid_are_inserted_and_persisted():
    conn = make_conn()
    result = insert_batch(conn, "t", COLS, [(10, "x"), (11, "y"), (12, "z")])
    assert result == {"inserted": 3, "failed": []}
    assert conn.execute("SELECT id, sku FROM t ORDER BY id").fetchall() == [
        (10, "x"), (11, "y"), (12, "z")
    ]
    assert not conn.in_transaction


def test_empty_rows_returns_zero_counts():
    conn = make_conn()
    assert insert_batch(conn, "t", COLS, []) == {"inserted": 0, "failed": []}
    assert insert_batch(conn, "t", COLS, [], on_error="abort") == {"inserted": 0, "failed": []}
    assert ids(conn) == []


def test_single_row_and_single_column():
    conn = make_conn()
    assert insert_batch(conn, "t", ["sku"], [("only",)]) == {"inserted": 1, "failed": []}
    assert conn.execute("SELECT sku FROM t").fetchall() == [("only",)]


def test_abort_leaves_nothing_even_when_earlier_rows_were_fine():
    conn = make_conn()
    conn.execute("INSERT INTO t VALUES (1, 'pre')")
    conn.commit()
    with pytest.raises(sqlite3.IntegrityError):
        insert_batch(conn, "t", COLS, [(2, "a"), (3, "b"), (4, "pre"), (5, "c")], on_error="abort")
    assert ids(conn) == [1]
    assert not conn.in_transaction


def test_wrong_arity_raises_before_any_write():
    conn = make_conn()
    with pytest.raises(ValueError):
        insert_batch(conn, "t", COLS, [(1, "a"), (2, "b"), (3,), (4, "d")])
    with pytest.raises(ValueError):
        insert_batch(conn, "t", COLS, [(1, "a", "extra")])
    assert ids(conn) == []


def test_injection_in_identifiers_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        insert_batch(conn, "t; DROP TABLE t", COLS, [(1, "a")])
    with pytest.raises(ValueError):
        insert_batch(conn, "t", ["id", "sku) VALUES (1, 'x'); --"], [(1, "a")])
    with pytest.raises(ValueError):
        insert_batch(conn, "t", [], [])
    assert ids(conn) == []


def test_unknown_on_error_mode_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        insert_batch(conn, "t", COLS, [(1, "a")], on_error="ignore")
    assert ids(conn) == []


def test_failed_indexes_are_zero_based_positions_in_rows():
    conn = make_conn()
    rows = [(1, "a"), (1, "b"), (2, "c"), (3, "a"), (4, "d"), (4, "e")]
    result = insert_batch(conn, "t", COLS, rows)
    assert result["inserted"] == 3
    assert [i for i, _ in result["failed"]] == [1, 3, 5]
    assert ids(conn) == [1, 2, 4]


def test_not_null_violation_recorded_and_later_rows_continue():
    conn = make_conn()
    result = insert_batch(conn, "t", COLS, [(1, None), (2, "b")])
    assert result["inserted"] == 1
    assert len(result["failed"]) == 1
    assert result["failed"][0][0] == 0
    assert "NOT NULL" in result["failed"][0][1]
    assert ids(conn) == [2]


def test_values_are_bound_not_interpreted():
    conn = make_conn()
    evil = "x'); DROP TABLE t; --"
    assert insert_batch(conn, "t", COLS, [(1, evil)]) == {"inserted": 1, "failed": []}
    assert conn.execute("SELECT sku FROM t").fetchone() == (evil,)


def test_skip_result_is_committed_and_visible_to_another_connection(tmp_path):
    path = str(tmp_path / "batch.db")
    conn = make_conn(path)
    result = insert_batch(conn, "t", COLS, [(1, "a"), (2, "a"), (3, "b")])
    assert result["inserted"] == 2
    other = sqlite3.connect(path)
    assert [r[0] for r in other.execute("SELECT id FROM t ORDER BY id")] == [1, 3]
    other.close()
    conn.close()


def test_inside_caller_transaction_does_not_commit_or_end_it():
    conn = make_conn()
    conn.execute("BEGIN")
    result = insert_batch(conn, "t", ["id", "sku"], [(1, "a"), (2, "b")])
    assert result["inserted"] == 2
    assert conn.in_transaction is True
    conn.rollback()
    assert ids(conn) == []


def test_abort_inside_caller_transaction_leaves_transaction_open():
    conn = make_conn()
    conn.execute("BEGIN")
    conn.execute("INSERT INTO t VALUES (9, 'pre')")
    with pytest.raises(sqlite3.Error):
        insert_batch(conn, "t", ["id", "sku"], [(1, "a"), (2, "pre")], on_error="abort")
    assert conn.in_transaction is True
    assert ids(conn) == [9]
    conn.commit()
    assert ids(conn) == [9]


def test_rows_are_committed_and_visible_to_another_connection(tmp_path):
    path = str(tmp_path / "batch.sqlite")
    conn = make_conn(path)
    insert_batch(conn, "t", ["id", "sku"], [(1, "a"), (2, "b")])
    other = sqlite3.connect(path)
    assert other.execute("SELECT COUNT(*) FROM t").fetchone()[0] == 2
    other.close()
