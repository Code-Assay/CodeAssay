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


def test_not_null_and_default_and_explicit_index():
    conn = users_db("CREATE TABLE items (id INTEGER PRIMARY KEY, qty INTEGER NOT NULL DEFAULT 0, note TEXT DEFAULT 'x')")
    conn.execute("CREATE INDEX items_qty ON items (qty, id)")
    schema = describe_schema(conn)
    assert schema["items"]["columns"][1] == ("qty", "INTEGER", True, "0", 0)
    assert schema["items"]["columns"][2] == ("note", "TEXT", False, "'x'", 0)
    assert schema["items"]["indexes"] == [("items_qty", False, ["qty", "id"])]


def test_foreign_keys_ordered_and_unnamed_reference():
    conn = users_db("CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), owner INTEGER REFERENCES users)")
    fks = describe_schema(conn)["orders"]["foreign_keys"]
    assert fks == [("owner", "users", None), ("user_id", "users", "id")] or fks == [("user_id", "users", "id"), ("owner", "users", None)]
    assert len(fks) == 2


def test_to_markdown_format():
    conn = users_db("CREATE TABLE items (qty INTEGER NOT NULL DEFAULT 0)")
    text = to_markdown(describe_schema(conn))
    assert text == "## items\n- qty INTEGER NOT NULL DEFAULT 0\n\n## users\n- id INTEGER PRIMARY KEY\n- email TEXT"


def test_tables_sorted_by_name():
    conn = sqlite3.connect(":memory:")
    for name in ("zeta", "alpha", "Mid"):
        conn.execute(f"CREATE TABLE {name} (id INTEGER)")
    assert list(describe_schema(conn)) == ["Mid", "alpha", "zeta"]


def test_index_change_counts_as_changed_table():
    a = users_db()
    b = users_db()
    b.execute("CREATE INDEX users_email_idx ON users (email)")
    assert diff_schema(a, b)["changed_tables"] == ["users"]


def test_foreign_keys_ordered_by_id_then_seq():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE a (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE b (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE child (id INTEGER PRIMARY KEY, a_id INTEGER, b_id INTEGER, "
                 "FOREIGN KEY (a_id) REFERENCES a (id), FOREIGN KEY (b_id) REFERENCES b (id))")
    rows = conn.execute("PRAGMA foreign_key_list(child)").fetchall()
    expected = [(r[3], r[2], r[4]) for r in sorted(rows, key=lambda r: (r[0], r[1]))]
    assert describe_schema(conn)["child"]["foreign_keys"] == expected
    assert sorted(expected) == [("a_id", "a", "id"), ("b_id", "b", "id")]


def test_invalid_table_or_index_name_raises_value_error():
    conn = sqlite3.connect(":memory:")
    conn.execute('CREATE TABLE "bad name" (id INTEGER)')
    with pytest.raises(ValueError):
        describe_schema(conn)
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (v TEXT)")
    conn.execute('CREATE INDEX "bad idx" ON t (v)')
    with pytest.raises(ValueError):
        describe_schema(conn)
