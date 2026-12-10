import sqlite3

import pytest

from src.solution import upsert_rows


def test_rule05_row_that_is_not_a_dict_raises_value_error():
    """Rule 5: rows must be dicts"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE pets (id INTEGER PRIMARY KEY, name TEXT)")
    conn.commit()
    with pytest.raises(ValueError):
        upsert_rows(conn, "pets", ["id"], [["id", "name"]])
    with pytest.raises(ValueError):
        upsert_rows(conn, "pets", ["id"], [{"id": 1, "name": "rex"}, ("id", "name")])
    assert conn.execute("SELECT COUNT(*) FROM pets").fetchone() == (0,)


def test_rule09_empty_rows_list_gives_zero_counts():
    """Rule 9: an empty rows list returns all-zero counts"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE prices (shop TEXT, item TEXT, cents INTEGER, PRIMARY KEY (shop, item))")
    conn.execute("INSERT INTO prices VALUES ('north', 'tea', 250)")
    conn.commit()
    result = upsert_rows(conn, "prices", ["shop", "item"], [])
    assert (result["inserted"], result["updated"], result["unchanged"]) == (0, 0, 0)
    assert result["errors"] == []


def test_rule15_failed_row_does_not_undo_the_rows_before_it():
    """Rule 15: a sqlite3.Error raised while processing a row rolls back only that row's savepoint"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE stock (code TEXT PRIMARY KEY, qty INTEGER CHECK (qty >= 0))")
    conn.execute("INSERT INTO stock VALUES ('z9', 1)")
    conn.commit()
    upsert_rows(conn, "stock", ["code"], [
        {"code": "a1", "qty": 5},
        {"code": "z9", "qty": 7},
        {"code": "b2", "qty": -1},
        {"code": "c3", "qty": 0},
    ])
    assert conn.execute("SELECT code, qty FROM stock ORDER BY code").fetchall() == [("a1", 5), ("c3", 0), ("z9", 7)]


def test_rule16_failed_rows_are_reported_with_index_and_message():
    """Rule 16: and appends (index, str(error)) to errors"""
    schema = "CREATE TABLE items (id INTEGER PRIMARY KEY, label TEXT NOT NULL)"
    twin = sqlite3.connect(":memory:")
    twin.execute(schema)
    with pytest.raises(sqlite3.Error) as caught:
        twin.execute("INSERT INTO items (id, label) VALUES (?, ?)", (2, None))
    message = str(caught.value)
    conn = sqlite3.connect(":memory:")
    conn.execute(schema)
    conn.commit()
    result = upsert_rows(conn, "items", ["id"], [
        {"id": 1, "label": "pen"},
        {"id": 2, "label": None},
        {"id": 3, "label": "ink"},
        {"id": 4, "label": None},
    ])
    assert [(e[0], e[1]) for e in result["errors"]] == [(1, message), (3, message)]


def test_rule18_open_transaction_raises_operational_error_and_processes_no_row():
    """Rule 18: The connection must have no open transaction when upsert_rows is called; otherwise sqlite3.OperationalError is raised before any row is processed"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (uid INTEGER PRIMARY KEY, nick TEXT)")
    conn.execute("INSERT INTO users VALUES (10, 'ada')")
    conn.commit()
    conn.execute("BEGIN")
    with pytest.raises(sqlite3.OperationalError):
        upsert_rows(conn, "users", ["uid"], [{"uid": 10, "nick": "eve"}, {"uid": 11, "nick": "bob"}])
    assert conn.execute("SELECT uid, nick FROM users ORDER BY uid").fetchall() == [(10, "ada")]


def test_rule19_open_transaction_of_the_caller_stays_open():
    """Rule 19: and the caller's transaction is left open"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (uid INTEGER PRIMARY KEY, nick TEXT)")
    conn.execute("INSERT INTO users VALUES (10, 'ada')")
    conn.commit()
    conn.execute("UPDATE users SET nick = 'grace' WHERE uid = 10")
    with pytest.raises(sqlite3.OperationalError):
        upsert_rows(conn, "users", ["uid"], [{"uid": 12, "nick": "kay"}])
    assert conn.in_transaction
    assert conn.execute("SELECT nick FROM users WHERE uid = 10").fetchone() == ("grace",)
    conn.rollback()
    assert conn.execute("SELECT uid, nick FROM users ORDER BY uid").fetchall() == [(10, "ada")]
