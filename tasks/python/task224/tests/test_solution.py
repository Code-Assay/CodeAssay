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


def test_errors_inside_a_caller_transaction_keep_it_open():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE docs (id INTEGER PRIMARY KEY, body TEXT, version INTEGER NOT NULL)")
    conn.execute("INSERT INTO docs VALUES (1, 'x', 3)")
    conn.commit()
    conn.execute("INSERT INTO docs VALUES (2, 'y', 1)")
    with pytest.raises(sqlite3.OperationalError):
        update_with_version(conn, "docs", 1, {"nope": "f"}, 3)
    assert conn.in_transaction
    with pytest.raises(StaleVersionError):
        update_with_version(conn, "docs", 1, {"body": "z"}, 2)
    assert conn.in_transaction
    conn.commit()
    assert conn.execute("SELECT COUNT(*) FROM docs").fetchone() == (2,)
