import sqlite3

import pytest

from src.solution import fetch_page


def test_rule13_existing_names_outside_the_pattern_raise_value_error():
    """Rule 13: table and order_col must match ^[A-Za-z_][A-Za-z0-9_]*$ [...] otherwise the function raises ValueError"""
    conn = sqlite3.connect(":memory:")
    conn.execute('CREATE TABLE "order-items" (id INTEGER PRIMARY KEY, qty INTEGER)')
    conn.executemany('INSERT INTO "order-items" VALUES (?, ?)', [(1, 4), (2, 9), (3, 6)])
    conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, "unit price" INTEGER)')
    conn.executemany("INSERT INTO items VALUES (?, ?)", [(1, 30), (2, 10), (3, 20)])
    conn.commit()
    with pytest.raises(ValueError):
        fetch_page(conn, "order-items", "qty", 2)
    with pytest.raises(ValueError):
        fetch_page(conn, "items", "unit price", 2)


def test_rule15_column_that_the_table_does_not_have_raises_value_error():
    """Rule 15: must exist in the database ([...] the column in PRAGMA table_info of the table), otherwise the function raises ValueError"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT)")
    conn.executemany("INSERT INTO books VALUES (?, ?)", [(1, "b"), (2, "a"), (3, "c")])
    conn.execute("CREATE TABLE authors (id INTEGER PRIMARY KEY, surname TEXT)")
    conn.commit()
    with pytest.raises(ValueError):
        fetch_page(conn, "books", "year", 2)
    with pytest.raises(ValueError):
        fetch_page(conn, "books", "surname", 5)


def test_rule16_bool_page_size_raises_value_error():
    """Rule 16: a page_size that is a bool [...] raises ValueError"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE logs (id INTEGER PRIMARY KEY, level INTEGER)")
    conn.executemany("INSERT INTO logs VALUES (?, ?)", [(1, 2), (2, 1), (3, 2)])
    conn.commit()
    with pytest.raises(ValueError):
        fetch_page(conn, "logs", "level", True)
    with pytest.raises(ValueError):
        fetch_page(conn, "logs", "level", True, after=(1, 2))


def test_rule17_page_size_that_is_not_an_int_raises_value_error():
    """Rule 17: a page_size that is [...] not an int [...] raises ValueError"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE logs (id INTEGER PRIMARY KEY, level INTEGER)")
    conn.executemany("INSERT INTO logs VALUES (?, ?)", [(1, 2), (2, 1), (3, 2)])
    conn.commit()
    for bad in (2.0, "2", None):
        with pytest.raises(ValueError):
            fetch_page(conn, "logs", "level", bad)
