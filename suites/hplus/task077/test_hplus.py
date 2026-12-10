import csv
import os
import sqlite3

import pytest
from src.solution import csv_to_sqlite


def _make_csv(p, rows, header):
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(rows)


def test_rule01_table_columns_are_the_header_names(tmp_path):
    """Rule 1: creates a new SQLite table whose columns are the header names"""
    csv_p = str(tmp_path / "cities.csv")
    db_p = str(tmp_path / "geo.db")
    _make_csv(
        csv_p,
        [{"city": "Oslo", "country": "Norway"}, {"city": "Turku", "country": "Finland"}],
        ["city", "country"],
    )
    csv_to_sqlite(csv_p, db_p, "places")
    conn = sqlite3.connect(db_p)
    try:
        names = [r[1] for r in conn.execute("PRAGMA table_info(places)")]
        rows = conn.execute("SELECT city, country FROM places").fetchall()
    finally:
        conn.close()
    assert sorted(names) == ["city", "country"]
    assert sorted(rows) == [("Oslo", "Norway"), ("Turku", "Finland")]


def test_rule02_every_column_has_type_text(tmp_path):
    """Rule 2: (every column typed TEXT)"""
    csv_p = str(tmp_path / "stock.csv")
    db_p = str(tmp_path / "shop.db")
    _make_csv(csv_p, [{"sku": "A1", "qty": "3", "price": "9.50"}], ["sku", "qty", "price"])
    csv_to_sqlite(csv_p, db_p, "stock")
    conn = sqlite3.connect(db_p)
    try:
        types = {r[1]: r[2].upper() for r in conn.execute("PRAGMA table_info(stock)")}
        row = conn.execute("SELECT qty, price FROM stock").fetchone()
    finally:
        conn.close()
    assert types == {"sku": "TEXT", "qty": "TEXT", "price": "TEXT"}
    assert row == ("3", "9.50")


def test_rule05_table_name_that_is_not_an_identifier_raises_value_error(tmp_path):
    """Rule 5: table_name [...] must be a valid identifier matching [A-Za-z_][A-Za-z0-9_]* [...] any name that is not a valid identifier raises ValueError"""
    csv_p = str(tmp_path / "data.csv")
    _make_csv(csv_p, [{"x": "1"}], ["x"])
    for name in ("2021data", "my table", 'drop"table'):
        with pytest.raises(ValueError):
            csv_to_sqlite(csv_p, str(tmp_path / "out.db"), name)


def test_rule07_names_that_are_sql_keywords_are_imported(tmp_path):
    """Rule 7: and are double-quoted when interpolated"""
    csv_p = str(tmp_path / "data.csv")
    _make_csv(
        csv_p,
        [{"order": "first", "group": "a"}, {"order": "second", "group": "b"}],
        ["order", "group"],
    )
    db_columns = str(tmp_path / "columns.db")
    assert csv_to_sqlite(csv_p, db_columns, "entries") == 2
    conn = sqlite3.connect(db_columns)
    try:
        rows = conn.execute('SELECT "order", "group" FROM entries').fetchall()
    finally:
        conn.close()
    assert sorted(rows) == [("first", "a"), ("second", "b")]

    plain_p = str(tmp_path / "plain.csv")
    _make_csv(plain_p, [{"word": "hello"}], ["word"])
    db_table = str(tmp_path / "table.db")
    assert csv_to_sqlite(plain_p, db_table, "select") == 1
    conn = sqlite3.connect(db_table)
    try:
        rows = conn.execute('SELECT word FROM "select"').fetchall()
    finally:
        conn.close()
    assert rows == [("hello",)]


def test_rule11_worked_example(tmp_path):
    '''Rule 11: Example: csv_to_sqlite("data.csv", "out.db", "records") -> 42'''
    rows = [{"id": str(i), "label": f"item{i}"} for i in range(42)]
    _make_csv(str(tmp_path / "data.csv"), rows, ["id", "label"])
    old = os.getcwd()
    os.chdir(tmp_path)
    try:
        assert csv_to_sqlite("data.csv", "out.db", "records") == 42
    finally:
        os.chdir(old)
