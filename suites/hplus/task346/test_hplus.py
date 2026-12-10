import sqlite3

import pytest

from src.solution import export_table, import_table, round_trip


def test_rule03_columns_come_in_the_column_order_of_the_table():
    """Rule 3: in column order"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE track (title TEXT, artist TEXT, plays INTEGER, album TEXT)")
    conn.execute("INSERT INTO track VALUES ('Blue', 'Ann', 12, 'Sky')")
    conn.commit()
    assert [column[0] for column in export_table(conn, "track")["columns"]] == ["title", "artist", "plays", "album"]


def test_rule05_rows_are_in_rowid_order_when_the_scan_order_differs():
    """Rule 5: in rowid order"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE fruit (label TEXT, qty INTEGER)")
    conn.executemany("INSERT INTO fruit (rowid, label, qty) VALUES (?, ?, ?)",
                     [(20, "pear", 3), (10, "fig", 1), (30, "apple", 9)])
    conn.commit()
    # SQLite leaves the order of a SELECT without ORDER BY open; this setting reverses it.
    conn.execute("PRAGMA reverse_unordered_selects = ON")
    assert export_table(conn, "fruit")["rows"] == [["fig", 1], ["pear", 3], ["apple", 9]]


def test_rule10_column_names_are_validated_like_identifiers():
    """Rule 10: and are validated like other identifiers"""
    for name in ("unit price", "2nd", 'a"b', "x;y"):
        dest = sqlite3.connect(":memory:")
        with pytest.raises(ValueError):
            import_table(dest, "goods", {"columns": [("id", "INTEGER"), (name, "TEXT")], "rows": [[1, "v"]]})


def test_rule12_empty_declared_type_is_accepted():
    """Rule 12: that is empty"""
    dest = sqlite3.connect(":memory:")
    data = {"columns": [("code", ""), ("label", "TEXT")], "rows": [["k1", "first"], ["k2", "second"]]}
    import_table(dest, "plain", data)
    assert export_table(dest, "plain")["columns"] == [("code", ""), ("label", "TEXT")]
    other = sqlite3.connect(":memory:")
    import_table(other, "bare", {"columns": [("only", "")], "rows": [[5]]})
    assert export_table(other, "bare") == {"columns": [("only", "")], "rows": [[5]]}


def test_rule13_declared_type_must_start_with_a_letter_or_underscore():
    """Rule 13: or starts with a letter or underscore [...] (ValueError before any write otherwise)"""
    dest = sqlite3.connect(":memory:")
    for bad in ("9INT", "42"):
        with pytest.raises(ValueError):
            import_table(dest, "shapes", {"columns": [("a", bad)], "rows": [["v"]]})
    assert dest.execute("SELECT name FROM sqlite_master WHERE name = 'shapes'").fetchone() is None


def test_rule15_declared_type_may_end_with_integers_in_parentheses():
    """Rule 15: and may end with one or two integers in parentheses"""
    dest = sqlite3.connect(":memory:")
    # One integer in the parentheses only: the description does not say how
    # two integers are separated.
    data = {"columns": [("tag", "CHAR(8)"), ("note", "VARCHAR(120)")], "rows": [["x", "first"]]}
    import_table(dest, "priced", data)
    assert export_table(dest, "priced")["columns"] == [("tag", "CHAR(8)"), ("note", "VARCHAR(120)")]


def test_rule17_existing_columns_in_another_order_raise_value_error():
    """Rule 17: in order (ValueError otherwise)"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE pair (left_v INTEGER, right_v INTEGER)")
    conn.commit()
    with pytest.raises(ValueError):
        import_table(conn, "pair", {"columns": [("right_v", "INTEGER"), ("left_v", "INTEGER")], "rows": [[1, 2]]})
    other = sqlite3.connect(":memory:")
    other.execute("CREATE TABLE trio (a TEXT, b TEXT, c TEXT)")
    other.commit()
    with pytest.raises(ValueError):
        import_table(other, "trio", {"columns": [("b", "TEXT"), ("c", "TEXT"), ("a", "TEXT")], "rows": []})


def _stock(rows):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE stock (sku TEXT, qty INTEGER)")
    conn.executemany("INSERT INTO stock VALUES (?, ?)", rows)
    conn.commit()
    return conn


STOCK_COLUMNS = [("sku", "TEXT"), ("qty", "INTEGER")]


def test_rule19_append_inserts_beside_the_existing_rows():
    """Rule 19: mode 'append' inserts the rows"""
    conn = _stock([("p1", 4), ("p2", 0)])
    import_table(conn, "stock", {"columns": STOCK_COLUMNS, "rows": [["p3", 7], ["p4", 2]]}, mode="append")
    found = sorted(conn.execute("SELECT sku, qty FROM stock").fetchall())
    assert found == [("p1", 4), ("p2", 0), ("p3", 7), ("p4", 2)]


def test_rule20_replace_deletes_the_existing_rows_first():
    """Rule 20: 'replace' deletes existing rows first"""
    conn = _stock([("old1", 1), ("old2", 2), ("old3", 3)])
    import_table(conn, "stock", {"columns": STOCK_COLUMNS, "rows": [["new1", 10]]}, mode="replace")
    assert conn.execute("SELECT sku, qty FROM stock").fetchall() == [("new1", 10)]


def test_rule21_fail_mode_raises_when_the_table_holds_rows():
    """Rule 21: 'fail' raises ValueError when the table already holds at least one row"""
    for existing in ([("only", 5)], [("a", 1), ("b", 2), ("c", 3)]):
        conn = _stock(existing)
        with pytest.raises(ValueError):
            import_table(conn, "stock", {"columns": STOCK_COLUMNS, "rows": [["n", 1]]}, mode="fail")


def test_rule22_unknown_mode_raises_value_error():
    """Rule 22: any other mode raises ValueError"""
    for mode in ("merge", "overwrite"):
        conn = _stock([])
        with pytest.raises(ValueError):
            import_table(conn, "stock", {"columns": STOCK_COLUMNS, "rows": [["n", 1]]}, mode=mode)


def _codes(path, rows):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE codes (code TEXT UNIQUE, n INTEGER)")
    conn.executemany("INSERT INTO codes VALUES (?, ?)", rows)
    conn.commit()
    return conn


CODE_COLUMNS = [("code", "TEXT"), ("n", "INTEGER")]
THIRD_ROW_FAILS = [["aa", 1], ["bb", 2], ["aa", 3]]


def test_rule23_failing_insert_leaves_nothing_written(tmp_path):
    """Rule 23: the whole call runs in one transaction so that a failing insert leaves nothing written"""
    path = str(tmp_path / "shop.db")
    conn = _codes(path, [])
    try:
        import_table(conn, "codes", {"columns": CODE_COLUMNS, "rows": THIRD_ROW_FAILS})
    except Exception:
        pass
    assert conn.execute("SELECT COUNT(*) FROM codes").fetchone()[0] == 0
    conn.close()
    other = sqlite3.connect(path)
    assert other.execute("SELECT COUNT(*) FROM codes").fetchone()[0] == 0
    other.close()

    kept = _codes(":memory:", [("zz", 9)])
    try:
        import_table(kept, "codes", {"columns": CODE_COLUMNS, "rows": THIRD_ROW_FAILS}, mode="replace")
    except Exception:
        pass
    assert kept.execute("SELECT code, n FROM codes").fetchall() == [("zz", 9)]


def _cities(rows):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE city (name TEXT, pop INTEGER)")
    conn.executemany("INSERT INTO city VALUES (?, ?)", rows)
    conn.commit()
    return conn


def test_rule26_round_trip_replaces_the_rows_of_the_destination():
    """Rule 26: with mode 'replace'"""
    src = _cities([("Oslo", 7), ("Rome", 28), ("Bern", 1)])
    dest = _cities([("stale1", 0), ("stale2", 0)])
    round_trip(src, dest, "city")
    assert sorted(dest.execute("SELECT name, pop FROM city").fetchall()) == [("Bern", 1), ("Oslo", 7), ("Rome", 28)]


def test_rule27_round_trip_returns_the_row_count():
    """Rule 27: returning the row count"""
    assert round_trip(_cities([("Oslo", 7), ("Rome", 28), ("Bern", 1)]), sqlite3.connect(":memory:"), "city") == 3
    assert round_trip(_cities([]), sqlite3.connect(":memory:"), "city") == 0


def test_rule28_import_is_committed_at_the_end(tmp_path):
    """Rule 28: import_table runs inside one transaction that is committed at the end"""
    path = str(tmp_path / "ledger.db")
    conn = sqlite3.connect(path)
    data = {"columns": [("entry", "TEXT"), ("amount", "INTEGER")], "rows": [["rent", 900], ["food", 310]]}
    import_table(conn, "ledger", data)
    other = sqlite3.connect(path)
    assert sorted(other.execute("SELECT entry, amount FROM ledger").fetchall()) == [("food", 310), ("rent", 900)]
    other.close()
    conn.close()


def _open_transaction():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE codes (code TEXT UNIQUE, n INTEGER)")
    conn.execute("CREATE TABLE journal (line TEXT)")
    conn.commit()
    conn.execute("INSERT INTO journal VALUES ('draft')")
    assert conn.in_transaction
    return conn


def test_rule29_success_inside_an_open_transaction_leaves_it_open():
    """Rule 29: When the connection already has a transaction open when the method is called, the work runs inside a savepoint: on success the savepoint is released and the transaction stays open for the caller to commit"""
    conn = _open_transaction()
    import_table(conn, "codes", {"columns": CODE_COLUMNS, "rows": [["aa", 1], ["bb", 2]]})
    assert conn.in_transaction
    conn.rollback()
    assert conn.execute("SELECT COUNT(*) FROM journal").fetchone()[0] == 0


def test_rule30_failure_inside_an_open_transaction_undoes_the_changes_of_the_call():
    """Rule 30: on failure only this call's changes are undone"""
    conn = _open_transaction()
    try:
        import_table(conn, "codes", {"columns": CODE_COLUMNS, "rows": THIRD_ROW_FAILS})
    except Exception:
        pass
    assert conn.execute("SELECT COUNT(*) FROM codes").fetchone()[0] == 0


def test_rule31_failure_inside_an_open_transaction_keeps_the_earlier_work():
    """Rule 31: and the caller's earlier uncommitted work is kept"""
    conn = _open_transaction()
    try:
        import_table(conn, "codes", {"columns": CODE_COLUMNS, "rows": THIRD_ROW_FAILS})
    except Exception:
        pass
    assert conn.execute("SELECT line FROM journal").fetchall() == [("draft",)]
    conn.commit()
    assert conn.execute("SELECT line FROM journal").fetchall() == [("draft",)]
