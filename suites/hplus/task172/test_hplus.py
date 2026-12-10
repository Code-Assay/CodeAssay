import sqlite3

import pytest

from src.solution import group_aggregate


def make_orders():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE orders (city TEXT, qty INTEGER)")
    conn.executemany(
        "INSERT INTO orders (city, qty) VALUES (?, ?)",
        [("Oslo", 4), ("Rome", 5), ("Oslo", 8), ("Oslo", 6)],
    )
    conn.commit()
    return conn


def test_rule07_avg_is_accepted():
    """Rule 7: must be one of [...] AVG"""
    conn = make_orders()
    assert group_aggregate(conn, "orders", "city", "qty", "AVG") == [
        ("Oslo", 6.0),
        ("Rome", 5.0),
    ]
    conn.close()


def test_rule10_count_is_accepted():
    """Rule 10: must be one of [...] COUNT"""
    conn = make_orders()
    assert group_aggregate(conn, "orders", "city", "qty", "COUNT") == [
        ("Oslo", 3),
        ("Rome", 1),
    ]
    conn.close()


def test_rule12_names_that_are_not_identifiers_raise_value_error():
    """Rule 12: table, group_column and agg_column are IDENTIFIERS that must match ^[A-Za-z_][A-Za-z0-9_]*$ [...] (ValueError otherwise)"""
    conn = make_orders()
    with pytest.raises(ValueError):
        group_aggregate(conn, "orders-2024", "city", "qty", "SUM")
    with pytest.raises(ValueError):
        group_aggregate(conn, "orders", "1city", "qty", "SUM")
    with pytest.raises(ValueError):
        group_aggregate(conn, "orders", "city", "qty total", "SUM")
    conn.close()
