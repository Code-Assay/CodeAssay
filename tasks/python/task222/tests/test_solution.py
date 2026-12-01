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
