import sqlite3

import pytest

from src.solution import insert_batch

COLUMNS = ["code", "qty"]


def _conn():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE stock (code TEXT PRIMARY KEY, qty INTEGER NOT NULL)")
    conn.commit()
    return conn


def _codes(conn):
    return [row[0] for row in conn.execute("SELECT code FROM stock ORDER BY code")]


def test_rule01_result_is_a_dict():
    """Rule 1: -> dict"""
    conn = _conn()
    assert isinstance(insert_batch(conn, "stock", COLUMNS, [("a", 1), ("a", 2)]), dict)
    assert isinstance(insert_batch(conn, "stock", COLUMNS, []), dict)
    conn.close()


def test_rule10_unknown_on_error_raises_value_error():
    """Rule 10: on_error other than 'skip' or 'abort' raises ValueError"""
    conn = _conn()
    for mode in ("rollback", "stop"):
        with pytest.raises(ValueError):
            insert_batch(conn, "stock", COLUMNS, [("a", 1)], on_error=mode)
    conn.close()


def test_rule11_row_of_another_length_raises_value_error():
    """Rule 11: any row whose length differs from len(columns) raises ValueError"""
    conn = _conn()
    with pytest.raises(ValueError):
        insert_batch(conn, "stock", COLUMNS, [("a", 1), ("b",)])
    with pytest.raises(ValueError):
        insert_batch(conn, "stock", COLUMNS, [("c", 3, 4)])
    with pytest.raises(ValueError):
        insert_batch(conn, "stock", COLUMNS, [()], on_error="abort")
    conn.close()


def test_rule12_bad_arity_in_the_last_row_means_nothing_is_inserted():
    """Rule 12: Before any write [...] so a bad arity anywhere in rows means nothing is inserted"""
    conn = _conn()
    with pytest.raises(ValueError):
        insert_batch(conn, "stock", COLUMNS, [("a", 1), ("b", 2), ("c", 3), ("d", 4, 5)])
    assert _codes(conn) == []
    with pytest.raises(ValueError):
        insert_batch(conn, "stock", COLUMNS, [("e", 5), ("f",)], on_error="abort")
    assert _codes(conn) == []
    conn.close()


def test_rule14_row_that_fails_with_another_sqlite3_error_is_recorded():
    """Rule 14: When a row fails with a sqlite3.Error"""
    conn = _conn()
    # sqlite3 cannot bind a list or a dict, so these two rows fail with a sqlite3 error that is no IntegrityError
    rows = [("a", 1), ("b", [2]), ("c", 3), ("d", {"n": 4})]
    result = insert_batch(conn, "stock", COLUMNS, rows)
    assert result["inserted"] == 2
    assert [index for index, _ in result["failed"]] == [1, 3]
    assert _codes(conn) == ["a", "c"]
    conn.close()


def test_rule21_abort_inside_open_transaction_keeps_the_earlier_rows_of_the_caller():
    """Rule 21: in abort mode it then rolls back only the rows of this call"""
    conn = _conn()
    conn.execute("BEGIN")
    conn.execute("INSERT INTO stock VALUES ('mine', 1)")
    conn.execute("INSERT INTO stock VALUES ('also', 2)")
    with pytest.raises(sqlite3.Error):
        insert_batch(conn, "stock", COLUMNS, [("new", 3), ("more", 4), ("mine", 5)], on_error="abort")
    assert _codes(conn) == ["also", "mine"]
    conn.close()
