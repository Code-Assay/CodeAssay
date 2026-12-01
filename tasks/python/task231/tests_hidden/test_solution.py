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


def test_worked_example():
    conn = make_conn()
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 1, "deleted": 1, "remapped": 1}
    assert users(conn) == [(2, "b@x"), (3, "a@x")]
    assert orders(conn) == [(10, 3), (11, 3), (12, 2)]


def test_empty_table_returns_zero_counts():
    conn = make_conn(users=(), orders=())
    assert merge_duplicates(conn, "users", ["email"]) == ZERO
    assert users(conn) == []
    assert not conn.in_transaction


def test_invalid_keep_raises_value_error():
    conn = make_conn()
    with pytest.raises(ValueError):
        merge_duplicates(conn, "users", ["email"], keep="first")
    assert users(conn) == [(1, "a@x"), (2, "b@x"), (3, "a@x")]


def test_multi_column_key_only_merges_full_matches():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE p (id INTEGER PRIMARY KEY, email TEXT, region TEXT)")
    conn.executemany(
        "INSERT INTO p VALUES (?, ?, ?)",
        [(1, "a", "eu"), (2, "a", "us"), (3, "a", "eu"), (4, "b", "eu")],
    )
    conn.commit()
    assert merge_duplicates(conn, "p", ["email", "region"]) == {
        "groups": 1, "deleted": 1, "remapped": 0
    }
    assert [r[0] for r in conn.execute("SELECT id FROM p ORDER BY id")] == [2, 3, 4]


def test_failure_rolls_back_everything():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
    conn.execute(
        "CREATE TABLE profile (id INTEGER PRIMARY KEY, "
        "user_id INTEGER UNIQUE REFERENCES users(id))"
    )
    conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, "a"), (2, "a"), (3, "b"), (4, "b")])
    conn.executemany("INSERT INTO profile VALUES (?, ?)", [(1, 1), (2, 2), (3, 3)])
    conn.commit()
    with pytest.raises(sqlite3.IntegrityError):
        merge_duplicates(conn, "users", ["email"])
    assert users(conn) == [(1, "a"), (2, "a"), (3, "b"), (4, "b")]
    assert conn.execute("SELECT id, user_id FROM profile ORDER BY id").fetchall() == [
        (1, 1), (2, 2), (3, 3)
    ]
    assert not conn.in_transaction


def test_works_with_foreign_key_enforcement_on():
    conn = make_conn(foreign_keys=True)
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 1, "deleted": 1, "remapped": 1}
    assert users(conn) == [(2, "b@x"), (3, "a@x")]
    assert orders(conn) == [(10, 3), (11, 3), (12, 2)]


def test_duplicate_group_after_a_singleton_group_is_still_merged():
    conn = make_conn(users=((1, "solo@x"), (2, "d@x"), (3, "d@x")), orders=((10, 3),))
    result = merge_duplicates(conn, "users", ["email"])
    assert result["groups"] == 1 and result["deleted"] == 1
    assert users(conn) == [(1, "solo@x"), (3, "d@x")]
    assert orders(conn) == [(10, 3)]


def test_success_inside_a_caller_transaction_leaves_it_open():
    conn = make_conn()
    conn.execute("INSERT INTO users VALUES (7, 'seven')")
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 1, "deleted": 1, "remapped": 1}
    assert conn.in_transaction
    conn.commit()
    assert users(conn) == [(2, "b@x"), (3, "a@x"), (7, "seven")]


def test_merge_on_an_idle_connection_commits_for_other_connections(tmp_path):
    path = str(tmp_path / "m.db")
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
    conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, "a"), (2, "a")])
    conn.commit()
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 1, "deleted": 1, "remapped": 0}
    assert not conn.in_transaction
    other = sqlite3.connect(path)
    assert other.execute("SELECT id FROM users").fetchall() == [(2,)]
