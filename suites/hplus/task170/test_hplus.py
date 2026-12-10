import sqlite3

import pytest

from src.solution import select_where


def test_rule05_rows_come_in_rowid_order_when_an_index_gives_another_order():
    """Rule 5: ordered by rowid"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE staff (name TEXT, dept TEXT)")
    conn.execute("CREATE INDEX staff_by_dept_name ON staff (dept, name)")
    conn.executemany(
        "INSERT INTO staff (name, dept) VALUES (?, ?)",
        [("Zed", "ops"), ("Amy", "ops"), ("Moe", "lab"), ("Bea", "ops")],
    )
    conn.commit()
    assert select_where(conn, "staff", {"dept": "ops"}) == [("Zed", "ops"), ("Amy", "ops"), ("Bea", "ops")]
    conn.close()


def test_rule07_value_with_quotes_is_compared_as_data():
    """Rule 7: All filter VALUES must be passed as bound parameters (never string-formatted) [...] returns [] (value is safely bound)"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE guests (name TEXT, city TEXT)")
    conn.executemany("INSERT INTO guests (name, city) VALUES (?, ?)", [("O'Brien", "Cork"), ("Dee", "Bray")])
    conn.commit()
    assert select_where(conn, "guests", {"city": "Cork' OR '1'='1"}) == []
    assert select_where(conn, "guests", {"name": "O'Brien"}) == [("O'Brien", "Cork")]
    conn.close()


def test_rule08_bad_table_name_raises_value_error():
    """Rule 8: The table name [...] each must match the regex ^[A-Za-z_][A-Za-z0-9_]*$ [...] if any identifier fails the regex, raise ValueError"""
    conn = sqlite3.connect(":memory:")
    conn.execute('CREATE TABLE "stock list" (sku TEXT, qty INTEGER)')
    conn.execute("CREATE TABLE stock (sku TEXT, qty INTEGER)")
    conn.execute("INSERT INTO \"stock list\" (sku, qty) VALUES ('a1', 4)")
    conn.execute("INSERT INTO stock (sku, qty) VALUES ('a1', 4)")
    conn.commit()
    with pytest.raises(ValueError):
        select_where(conn, "stock list", {})
    with pytest.raises(ValueError):
        select_where(conn, "2stock", {"qty": 4})
    with pytest.raises(ValueError):
        select_where(conn, "stock--", {"sku": "a1"})
    conn.close()


def test_rule10_empty_filters_return_every_row():
    """Rule 10: An empty filters dict returns all rows"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE parts (code TEXT, qty INTEGER)")
    rows = [("bolt", 12), ("nut", 7), ("gear", 3), ("pin", 12), ("cap", 1)]
    conn.executemany("INSERT INTO parts (code, qty) VALUES (?, ?)", rows)
    conn.commit()
    assert sorted(select_where(conn, "parts", {})) == sorted(rows)
    conn.close()


def test_rule12_connection_is_still_open_after_the_call():
    """Rule 12: Do not close the passed-in connection"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE pets (name TEXT, legs INTEGER)")
    conn.executemany("INSERT INTO pets (name, legs) VALUES (?, ?)", [("Rex", 4), ("Tia", 2), ("Mog", 4)])
    conn.commit()
    select_where(conn, "pets", {"legs": 4})
    # a closed connection raises sqlite3.ProgrammingError on any further use
    assert conn.execute("SELECT COUNT(*) FROM pets").fetchone()[0] == 3
    conn.close()


def test_rule13_worked_example():
    '''Rule 13: Example: with table t(id, name, age) holding (1,'Ann',30),(2,'Bob',30),(3,'Cy',40), select_where(conn, 't', {'age': 30}) -> [(1,'Ann',30), (2,'Bob',30)]; select_where(conn, 't', {}) returns all three rows; select_where(conn, 't', {'name': "x'; DROP"}) returns [] (value is safely bound), whereas select_where(conn, 't', {'age; DROP TABLE t': 1}) raises ValueError'''
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (id, name, age)")
    conn.executemany(
        "INSERT INTO t (id, name, age) VALUES (?, ?, ?)",
        [(1, "Ann", 30), (2, "Bob", 30), (3, "Cy", 40)],
    )
    conn.commit()
    assert select_where(conn, "t", {"age": 30}) == [(1, "Ann", 30), (2, "Bob", 30)]
    assert sorted(select_where(conn, "t", {})) == [(1, "Ann", 30), (2, "Bob", 30), (3, "Cy", 40)]
    assert select_where(conn, "t", {"name": "x'; DROP"}) == []
    with pytest.raises(ValueError):
        select_where(conn, "t", {"age; DROP TABLE t": 1})
    conn.close()
