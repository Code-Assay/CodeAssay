# task222: Keyset Pagination

## Description

fetch_page(conn: sqlite3.Connection, table: str, order_col: str, page_size: int, after: tuple | None = None) -> tuple[list[dict], tuple | None] reads one page of rows from an existing sqlite3 table using keyset pagination. Rows are returned as dicts mapping each column name of the table to its value, ordered by order_col ascending and then by rowid ascending. When after is None the page starts at the first row. When after is a pair (order_col_value, rowid) the page contains only rows whose key is strictly greater than that pair, meaning rows where order_col is greater than order_col_value, or order_col equals order_col_value and rowid is greater than rowid; the row identified by after itself is never returned again. At most page_size rows are returned. The second element of the result, next_cursor, is the pair (order_col value, rowid) of the last returned row when exactly page_size rows were returned, and None when fewer than page_size rows were returned (including zero rows). Walking pages by passing each next_cursor as after visits every row exactly once, with no repeats and no skips, even when many rows share the same order_col value. table and order_col must match ^[A-Za-z_][A-Za-z0-9_]*$ and must exist in the database (the table in sqlite_master and the column in PRAGMA table_info of the table), otherwise the function raises ValueError. page_size must be an int that is not a bool, and a page_size that is a bool, not an int, or less than 1 raises ValueError. A NULL in order_col sorts before every non-NULL value, as sqlite orders it, and a cursor whose order_col value is None continues after that NULL row, so the walk still visits every row exactly once when the column holds NULL values. The values inside after and page_size are passed as bound parameters, never formatted into the SQL text. Example: table t(id INTEGER PRIMARY KEY, grp TEXT) holds (1, 'a'), (2, 'b'), (3, 'a'), (4, 'b'), (5, 'a'). fetch_page(conn, 't', 'grp', 2) returns ([{'id': 1, 'grp': 'a'}, {'id': 3, 'grp': 'a'}], ('a', 3)); fetch_page(conn, 't', 'grp', 2, after=('a', 3)) returns ([{'id': 5, 'grp': 'a'}, {'id': 2, 'grp': 'b'}], ('b', 2)); fetch_page(conn, 't', 'grp', 2, after=('b', 2)) returns ([{'id': 4, 'grp': 'b'}], None).

## Reference solution (src/solution.py)

```python
import re
import sqlite3

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _ident(name):
    if not isinstance(name, str) or not _IDENT_RE.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def _columns(conn, table):
    exists = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)
    ).fetchone()
    if exists is None:
        raise ValueError(f"unknown table: {table!r}")
    return [row[1] for row in conn.execute(f"PRAGMA table_info({_ident(table)})")]


def fetch_page(conn, table, order_col, page_size, after=None):
    table_sql = _ident(table)
    col_sql = _ident(order_col)
    columns = _columns(conn, table)
    if order_col not in columns:
        raise ValueError(f"unknown column: {order_col!r}")
    if isinstance(page_size, bool) or not isinstance(page_size, int) or page_size < 1:
        raise ValueError("page_size must be at least 1")

    select_cols = ", ".join(_ident(c) for c in columns)
    sql = f"SELECT rowid, {select_cols} FROM {table_sql}"
    params = []
    if after is not None:
        after_value, after_rowid = after
        if after_value is None:
            # NULL sorts first: continue past the NULL row, then every non-NULL row.
            sql += f" WHERE ({col_sql} IS NULL AND rowid > ?) OR {col_sql} IS NOT NULL"
            params.append(after_rowid)
        else:
            sql += f" WHERE {col_sql} > ? OR ({col_sql} = ? AND rowid > ?)"
            params.extend([after_value, after_value, after_rowid])
    sql += f" ORDER BY {col_sql} ASC, rowid ASC LIMIT ?"
    params.append(page_size)

    fetched = conn.execute(sql, params).fetchall()
    rows = [dict(zip(columns, r[1:])) for r in fetched]
    if len(fetched) < page_size:
        return rows, None
    last = fetched[-1]
    return rows, (last[1 + columns.index(order_col)], last[0])
```

## Full test suite (tests/test_solution.py)

```python
import sqlite3

import pytest

from src.solution import fetch_page


def make_conn(rows=((1, "a"), (2, "b"), (3, "a"), (4, "b"), (5, "a"))):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, grp TEXT)")
    conn.executemany("INSERT INTO t (id, grp) VALUES (?, ?)", list(rows))
    conn.commit()
    return conn


def test_worked_example():
    conn = make_conn()
    assert fetch_page(conn, "t", "grp", 2) == (
        [{"id": 1, "grp": "a"}, {"id": 3, "grp": "a"}],
        ("a", 3),
    )
    assert fetch_page(conn, "t", "grp", 2, after=("a", 3)) == (
        [{"id": 5, "grp": "a"}, {"id": 2, "grp": "b"}],
        ("b", 2),
    )
    assert fetch_page(conn, "t", "grp", 2, after=("b", 2)) == (
        [{"id": 4, "grp": "b"}],
        None,
    )


def test_first_page_orders_by_column_then_rowid():
    conn = make_conn()
    rows, cursor = fetch_page(conn, "t", "grp", 3)
    assert [r["id"] for r in rows] == [1, 3, 5]
    assert cursor == ("a", 5)


def test_empty_table_returns_no_rows_and_no_cursor():
    conn = make_conn(rows=())
    assert fetch_page(conn, "t", "grp", 5) == ([], None)


def test_walk_visits_every_row_once_with_duplicates():
    conn = make_conn(rows=[(i, "x" if i % 3 else "y") for i in range(1, 21)])
    seen = []
    cursor = None
    for _ in range(50):
        rows, cursor = fetch_page(conn, "t", "grp", 3, after=cursor)
        seen.extend(r["id"] for r in rows)
        if cursor is None:
            break
    assert sorted(seen) == list(range(1, 21))
    assert len(seen) == 20


def test_page_size_below_one_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        fetch_page(conn, "t", "grp", 0)
    with pytest.raises(ValueError):
        fetch_page(conn, "t", "grp", -1)


def test_injection_in_table_name_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        fetch_page(conn, "t; DROP TABLE t", "grp", 2)
    with pytest.raises(ValueError):
        fetch_page(conn, "t", "grp; DROP TABLE t", 2)
    assert conn.execute("SELECT COUNT(*) FROM t").fetchone()[0] == 5


def test_single_row_table():
    conn = make_conn(rows=[(7, "z")])
    assert fetch_page(conn, "t", "grp", 1) == ([{"id": 7, "grp": "z"}], ("z", 7))
    assert fetch_page(conn, "t", "grp", 1, after=("z", 7)) == ([], None)
    assert fetch_page(conn, "t", "grp", 2) == ([{"id": 7, "grp": "z"}], None)


def test_exact_page_size_gives_cursor_then_empty_page():
    conn = make_conn()
    rows, cursor = fetch_page(conn, "t", "id", 5)
    assert [r["id"] for r in rows] == [1, 2, 3, 4, 5]
    assert cursor == (5, 5)
    assert fetch_page(conn, "t", "id", 5, after=cursor) == ([], None)


def test_missing_table_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        fetch_page(conn, "nope", "grp", 2)


def test_missing_column_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        fetch_page(conn, "t", "missing", 2)


def test_after_excludes_the_cursor_row_itself():
    conn = make_conn()
    rows, cursor = fetch_page(conn, "t", "grp", 10, after=("a", 1))
    assert [r["id"] for r in rows] == [3, 5, 2, 4]
    assert cursor is None


def test_numeric_order_column_with_ties_and_page_size_one():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE s (id INTEGER PRIMARY KEY, score INTEGER)")
    conn.executemany("INSERT INTO s VALUES (?, ?)", [(1, 5), (2, 3), (3, 5), (4, 3)])
    ids = []
    cursor = None
    while True:
        rows, cursor = fetch_page(conn, "s", "score", 1, after=cursor)
        ids.extend(r["id"] for r in rows)
        if cursor is None:
            break
    assert ids == [2, 4, 1, 3]


def test_cursor_uses_rowid_when_first_column_is_not_the_key():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (name TEXT, grp TEXT)")
    conn.executemany("INSERT INTO t VALUES (?, ?)", [("x", "a"), ("y", "a"), ("z", "a")])
    seen, cursor = [], None
    for _ in range(4):
        rows, cursor = fetch_page(conn, "t", "grp", 1, after=cursor)
        seen.extend(r["name"] for r in rows)
        if cursor is None:
            break
    assert seen == ["x", "y", "z"]


def test_bool_page_size_and_non_str_table_raise_value_error():
    conn = make_conn()
    with pytest.raises(ValueError):
        fetch_page(conn, "t", "grp", True)
    with pytest.raises(ValueError):
        fetch_page(conn, 123, "grp", 2)


def test_null_order_values_are_walked_first_without_skips():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, grp TEXT)")
    conn.executemany("INSERT INTO t VALUES (?, ?)", [(1, None), (2, "a"), (3, None), (4, "b"), (5, None)])
    seen, cursor = [], None
    for _ in range(10):
        rows, cursor = fetch_page(conn, "t", "grp", 1, after=cursor)
        seen.extend(r["id"] for r in rows)
        if cursor is None:
            break
    assert seen == [1, 3, 5, 2, 4]
    assert fetch_page(conn, "t", "grp", 2, after=(None, 1)) == (
        [{"id": 3, "grp": None}, {"id": 5, "grp": None}],
        (None, 5),
    )
```
