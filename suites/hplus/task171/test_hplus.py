import sqlite3

import pytest

from src.solution import fetch_sorted

COLUMNS = {"sku", "qty"}


def make_stock():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE stock (sku TEXT, qty INTEGER)")
    conn.executemany(
        "INSERT INTO stock (sku, qty) VALUES (?, ?)",
        [("bolt", 40), ("nut", 7), ("gear", 19)],
    )
    conn.commit()
    return conn


def test_rule08_descending_false_sorts_ascending():
    """Rule 8: False -> ASC"""
    conn = make_stock()
    assert fetch_sorted(conn, "stock", "qty", COLUMNS, descending=False) == [
        ("nut", 7),
        ("gear", 19),
        ("bolt", 40),
    ]
    assert fetch_sorted(conn, "stock", "sku", COLUMNS, descending=False) == [
        ("bolt", 40),
        ("gear", 19),
        ("nut", 7),
    ]
    conn.close()


def test_rule10_limit_that_is_not_an_int_raises_value_error():
    """Rule 10: or non-int limit raises ValueError"""
    conn = make_stock()
    for bad in ("2", 1.5):
        with pytest.raises(ValueError):
            fetch_sorted(conn, "stock", "qty", COLUMNS, limit=bad)
    conn.close()


def test_rule11_connection_can_be_used_after_the_call():
    """Rule 11: Do not close the passed-in connection"""
    conn = make_stock()
    fetch_sorted(conn, "stock", "qty", COLUMNS)
    assert conn.execute("SELECT COUNT(*) FROM stock").fetchone()[0] == 3
    fetch_sorted(conn, "stock", "sku", COLUMNS, descending=True, limit=2)
    assert conn.execute("SELECT COUNT(*) FROM stock").fetchone()[0] == 3
    conn.close()


def test_rule12_ties_follow_rowid_on_a_table_with_an_index():
    """Rule 12: Ordering ties are broken by rowid ascending"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE m (id INTEGER PRIMARY KEY, label TEXT, grp INTEGER)")
    conn.execute("CREATE INDEX m_grp_label ON m (grp, label)")
    conn.executemany(
        "INSERT INTO m (id, label, grp) VALUES (?, ?, ?)",
        [(1, "pear", 2), (2, "apple", 2), (3, "kiwi", 1), (4, "date", 2), (5, "fig", 1)],
    )
    conn.commit()
    allowed = {"id", "label", "grp"}
    assert fetch_sorted(conn, "m", "grp", allowed, descending=False) == [
        (3, "kiwi", 1),
        (5, "fig", 1),
        (1, "pear", 2),
        (2, "apple", 2),
        (4, "date", 2),
    ]
    assert fetch_sorted(conn, "m", "grp", allowed, descending=True) == [
        (1, "pear", 2),
        (2, "apple", 2),
        (4, "date", 2),
        (3, "kiwi", 1),
        (5, "fig", 1),
    ]
    conn.close()
