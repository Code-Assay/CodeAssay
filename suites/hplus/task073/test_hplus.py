import sqlite3

import pytest
from src.solution import create_table


def _tables(db):
    conn = sqlite3.connect(db)
    try:
        return [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    finally:
        conn.close()


def test_rule02_columns_have_the_names_and_types_of_the_dict(tmp_path):
    """Rule 2: from a column-name->type-string dict"""
    db = str(tmp_path / "stock.sqlite")
    create_table(db, "stock", {"qty": "INTEGER", "label": "TEXT", "price": "REAL"})
    conn = sqlite3.connect(db)
    try:
        declared = {row[1]: row[2].upper() for row in conn.execute('PRAGMA table_info("stock")')}
    finally:
        conn.close()
    assert declared == {"qty": "INTEGER", "label": "TEXT", "price": "REAL"}


def test_rule03_names_that_are_sql_keywords_are_quoted(tmp_path):
    """Rule 3: and are double-quoted when interpolated"""
    db = str(tmp_path / "keywords.sqlite")
    create_table(db, "order", {"group": "TEXT", "index": "INTEGER"})
    assert "order" in _tables(db)


def test_rule04_type_string_with_digits_is_accepted(tmp_path):
    """Rule 4: type strings may only contain [...] digits"""
    db = str(tmp_path / "digits.sqlite")
    create_table(db, "samples", {"reading": "INT8", "ratio": "FLOAT4"})
    assert "samples" in _tables(db)


def test_rule05_type_string_with_underscore_is_accepted(tmp_path):
    """Rule 5: type strings may only contain [...] underscores"""
    db = str(tmp_path / "underscores.sqlite")
    create_table(db, "ledger", {"amount": "BIG_INT", "memo": "LONG_TEXT"})
    assert "ledger" in _tables(db)


def test_rule07_type_string_with_parentheses_is_accepted(tmp_path):
    """Rule 7: type strings may only contain [...] and parentheses"""
    db = str(tmp_path / "parentheses.sqlite")
    create_table(db, "accounts", {"email": "VARCHAR(255)", "country": "CHAR(2)"})
    assert "accounts" in _tables(db)


def test_rule08_invalid_table_name_raises_value_error(tmp_path):
    """Rule 8: Raises ValueError if table_name [...] is not a valid identifier"""
    db = str(tmp_path / "names.sqlite")
    for name in ("9lives", "my table", "semi;colon"):
        with pytest.raises(ValueError):
            create_table(db, name, {"id": "INTEGER"})


def test_rule09_invalid_column_name_raises_value_error(tmp_path):
    """Rule 9: Raises ValueError if [...] any column name is not a valid identifier"""
    db = str(tmp_path / "columns.sqlite")
    for i, column in enumerate(("2nd", "first name", "a-b")):
        with pytest.raises(ValueError):
            create_table(db, f"people{i}", {"id": "INTEGER", column: "TEXT"})


def test_rule11_empty_columns_raise_value_error(tmp_path):
    """Rule 11: if columns is empty"""
    db = str(tmp_path / "empty.sqlite")
    with pytest.raises(ValueError):
        create_table(db, "nothing", {})


def test_rule14_worked_example(tmp_path, monkeypatch):
    '''Rule 14: Example: create_table("db.sqlite", "users", {"id": "INTEGER PRIMARY KEY", "name": "TEXT"})'''
    monkeypatch.chdir(tmp_path)
    create_table("db.sqlite", "users", {"id": "INTEGER PRIMARY KEY", "name": "TEXT"})
    assert "users" in _tables("db.sqlite")
