import sqlite3

import pytest

from src.solution import describe_schema, diff_schema, to_markdown


def users_db(extra=""):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT UNIQUE)")
    if extra:
        conn.execute(extra)
    conn.commit()
    return conn


def test_worked_example():
    schema = describe_schema(users_db())
    assert list(schema) == ["users"]
    assert schema["users"]["columns"] == [("id", "INTEGER", False, None, 1), ("email", "TEXT", False, None, 0)]
    assert len(schema["users"]["indexes"]) == 1
    name, unique, cols = schema["users"]["indexes"][0]
    assert unique is True and cols == ["email"]
    assert schema["users"]["foreign_keys"] == []


def test_empty_database_and_internal_tables_hidden():
    conn = sqlite3.connect(":memory:")
    assert describe_schema(conn) == {}
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY AUTOINCREMENT)")
    conn.execute("INSERT INTO t DEFAULT VALUES")
    assert list(describe_schema(conn)) == ["t"]


def test_diff_added_removed_and_changed():
    a = users_db("CREATE TABLE gone (x INTEGER)")
    b = users_db("CREATE TABLE fresh (y INTEGER)")
    b.execute("ALTER TABLE users ADD COLUMN name TEXT")
    b.commit()
    assert diff_schema(a, b) == {"added_tables": ["fresh"], "removed_tables": ["gone"], "changed_tables": ["users"]}
    assert diff_schema(a, a) == {"added_tables": [], "removed_tables": [], "changed_tables": []}


def test_to_markdown_empty_schema():
    assert to_markdown({}) == ""


def test_composite_primary_key_reports_positions():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE p (a INTEGER, b INTEGER, c TEXT, PRIMARY KEY (b, a))")
    cols = describe_schema(conn)["p"]["columns"]
    assert [(c[0], c[4]) for c in cols] == [("a", 2), ("b", 1), ("c", 0)]


def test_unique_flag_false_for_plain_index():
    conn = users_db("CREATE TABLE t (v TEXT)")
    conn.execute("CREATE INDEX t_v ON t (v)")
    assert describe_schema(conn)["t"]["indexes"] == [("t_v", False, ["v"])]


def test_table_named_sqlitex_is_a_user_table():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE sqliteX (id INTEGER)")
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY AUTOINCREMENT)")
    conn.execute("INSERT INTO t DEFAULT VALUES")
    assert list(describe_schema(conn)) == ["sqliteX", "t"]
