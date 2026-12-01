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


def test_invalid_identifiers_and_missing_table():
    conn = source()
    with pytest.raises(ValueError):
        export_table(conn, "t; DROP TABLE t")
    with pytest.raises(ValueError):
        export_table(conn, "missing")
    with pytest.raises(ValueError):
        import_table(conn, "bad name", DATA)


def test_empty_rows_and_empty_table_export():
    dest = sqlite3.connect(":memory:")
    assert import_table(dest, "e", {"columns": [("x", "TEXT")], "rows": []}) == 0
    assert export_table(dest, "e") == {"columns": [("x", "TEXT")], "rows": []}


def test_column_mismatch_and_bad_row_length_write_nothing():
    conn = source()
    with pytest.raises(ValueError):
        import_table(conn, "t", {"columns": [("id", "INTEGER"), ("other", "TEXT")], "rows": [[1, "x"]]})
    with pytest.raises(ValueError):
        import_table(conn, "t", {"columns": DATA["columns"], "rows": [[1, "a"], [2]]})
    assert export_table(conn, "t")["rows"] == [[1, "a"], [2, "b"]]


def test_created_table_has_declared_types():
    dest = sqlite3.connect(":memory:")
    import_table(dest, "typed", {"columns": [("n", "REAL"), ("s", "TEXT")], "rows": [[1.5, "x"]]})
    assert export_table(dest, "typed")["columns"] == [("n", "REAL"), ("s", "TEXT")]


def test_null_values_round_trip():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE n (a INTEGER, b TEXT)")
    conn.execute("INSERT INTO n VALUES (NULL, NULL)")
    conn.commit()
    dest = sqlite3.connect(":memory:")
    round_trip(conn, dest, "n")
    assert export_table(dest, "n")["rows"] == [[None, None]]


def test_invalid_types_and_non_str_column_names_raise_value_error():
    class Named:
        def __str__(self):
            return "ok"

    dest = sqlite3.connect(":memory:")
    for columns in ([("a", "TEXT; DROP TABLE t")], [("a", 'TEXT "x"')], [("a", None)], [(Named(), "TEXT")], [(5, "TEXT")]):
        with pytest.raises(ValueError):
            import_table(dest, "bad", {"columns": columns, "rows": []})
    assert dest.execute("SELECT name FROM sqlite_master WHERE name = 'bad'").fetchone() is None
