import sqlite3

import pytest

from src.solution import SummaryTable


def _sales(rows=()):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE sales (region TEXT, amount REAL)")
    conn.executemany("INSERT INTO sales VALUES (?, ?)", list(rows))
    conn.commit()
    return conn, SummaryTable(conn, "sales", "region", "amount")


def test_rule01_existing_names_outside_the_pattern_raise_value_error():
    """Rule 1: All three identifiers are validated against ^[A-Za-z_][A-Za-z0-9_]*$ (ValueError otherwise)"""
    conn = sqlite3.connect(":memory:")
    conn.execute('CREATE TABLE "daily sales" (region TEXT, amount REAL)')
    conn.execute('CREATE TABLE sales ("region-code" TEXT, "2nd_amount" REAL, region TEXT, amount REAL)')
    conn.commit()
    with pytest.raises(ValueError):
        SummaryTable(conn, "daily sales", "region", "amount")
    with pytest.raises(ValueError):
        SummaryTable(conn, "sales", "region-code", "amount")
    with pytest.raises(ValueError):
        SummaryTable(conn, "sales", "region", "2nd_amount")


def test_rule02_names_that_are_sql_keywords_work():
    """Rule 2: and rendered inside double quotes"""
    conn = sqlite3.connect(":memory:")
    conn.execute('CREATE TABLE "order" ("group" TEXT, "values" REAL)')
    conn.commit()
    s = SummaryTable(conn, "order", "group", "values")
    s.record("x", 2.0)
    s.record("x", 3.0)
    assert s.get("x") == (5.0, 2)
    assert s.rebuild() == 1
    assert s.get("x") == (5.0, 2)


def test_rule06_second_object_keeps_the_existing_summary_table():
    """Rule 6: if absent"""
    conn, first = _sales()
    first.record("north", 4.0)
    second = SummaryTable(conn, "sales", "region", "amount")
    assert second.get("north") == (4.0, 1)


def test_rule08_declared_types_and_constraints_of_the_summary_columns():
    """Rule 8: TEXT PRIMARY KEY [...] REAL NOT NULL [...] INTEGER NOT NULL"""
    conn, s = _sales()
    info = {row[1]: row for row in conn.execute("PRAGMA table_info(sales_summary)")}
    assert info["group_key"][2].upper() == "TEXT" and info["group_key"][5] == 1
    assert info["total"][2].upper() == "REAL" and info["total"][3] == 1
    assert info["count"][2].upper() == "INTEGER" and info["count"][3] == 1


def test_rule12_null_group_key_becomes_the_str_of_none():
    """Rule 12: group keys converted with str"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (g TEXT, v REAL)")
    conn.executemany("INSERT INTO t VALUES (?, ?)", [(None, 2.0), ("k", 1.0), (None, 3.0)])
    conn.commit()
    s = SummaryTable(conn, "t", "g", "v")
    s.rebuild()
    assert s.get("None") == (5.0, 2)
    assert s.get("k") == (1.0, 1)


def test_rule15_keys_with_the_same_str_are_merged():
    """Rule 15: groups whose keys convert to the same str are merged into one summary row"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (g, v REAL)")
    conn.executemany("INSERT INTO t VALUES (?, ?)", [(7, 1.5), ("7", 2.5), (7, 4.0), ("x", 1.0)])
    conn.commit()
    s = SummaryTable(conn, "t", "g", "v")
    s.rebuild()
    assert s.get("7") == (8.0, 3)
    assert s.get("x") == (1.0, 1)


def test_rule19_non_number_value_raises_type_error():
    """Rule 19: a non-number value [...] raises TypeError"""
    conn, s = _sales()
    for value in ("7.5", None, [1.0]):
        with pytest.raises(TypeError):
            s.record("a", value)


def test_rule20_bool_value_raises_type_error():
    """Rule 20: (bool included)"""
    conn, s = _sales()
    for value in (False, True):
        with pytest.raises(TypeError):
            s.record("a", value)


def test_rule21_non_str_group_key_raises_value_error():
    """Rule 21: a non-str group_key raises ValueError"""
    conn, s = _sales()
    for key in (7, None, b"a"):
        with pytest.raises(ValueError):
            s.record(key, 1.0)


def test_rule30_verify_is_false_when_the_summary_differs_from_the_source():
    """Rule 30: verify() -> bool compares the stored summary with a fresh aggregation of the source"""
    conn, s = _sales([("n", 2.0), ("n", 3.0), ("s", 4.0)])
    s.rebuild()
    assert s.verify() is True
    conn.execute("UPDATE sales SET amount = 9.0 WHERE region = 's'")
    conn.commit()
    assert s.verify() is False
    s.rebuild()
    conn.execute("DELETE FROM sales WHERE region = 's'")
    conn.commit()
    assert s.verify() is False
    s.rebuild()
    conn.execute("UPDATE sales_summary SET count = count + 1 WHERE group_key = 'n'")
    conn.commit()
    assert s.verify() is False


def test_rule31_verify_compares_totals_within_1e_9():
    """Rule 31: comparing totals within 1e-9"""
    conn, s = _sales([("n", 2.0), ("n", 0.5)])
    s.rebuild()
    conn.execute("UPDATE sales_summary SET total = total + 1e-11")
    conn.commit()
    assert s.verify() is True
    conn.execute("UPDATE sales_summary SET total = total + 1e-7")
    conn.commit()
    assert s.verify() is False


def test_rule34_successful_calls_leave_the_caller_transaction_open():
    """Rule 34: on success the savepoint is released and the transaction stays open for the caller to commit"""
    conn, s = _sales([("e", 1.0)])
    s.rebuild()
    first = s.record("e", 2.0)
    conn.execute("INSERT INTO sales VALUES ('caller', 7.0)")
    assert conn.in_transaction
    s.remove(first)
    assert conn.in_transaction
    s.rebuild()
    assert conn.in_transaction
    s.record("w", 1.0)
    assert conn.in_transaction
    conn.rollback()
    assert conn.execute("SELECT COUNT(*) FROM sales WHERE region = 'caller'").fetchone()[0] == 0


def test_rule35_failed_call_inside_a_caller_transaction_undoes_its_own_changes():
    """Rule 35: on failure only this call's changes are undone"""
    conn, s = _sales([("e", 1.0)])
    s.rebuild()
    first = s.record("e", 2.0)
    conn.execute("INSERT INTO sales VALUES ('caller', 7.0)")
    conn.execute("DROP TABLE sales_summary")
    # The test does not ask that these calls fail. When a call does fail, its
    # own change of the source table must be undone.
    failed = False
    try:
        s.remove(first)
    except Exception:
        failed = True
    if failed:
        assert conn.execute("SELECT COUNT(*) FROM sales WHERE rowid = ?", (first,)).fetchone()[0] == 1
    failed = False
    try:
        s.record("n", 3.0)
    except Exception:
        failed = True
    if failed:
        assert conn.execute("SELECT COUNT(*) FROM sales WHERE region = 'n'").fetchone()[0] == 0
    conn.rollback()


def test_rule37_constructor_inside_a_caller_transaction_leaves_it_open():
    """Rule 37: The constructor creates its tables and commits only when the connection had no transaction open; inside a caller transaction it leaves that transaction open"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE sales (region TEXT, amount REAL)")
    conn.commit()
    conn.execute("INSERT INTO sales VALUES ('caller', 7.0)")
    assert conn.in_transaction
    SummaryTable(conn, "sales", "region", "amount")
    assert conn.in_transaction
    conn.rollback()
    assert conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0] == 0
