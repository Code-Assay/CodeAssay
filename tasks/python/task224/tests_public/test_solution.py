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


def test_two_columns_updated_together():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE docs (id INTEGER PRIMARY KEY, title TEXT, body TEXT, version INTEGER)")
    conn.execute("INSERT INTO docs VALUES (5, 'a', 'b', 10)")
    conn.commit()
    assert update_with_version(conn, "docs", 5, {"title": "c", "body": "d"}, 10) == 11
    assert conn.execute("SELECT title, body, version FROM docs").fetchone() == ("c", "d", 11)


def test_stale_version_is_runtime_error_and_leaves_row_unchanged():
    conn = make_conn()
    with pytest.raises(RuntimeError):
        update_with_version(conn, "docs", 1, {"title": "x"}, 2)
    with pytest.raises(StaleVersionError):
        update_with_version(conn, "docs", 1, {"title": "x"}, 4)
    assert rows(conn) == [(1, "draft", 3)]


def test_empty_changes_raises_and_writes_nothing():
    conn = make_conn()
    with pytest.raises(ValueError):
        update_with_version(conn, "docs", 1, {}, 3)
    assert rows(conn) == [(1, "draft", 3)]


def test_version_in_changes_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        update_with_version(conn, "docs", 1, {"version": 99}, 3)
    assert rows(conn) == [(1, "draft", 3)]


def test_injection_in_column_name_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        update_with_version(conn, "docs", 1, {"title = 'x', version = 0 --": "y"}, 3)
    assert rows(conn) == [(1, "draft", 3)]


def test_sequential_updates_increment_each_time():
    conn = make_conn()
    v = 3
    for i in range(4):
        v = update_with_version(conn, "docs", 1, {"title": f"t{i}"}, v)
    assert v == 7
    assert rows(conn) == [(1, "t3", 7)]


def test_sql_error_leaves_no_open_transaction_and_caller_transaction_is_kept():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE docs (id INTEGER PRIMARY KEY, body TEXT, version INTEGER NOT NULL)")
    conn.execute("INSERT INTO docs VALUES (1, 'x', 3)")
    conn.commit()
    with pytest.raises(sqlite3.OperationalError):
        update_with_version(conn, "docs", 1, {"nope": "f"}, 3)
    assert not conn.in_transaction
    conn.execute("INSERT INTO docs VALUES (9, 'nine', 1)")
    assert update_with_version(conn, "docs", 1, {"body": "y"}, 3) == 4
    assert conn.in_transaction
    conn.commit()
    assert conn.execute("SELECT body FROM docs WHERE id IN (1, 9) ORDER BY id").fetchall() == [("y",), ("nine",)]
