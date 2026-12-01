import sqlite3

import pytest

from src.solution import SummaryTable


def make(rows=()):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE sales (region TEXT, amount REAL)")
    conn.executemany("INSERT INTO sales VALUES (?, ?)", list(rows))
    conn.commit()
    return conn, SummaryTable(conn, "sales", "region", "amount")


def test_worked_example():
    conn, s = make()
    first = s.record("a", 1.5)
    s.record("a", 2.5)
    assert s.get("a") == (4.0, 2)
    assert s.remove(first) is True
    assert s.get("a") == (2.5, 1)
    assert s.remove(first + 1) is True
    with pytest.raises(KeyError):
        s.get("a")
    assert s.verify() is True


def test_invalid_identifiers_and_missing_source():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE sales (region TEXT, amount REAL)")
    with pytest.raises(ValueError):
        SummaryTable(conn, "sales; DROP", "region", "amount")
    with pytest.raises(ValueError):
        SummaryTable(conn, "missing", "region", "amount")
    with pytest.raises(ValueError):
        SummaryTable(conn, "sales", "nope", "amount")


def test_remove_unknown_rowid_returns_false_without_change():
    conn, s = make()
    s.record("a", 1)
    assert s.remove(999) is False
    assert s.get("a") == (1.0, 1)


def test_summary_table_name_and_schema():
    conn, s = make()
    cols = [r[1] for r in conn.execute("PRAGMA table_info(sales_summary)")]
    assert cols == ["group_key", "total", "count"]


def test_rebuild_on_empty_source_clears_summary():
    conn, s = make()
    s.record("x", 1)
    conn.execute("DELETE FROM sales")
    conn.commit()
    assert s.rebuild() == 0
    with pytest.raises(KeyError):
        s.get("x")


def test_group_keys_from_rebuild_are_strings():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (g INTEGER, v REAL)")
    conn.executemany("INSERT INTO t VALUES (?, ?)", [(1, 2.0), (1, 3.0)])
    conn.commit()
    s = SummaryTable(conn, "t", "g", "v")
    s.rebuild()
    assert s.get("1") == (5.0, 2)


def test_identifiers_must_be_str():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE sales (region TEXT, amount REAL)")
    with pytest.raises(ValueError):
        SummaryTable(conn, 3, "region", "amount")
    with pytest.raises(ValueError):
        SummaryTable(conn, "sales", None, "amount")


def test_null_values_are_ignored_by_rebuild_verify_and_remove():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE s (g TEXT, v REAL)")
    conn.executemany("INSERT INTO s VALUES (?, ?)", [("a", None), ("b", 1.0), ("b", None)])
    conn.commit()
    st = SummaryTable(conn, "s", "g", "v")
    assert st.rebuild() == 1
    assert st.get("b") == (1.0, 1)
    with pytest.raises(KeyError):
        st.get("a")
    assert st.verify() is True
    null_rowid = conn.execute("SELECT rowid FROM s WHERE g = 'b' AND v IS NULL").fetchone()[0]
    assert st.remove(null_rowid) is True
    assert st.get("b") == (1.0, 1) and st.verify() is True


def test_rebuild_reads_the_source_inside_its_transaction(tmp_path):
    path = str(tmp_path / "s.db")
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE sales (region TEXT, amount REAL)")
    conn.execute("INSERT INTO sales VALUES ('a', 1.0)")
    conn.commit()
    st = SummaryTable(conn, "sales", "region", "amount")
    other = sqlite3.connect(path)

    def on_statement(sql):
        if sql.strip().upper().startswith("BEGIN"):
            other.execute("INSERT INTO sales VALUES ('a', 2.0)")
            other.commit()

    conn.set_trace_callback(on_statement)
    assert st.rebuild() == 1
    conn.set_trace_callback(None)
    assert st.get("a") == (3.0, 2)
    assert st.verify() is True


def test_failures_inside_and_outside_a_caller_transaction_undo_only_the_call():
    conn, s = make([("a", 1.0)])
    s.rebuild()
    first = s.record("b", 2.0)
    conn.execute("INSERT INTO sales VALUES ('keep', 5.0)")
    conn.execute("DROP TABLE sales_summary")
    with pytest.raises(sqlite3.OperationalError):
        s.rebuild()
    assert conn.in_transaction
    with pytest.raises(sqlite3.OperationalError):
        s.remove(first)
    assert conn.in_transaction
    assert conn.execute("SELECT COUNT(*) FROM sales WHERE region = 'keep'").fetchone() == (1,)
    conn.rollback()
    assert s.remove(first) is True
    conn.execute("INSERT INTO sales VALUES ('later', 1.0)")
    assert s.remove(99999) is False
    conn.commit()
    conn.execute("DROP TABLE sales_summary")
    with pytest.raises(sqlite3.OperationalError):
        s.rebuild()
    assert not conn.in_transaction
