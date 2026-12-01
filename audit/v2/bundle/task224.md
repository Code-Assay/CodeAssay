# task224: Optimistic Concurrency Update

## Description

update_with_version(conn: sqlite3.Connection, table: str, row_id: int, changes: dict, expected_version: int) -> int performs an optimistic concurrency update on an existing sqlite3 table that has an integer primary key column named id and an integer column named version. It runs a single UPDATE that sets every column named in changes to its value and sets version to version + 1, restricted to the row WHERE id = row_id AND version = expected_version, commits, and returns the new version, which is expected_version + 1. All values, row_id, and expected_version are bound parameters. Before any write: the table name and every key of changes must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the function raises ValueError; an empty changes dict raises ValueError; changes containing the key 'id' or the key 'version' raises ValueError. When the UPDATE matches no row the function checks whether a row with that id exists: if it exists with a different version the function raises StaleVersionError, a class defined in the module as a subclass of RuntimeError; if no row has that id the function raises KeyError. In every error case the table is left unchanged, and changes the caller made earlier in a still open transaction on conn are kept rather than rolled back (the function undoes only its own statement, for example with a SAVEPOINT). Example: table docs(id INTEGER PRIMARY KEY, title TEXT, version INTEGER) holds (1, 'draft', 3); update_with_version(conn, 'docs', 1, {'title': 'final'}, 3) returns 4 and the row becomes (1, 'final', 4); calling update_with_version(conn, 'docs', 1, {'title': 'again'}, 3) afterwards raises StaleVersionError and the row stays (1, 'final', 4); update_with_version(conn, 'docs', 9, {'title': 'x'}, 1) raises KeyError.

## Reference solution (src/solution.py)

```python
import re
import sqlite3

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class StaleVersionError(RuntimeError):
    """Raised when the row exists but its version differs from the expected one."""


def _ident(name):
    if not isinstance(name, str) or not _IDENT_RE.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def update_with_version(conn, table, row_id, changes, expected_version):
    table_sql = _ident(table)
    if not isinstance(changes, dict) or not changes:
        raise ValueError("changes must be a non-empty dict")
    columns = []
    for name in changes:
        col_sql = _ident(name)
        if name in ("id", "version"):
            raise ValueError(f"column {name!r} cannot be changed")
        columns.append(col_sql)

    assignments = ", ".join(f"{c} = ?" for c in columns)
    sql = (
        f"UPDATE {table_sql} SET {assignments}, version = version + 1 "
        "WHERE id = ? AND version = ?"
    )
    params = list(changes.values()) + [row_id, expected_version]
    # A savepoint undoes only this statement, never the caller's earlier work.
    conn.execute("SAVEPOINT update_with_version")
    cur = conn.execute(sql, params)
    if cur.rowcount == 1:
        conn.execute("RELEASE SAVEPOINT update_with_version")
        conn.commit()
        return expected_version + 1

    conn.execute("ROLLBACK TO SAVEPOINT update_with_version")
    conn.execute("RELEASE SAVEPOINT update_with_version")
    current = conn.execute(
        f"SELECT version FROM {table_sql} WHERE id = ?", (row_id,)
    ).fetchone()
    if current is None:
        raise KeyError(row_id)
    raise StaleVersionError(
        f"row {row_id} has version {current[0]}, expected {expected_version}"
    )
```

## Full test suite (tests/test_solution.py)

```python
import sqlite3

import pytest

from src.solution import StaleVersionError, update_with_version


def make_conn(rows=((1, "draft", 3),)):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE docs (id INTEGER PRIMARY KEY, title TEXT, version INTEGER)")
    conn.executemany("INSERT INTO docs VALUES (?, ?, ?)", list(rows))
    conn.commit()
    return conn


def rows(conn):
    return conn.execute("SELECT id, title, version FROM docs ORDER BY id").fetchall()


def test_worked_example():
    conn = make_conn()
    assert update_with_version(conn, "docs", 1, {"title": "final"}, 3) == 4
    assert rows(conn) == [(1, "final", 4)]
    with pytest.raises(StaleVersionError):
        update_with_version(conn, "docs", 1, {"title": "again"}, 3)
    assert rows(conn) == [(1, "final", 4)]
    with pytest.raises(KeyError):
        update_with_version(conn, "docs", 9, {"title": "x"}, 1)


def test_two_columns_updated_together():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE docs (id INTEGER PRIMARY KEY, title TEXT, body TEXT, version INTEGER)")
    conn.execute("INSERT INTO docs VALUES (5, 'a', 'b', 10)")
    conn.commit()
    assert update_with_version(conn, "docs", 5, {"title": "c", "body": "d"}, 10) == 11
    assert conn.execute("SELECT title, body, version FROM docs").fetchone() == ("c", "d", 11)


def test_version_zero_row_becomes_one():
    conn = make_conn(rows=((2, "new", 0),))
    assert update_with_version(conn, "docs", 2, {"title": "v1"}, 0) == 1
    assert rows(conn) == [(2, "v1", 1)]


def test_stale_version_is_runtime_error_and_leaves_row_unchanged():
    conn = make_conn()
    with pytest.raises(RuntimeError):
        update_with_version(conn, "docs", 1, {"title": "x"}, 2)
    with pytest.raises(StaleVersionError):
        update_with_version(conn, "docs", 1, {"title": "x"}, 4)
    assert rows(conn) == [(1, "draft", 3)]


def test_missing_id_raises_key_error_not_stale():
    conn = make_conn()
    with pytest.raises(KeyError):
        update_with_version(conn, "docs", 7, {"title": "x"}, 3)
    assert rows(conn) == [(1, "draft", 3)]


def test_empty_changes_raises_and_writes_nothing():
    conn = make_conn()
    with pytest.raises(ValueError):
        update_with_version(conn, "docs", 1, {}, 3)
    assert rows(conn) == [(1, "draft", 3)]


def test_id_in_changes_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        update_with_version(conn, "docs", 1, {"id": 2, "title": "x"}, 3)
    assert rows(conn) == [(1, "draft", 3)]


def test_version_in_changes_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        update_with_version(conn, "docs", 1, {"version": 99}, 3)
    assert rows(conn) == [(1, "draft", 3)]


def test_injection_in_table_name_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        update_with_version(conn, "docs; DROP TABLE docs", 1, {"title": "x"}, 3)
    assert rows(conn) == [(1, "draft", 3)]


def test_injection_in_column_name_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        update_with_version(conn, "docs", 1, {"title = 'x', version = 0 --": "y"}, 3)
    assert rows(conn) == [(1, "draft", 3)]


def test_values_are_bound_not_interpreted():
    conn = make_conn()
    evil = "x'; DROP TABLE docs; --"
    assert update_with_version(conn, "docs", 1, {"title": evil}, 3) == 4
    assert rows(conn) == [(1, evil, 4)]


def test_sequential_updates_increment_each_time():
    conn = make_conn()
    v = 3
    for i in range(4):
        v = update_with_version(conn, "docs", 1, {"title": f"t{i}"}, v)
    assert v == 7
    assert rows(conn) == [(1, "t3", 7)]


def test_error_keeps_callers_uncommitted_changes():
    conn = make_conn()
    conn.execute("INSERT INTO docs VALUES (2, 'pending', 1)")
    assert conn.in_transaction
    with pytest.raises(StaleVersionError):
        update_with_version(conn, "docs", 1, {"title": "x"}, 99)
    with pytest.raises(KeyError):
        update_with_version(conn, "docs", 8, {"title": "x"}, 1)
    assert rows(conn) == [(1, "draft", 3), (2, "pending", 1)]
    conn.commit()
    assert rows(conn) == [(1, "draft", 3), (2, "pending", 1)]
```
