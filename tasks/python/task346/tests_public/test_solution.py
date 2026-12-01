import sqlite3

import pytest

from src.solution import export_table, import_table, round_trip


def source():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (id INTEGER, name TEXT)")
    conn.executemany("INSERT INTO t VALUES (?, ?)", [(1, "a"), (2, "b")])
    conn.commit()
    return conn


DATA = {"columns": [("id", "INTEGER"), ("name", "TEXT")], "rows": [[1, "a"], [2, "b"]]}


def test_round_trip_replaces_existing_rows():
    dest = sqlite3.connect(":memory:")
    dest.execute("CREATE TABLE t (id INTEGER, name TEXT)")
    dest.execute("INSERT INTO t VALUES (9, 'old')")
    dest.commit()
    assert round_trip(source(), dest, "t") == 2
    assert export_table(dest, "t")["rows"] == [[1, "a"], [2, "b"]]


def test_append_mode_keeps_existing_rows_and_preserves_order():
    conn = source()
    assert import_table(conn, "t", {"columns": DATA["columns"], "rows": [[3, "c"]]}) == 1
    assert export_table(conn, "t")["rows"] == [[1, "a"], [2, "b"], [3, "c"]]


def test_fail_mode_and_unknown_mode():
    conn = source()
    with pytest.raises(ValueError):
        import_table(conn, "t", DATA, mode="fail")
    with pytest.raises(ValueError):
        import_table(conn, "t", DATA, mode="upsert")
    fresh = sqlite3.connect(":memory:")
    fresh.execute("CREATE TABLE t (id INTEGER, name TEXT)")
    assert import_table(fresh, "t", DATA, mode="fail") == 2


def test_failing_insert_leaves_nothing_written(tmp_path):
    conn = sqlite3.connect(str(tmp_path / "d.db"))
    conn.execute("CREATE TABLE u (id INTEGER PRIMARY KEY, name TEXT)")
    conn.commit()
    with pytest.raises(sqlite3.Error):
        import_table(conn, "u", {"columns": [("id", "INTEGER"), ("name", "TEXT")], "rows": [[1, "a"], [1, "dup"]]})
    other = sqlite3.connect(str(tmp_path / "d.db"))
    assert other.execute("SELECT COUNT(*) FROM u").fetchone()[0] == 0


def test_replace_mode_on_empty_data_clears_table():
    conn = source()
    assert import_table(conn, "t", {"columns": DATA["columns"], "rows": []}, mode="replace") == 0
    assert export_table(conn, "t")["rows"] == []


def test_parameterized_and_multiword_types_round_trip():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE w (a VARCHAR(20), b DOUBLE PRECISION, c DECIMAL(10, 2), d)")
    conn.execute("INSERT INTO w VALUES ('x', 1.5, 2.5, 3)")
    conn.commit()
    dest = sqlite3.connect(":memory:")
    assert round_trip(conn, dest, "w") == 1
    assert export_table(dest, "w") == export_table(conn, "w")
    assert export_table(dest, "w")["columns"] == [("a", "VARCHAR(20)"), ("b", "DOUBLE PRECISION"),
                                                   ("c", "DECIMAL(10, 2)"), ("d", "")]


def test_import_inside_a_caller_transaction_keeps_earlier_work_on_failure():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (a INTEGER)")
    conn.commit()
    conn.execute("INSERT INTO t VALUES (7)")
    assert conn.in_transaction
    with pytest.raises(ValueError):
        import_table(conn, "t", {"columns": [["b", "INTEGER"]], "rows": [[1]]})
    assert conn.in_transaction
    assert conn.execute("SELECT a FROM t").fetchall() == [(7,)]
    assert import_table(conn, "t", {"columns": [["a", "INTEGER"]], "rows": [[8]]}) == 1
    assert conn.in_transaction
    conn.commit()
    assert conn.execute("SELECT a FROM t ORDER BY a").fetchall() == [(7,), (8,)]
