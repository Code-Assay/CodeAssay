import sqlite3

import pytest

from src.solution import bulk_update

START = [("a1", 5, "apple"), ("b2", 7, "berry"), ("c3", 9, "cherry")]


def make_stock():
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE stock ("
        "sku TEXT PRIMARY KEY, "
        "qty INTEGER NOT NULL CHECK (qty >= 0), "
        "label TEXT UNIQUE)"
    )
    conn.executemany("INSERT INTO stock (sku, qty, label) VALUES (?, ?, ?)", START)
    conn.commit()
    return conn


def stock(conn):
    return conn.execute("SELECT sku, qty, label FROM stock ORDER BY sku").fetchall()


def test_rule04_failing_statement_leaves_no_partial_update():
    """Rule 4: running every update inside a single transaction [...] If any statement raises, the whole batch is rolled back so no partial update persists"""
    conn = make_stock()
    # The second statement violates the CHECK constraint on qty.
    try:
        bulk_update(conn, "stock", "sku", [{"sku": "a1", "qty": 50}, {"sku": "b2", "qty": -1}])
    except Exception:
        pass
    assert stock(conn) == START
    conn.close()

    conn = make_stock()
    # The third statement violates the UNIQUE constraint on label.
    try:
        bulk_update(
            conn,
            "stock",
            "sku",
            [{"sku": "a1", "label": "avocado"}, {"sku": "c3", "qty": 1}, {"sku": "b2", "label": "cherry"}],
        )
    except Exception:
        pass
    assert stock(conn) == START
    conn.close()


def test_rule06_set_values_with_quotes_are_stored_as_given():
    """Rule 6: All VALUES (the SET values [...]) are passed as bound `?` parameters, never string-formatted"""
    conn = make_stock()
    values = ["D'Arcy", "a' OR '1'='1", "'); DELETE FROM stock; --"]
    rows = [{"sku": sku, "label": value} for sku, value in zip(("a1", "b2", "c3"), values)]
    bulk_update(conn, "stock", "sku", rows)
    assert stock(conn) == [("a1", 5, values[0]), ("b2", 7, values[1]), ("c3", 9, values[2])]
    conn.close()


def test_rule07_key_value_with_quotes_is_matched_as_given():
    """Rule 7: and the key lookup value) are passed as bound `?` parameters, never string-formatted"""
    conn = make_stock()
    conn.execute("INSERT INTO stock (sku, qty, label) VALUES (?, ?, ?)", ("o'k", 1, "olive"))
    conn.commit()
    before = START + [("o'k", 1, "olive")]
    # No row has this sku, so nothing may change.
    bulk_update(conn, "stock", "sku", [{"sku": "x' OR '1'='1", "qty": 0}])
    assert stock(conn) == before
    # The row whose sku holds a single quote is found.
    bulk_update(conn, "stock", "sku", [{"sku": "o'k", "qty": 2}])
    assert stock(conn) == START + [("o'k", 2, "olive")]
    conn.close()


def test_rule08_table_name_that_is_no_identifier_raises_value_error():
    """Rule 8: table [...] are IDENTIFIERS validated against ^[A-Za-z_][A-Za-z0-9_]*$ [...] (ValueError otherwise"""
    conn = make_stock()
    for bad in ("stock items", "stock-2", "2stock", "stock;"):
        with pytest.raises(ValueError):
            bulk_update(conn, bad, "sku", [{"sku": "a1", "qty": 6}])
    conn.close()


def test_rule11_names_that_are_sql_keywords_work():
    """Rule 11: and double-quoted into the SQL"""
    conn = sqlite3.connect(":memory:")
    conn.execute('CREATE TABLE "order" ("group" INTEGER PRIMARY KEY, "select" TEXT, "where" INTEGER)')
    conn.executemany('INSERT INTO "order" ("group", "select", "where") VALUES (?, ?, ?)', [(1, "a", 10), (2, "b", 20)])
    conn.commit()
    bulk_update(conn, "order", "group", [{"group": 2, "select": "z", "where": 21}])
    rows = conn.execute('SELECT "group", "select", "where" FROM "order" ORDER BY "group"').fetchall()
    assert rows == [(1, "a", 10), (2, "z", 21)]
    conn.close()


def test_rule13_empty_list_returns_zero_and_changes_nothing():
    """Rule 13: an empty list returns 0 and makes no changes"""
    conn = make_stock()
    assert bulk_update(conn, "stock", "sku", []) == 0
    assert stock(conn) == START
    conn.close()


def test_rule14_dict_without_the_key_column_raises_value_error():
    """Rule 14: Each dict must contain key_column (else ValueError)"""
    conn = make_stock()
    with pytest.raises(ValueError):
        bulk_update(conn, "stock", "sku", [{"qty": 3, "label": "plum"}])
    with pytest.raises(ValueError):
        bulk_update(conn, "stock", "sku", [{"sku": "a1", "qty": 6}, {"qty": 8}])
    conn.close()
