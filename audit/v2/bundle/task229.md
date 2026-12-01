# task229: Batch Insert with Savepoints

## Description

insert_batch(conn: sqlite3.Connection, table: str, columns: list[str], rows: list[tuple], on_error: str = 'skip') -> dict inserts rows into an existing sqlite3 table and returns {'inserted': <number of rows written>, 'failed': <list of (index, message) pairs>} where index is the 0-based position of the row in rows and message is str() of the sqlite3 error that rejected it. Before any write: table and every name in columns must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the function raises ValueError; an empty columns list raises ValueError; on_error other than 'skip' or 'abort' raises ValueError; any row whose length differs from len(columns) raises ValueError, so a bad arity anywhere in rows means nothing is inserted. The whole call runs inside one transaction, and each row is inserted inside its own SAVEPOINT with all values bound as parameters. When a row fails with a sqlite3.Error (for example a UNIQUE or NOT NULL violation) the savepoint is rolled back so that row alone is discarded; with on_error='skip' the function records (index, message) and continues with the next row, then commits at the end; with on_error='abort' the function rolls back the whole batch so that no row from this call remains in the table and re-raises the sqlite3 error. When the connection already has a transaction open when insert_batch is called, the function works inside that transaction through savepoints, leaves it open, and does not commit; in abort mode it then rolls back only the rows of this call. An empty rows list returns {'inserted': 0, 'failed': []}. Example: table t(id INTEGER PRIMARY KEY, sku TEXT UNIQUE) is empty; insert_batch(conn, 't', ['id', 'sku'], [(1, 'a'), (2, 'b'), (3, 'a'), (4, 'c')]) returns {'inserted': 3, 'failed': [(2, 'UNIQUE constraint failed: t.sku')]} and the table then holds ids 1, 2, and 4; the same call on a fresh empty table with on_error='abort' raises sqlite3.IntegrityError and leaves the table empty.

## Reference solution (src/solution.py)

```python
import re
import sqlite3

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _ident(name):
    if not isinstance(name, str) or not _IDENT_RE.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def insert_batch(conn, table, columns, rows, on_error="skip"):
    table_sql = _ident(table)
    if not columns:
        raise ValueError("columns must not be empty")
    column_sql = ", ".join(_ident(c) for c in columns)
    if on_error not in ("skip", "abort"):
        raise ValueError(f"unknown on_error mode: {on_error!r}")
    rows = [tuple(r) for r in rows]
    for index, row in enumerate(rows):
        if len(row) != len(columns):
            raise ValueError(f"row {index} has {len(row)} values, expected {len(columns)}")

    placeholders = ", ".join("?" for _ in columns)
    sql = f"INSERT INTO {table_sql} ({column_sql}) VALUES ({placeholders})"
    result = {"inserted": 0, "failed": []}

    started = not conn.in_transaction
    if started:
        conn.execute("BEGIN")
    conn.execute("SAVEPOINT batch_outer")
    try:
        for index, row in enumerate(rows):
            conn.execute("SAVEPOINT batch_row")
            try:
                conn.execute(sql, row)
            except sqlite3.Error as exc:
                conn.execute("ROLLBACK TO SAVEPOINT batch_row")
                conn.execute("RELEASE SAVEPOINT batch_row")
                if on_error == "abort":
                    raise
                result["failed"].append((index, str(exc)))
            else:
                conn.execute("RELEASE SAVEPOINT batch_row")
                result["inserted"] += 1
    except sqlite3.Error:
        conn.execute("ROLLBACK TO SAVEPOINT batch_outer")
        conn.execute("RELEASE SAVEPOINT batch_outer")
        if started:
            conn.commit()
        raise
    conn.execute("RELEASE SAVEPOINT batch_outer")
    if started:
        conn.commit()
    return result
```

## Full test suite (tests/test_solution.py)

```python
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
```
