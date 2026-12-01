import sqlite3

import pytest

from src.solution import merge_duplicates

ZERO = {"groups": 0, "deleted": 0, "remapped": 0}


def make_conn(users=((1, "a@x"), (2, "b@x"), (3, "a@x")), orders=((10, 1), (11, 3), (12, 2)),
              foreign_keys=False):
    conn = sqlite3.connect(":memory:")
    if foreign_keys:
        conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
    conn.execute(
        "CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id))"
    )
    conn.executemany("INSERT INTO users VALUES (?, ?)", list(users))
    conn.executemany("INSERT INTO orders VALUES (?, ?)", list(orders))
    conn.commit()
    return conn


def users(conn):
    return conn.execute("SELECT id, email FROM users ORDER BY id").fetchall()


def orders(conn):
    return conn.execute("SELECT id, user_id FROM orders ORDER BY id").fetchall()


def test_keep_min_id():
    conn = make_conn()
    assert merge_duplicates(conn, "users", ["email"], keep="min_id") == {
        "groups": 1, "deleted": 1, "remapped": 1
    }
    assert users(conn) == [(1, "a@x"), (2, "b@x")]
    assert orders(conn) == [(10, 1), (11, 1), (12, 2)]


def test_no_duplicates_changes_nothing():
    conn = make_conn(users=((1, "a"), (2, "b"), (3, "c")))
    assert merge_duplicates(conn, "users", ["email"]) == ZERO
    assert users(conn) == [(1, "a"), (2, "b"), (3, "c")]
    assert orders(conn) == [(10, 1), (11, 3), (12, 2)]


def test_injection_in_identifiers_raises_value_error():
    conn = make_conn()
    with pytest.raises(ValueError):
        merge_duplicates(conn, "users; DROP TABLE users", ["email"])
    with pytest.raises(ValueError):
        merge_duplicates(conn, "users", ["email; DROP TABLE orders"])
    assert users(conn) == [(1, "a@x"), (2, "b@x"), (3, "a@x")]
    assert orders(conn) == [(10, 1), (11, 3), (12, 2)]


def test_group_of_three_keeps_one_and_remaps_all_children():
    conn = make_conn(
        users=((1, "dup"), (2, "dup"), (3, "dup"), (4, "solo")),
        orders=((10, 1), (11, 2), (12, 2), (13, 3), (14, 4)),
    )
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 1, "deleted": 2, "remapped": 3}
    assert users(conn) == [(3, "dup"), (4, "solo")]
    assert orders(conn) == [(10, 3), (11, 3), (12, 3), (13, 3), (14, 4)]


def test_empty_key_columns_raises_value_error():
    conn = make_conn()
    with pytest.raises(ValueError):
        merge_duplicates(conn, "users", [])
    assert users(conn) == [(1, "a@x"), (2, "b@x"), (3, "a@x")]


def test_two_groups_and_two_child_tables():
    conn = make_conn(
        users=((1, "a"), (2, "b"), (3, "a"), (4, "b"), (5, "c")),
        orders=((10, 1), (11, 2), (12, 5)),
    )
    conn.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, author INTEGER REFERENCES users(id))")
    conn.executemany("INSERT INTO notes VALUES (?, ?)", [(1, 1), (2, 2), (3, 3)])
    conn.execute("CREATE TABLE products (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE lines (id INTEGER PRIMARY KEY, product_id INTEGER REFERENCES products(id))")
    conn.execute("INSERT INTO products VALUES (1)")
    conn.execute("INSERT INTO lines VALUES (1, 1)")
    conn.commit()
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 2, "deleted": 2, "remapped": 4}
    assert conn.execute("SELECT product_id FROM lines").fetchall() == [(1,)]
    assert users(conn) == [(3, "a"), (4, "b"), (5, "c")]
    assert orders(conn) == [(10, 3), (11, 4), (12, 5)]
    assert conn.execute("SELECT id, author FROM notes ORDER BY id").fetchall() == [
        (1, 3), (2, 4), (3, 3)
    ]


def test_failure_inside_a_caller_transaction_undoes_only_the_merge():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
    conn.execute("CREATE TABLE profile (id INTEGER PRIMARY KEY, user_id INTEGER UNIQUE REFERENCES users(id))")
    conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, "a"), (2, "a")])
    conn.executemany("INSERT INTO profile VALUES (?, ?)", [(1, 1), (2, 2)])
    conn.commit()
    conn.execute("INSERT INTO users VALUES (7, 'seven')")
    assert conn.in_transaction
    with pytest.raises(sqlite3.IntegrityError):
        merge_duplicates(conn, "users", ["email"])
    assert conn.in_transaction
    assert users(conn) == [(1, "a"), (2, "a"), (7, "seven")]
    assert conn.execute("SELECT id, user_id FROM profile ORDER BY id").fetchall() == [(1, 1), (2, 2)]
    conn.rollback()


def test_referenced_table_name_is_matched_case_insensitively():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
    conn.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, owner INTEGER REFERENCES USERS(id))")
    conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, "a"), (2, "a")])
    conn.executemany("INSERT INTO notes VALUES (?, ?)", [(1, 1), (2, 2)])
    conn.commit()
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 1, "deleted": 1, "remapped": 1}
    assert conn.execute("SELECT id, owner FROM notes ORDER BY id").fetchall() == [(1, 2), (2, 2)]


def test_null_key_values_form_a_group():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
    conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, None), (2, None), (3, "x")])
    conn.commit()
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 1, "deleted": 1, "remapped": 0}
    assert users(conn) == [(2, None), (3, "x")]
