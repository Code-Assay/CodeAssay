import sqlite3

import pytest

from src.solution import StaleVersionError, update_with_version


def make_items(rows=((4, "bolt", 10, "old", 2),)):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT, qty INTEGER, note TEXT, version INTEGER)")
    conn.executemany("INSERT INTO items VALUES (?, ?, ?, ?, ?)", list(rows))
    conn.commit()
    return conn


def test_rule01_result_is_an_int():
    """Rule 1: -> int"""
    conn = make_items()
    result = update_with_version(conn, "items", 4, {"note": "checked"}, 2)
    assert isinstance(result, int)


def test_rule02_every_column_in_changes_is_set():
    """Rule 2: sets every column named in changes to its value"""
    conn = make_items()
    update_with_version(conn, "items", 4, {"note": "new", "name": "nut", "qty": 25}, 2)
    assert conn.execute("SELECT name, qty, note FROM items WHERE id = 4").fetchone() == ("nut", 25, "new")


def test_rule04_other_rows_with_the_expected_version_are_not_updated():
    """Rule 4: restricted to the row WHERE id = row_id AND version = expected_version"""
    conn = make_items(rows=((1, "a", 1, "x", 5), (2, "b", 2, "y", 5), (3, "c", 3, "z", 5)))
    update_with_version(conn, "items", 2, {"note": "changed"}, 5)
    others = conn.execute("SELECT id, name, qty, note, version FROM items WHERE id <> 2 ORDER BY id").fetchall()
    assert others == [(1, "a", 1, "x", 5), (3, "c", 3, "z", 5)]


def test_rule05_successful_call_commits():
    """Rule 5: commits [...] The call commits only when the connection had no transaction open"""
    conn = make_items()
    update_with_version(conn, "items", 4, {"note": "kept"}, 2)
    conn.rollback()
    assert conn.execute("SELECT note FROM items WHERE id = 4").fetchone() == ("kept",)


def test_rule09_key_of_changes_that_is_no_identifier_raises_value_error():
    """Rule 9: every key of changes must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the function raises ValueError"""
    for key in ("bad-name", "9lives", "na me"):
        conn = make_items()
        with pytest.raises(ValueError):
            update_with_version(conn, "items", 4, {key: "v"}, 2)
    conn = make_items()
    with pytest.raises(ValueError):
        update_with_version(conn, "items", 4, {"name": "nut", "qty;": 1}, 2)


def test_rule10_empty_changes_raises_value_error():
    """Rule 10: an empty changes dict raises ValueError"""
    conn = make_items()
    with pytest.raises(ValueError):
        update_with_version(conn, "items", 4, {}, 2)


def test_rule12_version_key_in_changes_raises_value_error():
    """Rule 12: or the key 'version' raises ValueError"""
    conn = make_items()
    with pytest.raises(ValueError):
        update_with_version(conn, "items", 4, {"version": 7}, 2)
    conn = make_items()
    with pytest.raises(ValueError):
        update_with_version(conn, "items", 4, {"name": "nut", "version": 3}, 2)


def test_rule14_stale_version_error_is_a_subclass_of_runtime_error():
    """Rule 14: a class defined in the module as a subclass of RuntimeError"""
    assert issubclass(StaleVersionError, RuntimeError)


def test_rule19_sql_error_leaves_no_open_transaction():
    """Rule 19: after the savepoint is released, so no savepoint or transaction that the call opened is left behind"""
    conn = make_items()
    with pytest.raises(Exception):
        update_with_version(conn, "items", 4, {"colour": "red"}, 2)
    assert not conn.in_transaction

    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE parts (id INTEGER PRIMARY KEY, label TEXT NOT NULL, version INTEGER)")
    conn.execute("INSERT INTO parts VALUES (1, 'a', 6)")
    conn.commit()
    with pytest.raises(Exception):
        update_with_version(conn, "parts", 1, {"label": None}, 6)
    assert not conn.in_transaction
