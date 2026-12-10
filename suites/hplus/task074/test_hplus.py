import sqlite3

import pytest
from src.solution import upsert


def _execute(db, statement):
    conn = sqlite3.connect(db)
    try:
        conn.execute(statement)
        conn.commit()
    finally:
        conn.close()


def _rows(db, query):
    conn = sqlite3.connect(db)
    try:
        return conn.execute(query).fetchall()
    finally:
        conn.close()


def test_rule02_conflict_overwrites_every_other_column_of_the_record(tmp_path):
    """Rule 2: or updates the existing row on a conflict of the key column [...] On conflict, every column in record other than key is overwritten with the new value"""
    db = str(tmp_path / "shop.sqlite")
    _execute(db, "CREATE TABLE products (sku TEXT UNIQUE, price REAL, stock INTEGER)")
    upsert(db, "products", {"sku": "A1", "price": 2.5, "stock": 4}, "sku")
    upsert(db, "products", {"sku": "A1", "price": 3.0, "stock": 9}, "sku")
    assert _rows(db, "SELECT sku, price, stock FROM products") == [("A1", 3.0, 9)]


def test_rule03_columns_missing_from_the_record_keep_their_values(tmp_path):
    """Rule 3: while columns not present in record are left unchanged"""
    db = str(tmp_path / "library.sqlite")
    _execute(db, "CREATE TABLE books (isbn TEXT PRIMARY KEY, title TEXT, shelf TEXT, copies INTEGER)")
    upsert(db, "books", {"isbn": "111", "title": "Dune", "shelf": "B2", "copies": 3}, "isbn")
    upsert(db, "books", {"isbn": "111", "copies": 5}, "isbn")
    assert _rows(db, "SELECT title, shelf FROM books WHERE isbn = '111'") == [("Dune", "B2")]


def test_rule05_invalid_table_name_raises_value_error(tmp_path):
    """Rule 5: table [...] must be valid identifiers matching [A-Za-z_][A-Za-z0-9_]* [...] and a value that is not a valid identifier raises ValueError"""
    db = str(tmp_path / "db.sqlite")
    _execute(db, "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
    for table in ("user list", "1users", "users.archive"):
        with pytest.raises(ValueError):
            upsert(db, table, {"id": 1, "name": "x"}, "id")


def test_rule07_names_that_are_sql_keywords_are_quoted(tmp_path):
    """Rule 7: are double-quoted when interpolated"""
    db = str(tmp_path / "keywords.sqlite")
    _execute(db, 'CREATE TABLE "order" ("from" INTEGER PRIMARY KEY, "where" TEXT, "group" TEXT)')
    upsert(db, "order", {"from": 7, "where": "north", "group": "a"}, "from")
    assert _rows(db, 'SELECT "from", "where", "group" FROM "order"') == [(7, "north", "a")]
    upsert(db, "order", {"from": 7, "where": "south", "group": "b"}, "from")
    assert _rows(db, 'SELECT "from", "where", "group" FROM "order"') == [(7, "south", "b")]


def test_rule09_worked_example(tmp_path, monkeypatch):
    '''Rule 9: Example: upsert("db.sqlite", "users", {"id": 1, "name": "Alice"}, "id")'''
    monkeypatch.chdir(tmp_path)
    _execute("db.sqlite", "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
    upsert("db.sqlite", "users", {"id": 1, "name": "Alice"}, "id")
    assert _rows("db.sqlite", "SELECT id, name FROM users") == [(1, "Alice")]
