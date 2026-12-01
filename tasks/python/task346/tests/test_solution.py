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


def test_worked_example():
    conn = source()
    assert export_table(conn, "t") == DATA
    dest = sqlite3.connect(":memory:")
    assert import_table(dest, "t", DATA) == 2
    assert export_table(dest, "t") == DATA


def test_round_trip_replaces_existing_rows():
    dest = sqlite3.connect(":memory:")
    dest.execute("CREATE TABLE t (id INTEGER, name TEXT)")
    dest.execute("INSERT INTO t VALUES (9, 'old')")
    dest.commit()
    assert round_trip(source(), dest, "t") == 2
    assert export_table(dest, "t")["rows"] == [[1, "a"], [2, "b"]]


def test_invalid_identifiers_and_missing_table():
    conn = source()
    with pytest.raises(ValueError):
        export_table(conn, "t; DROP TABLE t")
    with pytest.raises(ValueError):
        export_table(conn, "missing")
    with pytest.raises(ValueError):
        import_table(conn, "bad name", DATA)


def test_append_mode_keeps_existing_rows_and_preserves_order():
    conn = source()
    assert import_table(conn, "t", {"columns": DATA["columns"], "rows": [[3, "c"]]}) == 1
    assert export_table(conn, "t")["rows"] == [[1, "a"], [2, "b"], [3, "c"]]


def test_empty_rows_and_empty_table_export():
    dest = sqlite3.connect(":memory:")
    assert import_table(dest, "e", {"columns": [("x", "TEXT")], "rows": []}) == 0
    assert export_table(dest, "e") == {"columns": [("x", "TEXT")], "rows": []}


def test_fail_mode_and_unknown_mode():
    conn = source()
    with pytest.raises(ValueError):
        import_table(conn, "t", DATA, mode="fail")
    with pytest.raises(ValueError):
        import_table(conn, "t", DATA, mode="upsert")
    fresh = sqlite3.connect(":memory:")
    fresh.execute("CREATE TABLE t (id INTEGER, name TEXT)")
    assert import_table(fresh, "t", DATA, mode="fail") == 2


def test_column_mismatch_and_bad_row_length_write_nothing():
    conn = source()
    with pytest.raises(ValueError):
        import_table(conn, "t", {"columns": [("id", "INTEGER"), ("other", "TEXT")], "rows": [[1, "x"]]})
    with pytest.raises(ValueError):
        import_table(conn, "t", {"columns": DATA["columns"], "rows": [[1, "a"], [2]]})
    assert export_table(conn, "t")["rows"] == [[1, "a"], [2, "b"]]


def test_failing_insert_leaves_nothing_written(tmp_path):
    conn = sqlite3.connect(str(tmp_path / "d.db"))
    conn.execute("CREATE TABLE u (id INTEGER PRIMARY KEY, name TEXT)")
    conn.commit()
    with pytest.raises(sqlite3.Error):
        import_table(conn, "u", {"columns": [("id", "INTEGER"), ("name", "TEXT")], "rows": [[1, "a"], [1, "dup"]]})
    other = sqlite3.connect(str(tmp_path / "d.db"))
    assert other.execute("SELECT COUNT(*) FROM u").fetchone()[0] == 0


def test_created_table_has_declared_types():
    dest = sqlite3.connect(":memory:")
    import_table(dest, "typed", {"columns": [("n", "REAL"), ("s", "TEXT")], "rows": [[1.5, "x"]]})
    assert export_table(dest, "typed")["columns"] == [("n", "REAL"), ("s", "TEXT")]


def test_replace_mode_on_empty_data_clears_table():
    conn = source()
    assert import_table(conn, "t", {"columns": DATA["columns"], "rows": []}, mode="replace") == 0
    assert export_table(conn, "t")["rows"] == []


def test_null_values_round_trip():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE n (a INTEGER, b TEXT)")
    conn.execute("INSERT INTO n VALUES (NULL, NULL)")
    conn.commit()
    dest = sqlite3.connect(":memory:")
    round_trip(conn, dest, "n")
    assert export_table(dest, "n")["rows"] == [[None, None]]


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


def test_invalid_types_and_non_str_column_names_raise_value_error():
    class Named:
        def __str__(self):
            return "ok"

    dest = sqlite3.connect(":memory:")
    for columns in ([("a", "TEXT; DROP TABLE t")], [("a", 'TEXT "x"')], [("a", None)], [(Named(), "TEXT")], [(5, "TEXT")]):
        with pytest.raises(ValueError):
            import_table(dest, "bad", {"columns": columns, "rows": []})
    assert dest.execute("SELECT name FROM sqlite_master WHERE name = 'bad'").fetchone() is None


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
