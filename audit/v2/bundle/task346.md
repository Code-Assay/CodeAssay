# task346: Table Data Exporter and Importer

## Description

Implement export_table(conn, table: str) -> dict, import_table(conn, table: str, data: dict, mode: str = 'append') -> int, and round_trip(source_conn, dest_conn, table: str) -> int. Identifiers are validated against ^[A-Za-z_][A-Za-z0-9_]*$ (ValueError otherwise) and rendered inside double quotes. export_table returns {'columns': list of (name, declared type) from PRAGMA table_info in column order, 'rows': list of lists in rowid order}; a table that does not exist raises ValueError. import_table takes a dict with the same shape: when the table does not exist it is created with the given columns and types; column names must be str and are validated like other identifiers; a declared type must be a str that is empty or starts with a letter or underscore, continues with letters, digits, underscores, and spaces, and may end with one or two integers in parentheses, and it is rendered as given (ValueError before any write otherwise); when it exists, its column names must equal the data's names in order (ValueError otherwise); every row must have exactly one value per column (ValueError before any write); mode 'append' inserts the rows, 'replace' deletes existing rows first, 'fail' raises ValueError when the table already holds at least one row; any other mode raises ValueError; the whole call runs in one transaction so that a failing insert leaves nothing written; the return value is the number of rows inserted. round_trip exports from source_conn and imports into dest_conn with mode 'replace', returning the row count. Example: a source table t(id INTEGER, name TEXT) with two rows exports to {'columns': [('id', 'INTEGER'), ('name', 'TEXT')], 'rows': [[1, 'a'], [2, 'b']]}, and importing that into an empty connection yields an equal export.

## Reference solution (src/solution.py)

```python
import re
import sqlite3

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_TYPE = re.compile(r"([A-Za-z_][A-Za-z0-9_ ]*(\(\s*[+-]?\d+\s*(,\s*[+-]?\d+\s*)?\))?)?")


def _q(name) -> str:
    if not isinstance(name, str) or not _IDENT.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def _columns(conn, table: str) -> list:
    return [(row[1], row[2]) for row in conn.execute(f"PRAGMA table_info({_q(table)})")]


def export_table(conn, table: str) -> dict:
    columns = _columns(conn, table)
    if not columns:
        raise ValueError(f"table {table!r} does not exist")
    select = ", ".join(_q(name) for name, _ in columns)
    rows = [list(r) for r in conn.execute(f"SELECT {select} FROM {_q(table)} ORDER BY rowid")]
    return {"columns": columns, "rows": rows}


def import_table(conn, table: str, data: dict, mode: str = "append") -> int:
    if mode not in ("append", "replace", "fail"):
        raise ValueError(f"unknown mode {mode!r}")
    columns = [(n, t) for n, t in data["columns"]]
    if not columns:
        raise ValueError("at least one column is required")
    for n, t in columns:
        _q(n)
        if not isinstance(t, str) or not _TYPE.fullmatch(t):
            raise ValueError(f"invalid declared type: {t!r}")
    rows = data["rows"]
    for row in rows:
        if len(row) != len(columns):
            raise ValueError("row length does not match the column count")
    qualified = _q(table)
    col_defs = ", ".join(f"{_q(n)} {t}" if t else _q(n) for n, t in columns)
    existing = _columns(conn, table)
    try:
        conn.execute("BEGIN")
        if not existing:
            conn.execute(f"CREATE TABLE {qualified} ({col_defs})")
        elif [n for n, _ in existing] != [n for n, _ in columns]:
            raise ValueError("existing table columns differ from the data")
        elif mode == "fail" and conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
            raise ValueError("table already holds rows")
        elif mode == "replace":
            conn.execute(f"DELETE FROM {qualified}")
        placeholders = ", ".join("?" for _ in columns)
        names = ", ".join(_q(n) for n, _ in columns)
        conn.executemany(f"INSERT INTO {qualified} ({names}) VALUES ({placeholders})", [tuple(r) for r in rows])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return len(rows)


def round_trip(source_conn, dest_conn, table: str) -> int:
    return import_table(dest_conn, table, export_table(source_conn, table), mode="replace")
```

## Full test suite (tests/test_solution.py)

```python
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
```
