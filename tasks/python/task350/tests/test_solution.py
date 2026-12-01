import sqlite3

import pytest

from src.solution import check_integrity, fix_orphans


def make_conn(not_null=False):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
    nn = "NOT NULL" if not_null else ""
    conn.execute(f"CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER {nn} REFERENCES users(id))")
    conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, "a"), (2, "b")])
    rows = [(10, 1), (11, 2), (12, 3)] + ([] if not_null else [(13, None)])
    conn.executemany("INSERT INTO orders VALUES (?, ?)", rows)
    conn.commit()
    return conn


def test_worked_example():
    conn = make_conn()
    report = check_integrity(conn)
    assert report == [{"table": "orders", "column": "user_id", "referenced_table": "users",
                       "referenced_column": "id", "orphan_rowids": [12]}]
    assert fix_orphans(conn) == 1
    assert check_integrity(conn)[0]["orphan_rowids"] == []


def test_null_references_are_not_orphans_and_clean_database_reports_empty_lists():
    conn = make_conn()
    conn.execute("DELETE FROM orders WHERE id = 12")
    conn.commit()
    assert check_integrity(conn)[0]["orphan_rowids"] == []


def test_unknown_action_raises_value_error():
    with pytest.raises(ValueError):
        fix_orphans(make_conn(), "purge")


def test_null_action_sets_reference_to_null():
    conn = make_conn()
    assert fix_orphans(conn, "null") == 1
    assert conn.execute("SELECT user_id FROM orders WHERE id = 12").fetchone() == (None,)
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 4


def test_null_action_refuses_not_null_column_without_writing():
    conn = make_conn(not_null=True)
    with pytest.raises(ValueError):
        fix_orphans(conn, "null")
    assert conn.execute("SELECT user_id FROM orders WHERE id = 12").fetchone() == (3,)


def test_no_foreign_keys_gives_empty_report():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE plain (x INTEGER)")
    assert check_integrity(conn) == []
    assert fix_orphans(conn) == 0


def test_composite_foreign_key_reported_once():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE p (a INTEGER, b INTEGER, PRIMARY KEY(a, b))")
    conn.execute("CREATE TABLE c (id INTEGER PRIMARY KEY, pa INTEGER, pb INTEGER, FOREIGN KEY(pa, pb) REFERENCES p(a, b))")
    conn.execute("INSERT INTO p VALUES (1, 1)")
    conn.executemany("INSERT INTO c VALUES (?, ?, ?)", [(1, 1, 1), (2, 1, 2), (3, None, 5)])
    conn.commit()
    report = check_integrity(conn)
    assert report == [{"table": "c", "column": "pa,pb", "referenced_table": "p",
                       "referenced_column": "a,b", "orphan_rowids": [2]}]
    assert fix_orphans(conn, "null") == 1
    assert conn.execute("SELECT pa, pb FROM c WHERE id = 2").fetchone() == (None, None)


def test_unnamed_referenced_column_uses_primary_key():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE parent (pid INTEGER PRIMARY KEY, name TEXT)")
    conn.execute("CREATE TABLE child (id INTEGER PRIMARY KEY, parent_ref INTEGER REFERENCES parent)")
    conn.execute("INSERT INTO parent VALUES (1, 'x')")
    conn.executemany("INSERT INTO child VALUES (?, ?)", [(1, 1), (2, 9)])
    conn.commit()
    report = check_integrity(conn)
    assert report[0]["referenced_column"] == "pid"
    assert report[0]["orphan_rowids"] == [2]


def test_multiple_tables_ordered_by_name_and_fix_counts_all():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE u (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE b (id INTEGER PRIMARY KEY, uid INTEGER REFERENCES u(id))")
    conn.execute("CREATE TABLE a (id INTEGER PRIMARY KEY, uid INTEGER REFERENCES u(id))")
    conn.executemany("INSERT INTO a VALUES (?, ?)", [(1, 5), (2, 6)])
    conn.executemany("INSERT INTO b VALUES (?, ?)", [(1, 7)])
    conn.commit()
    report = check_integrity(conn)
    assert [r["table"] for r in report] == ["a", "b"]
    assert fix_orphans(conn) == 3
    assert conn.execute("SELECT COUNT(*) FROM a").fetchone()[0] + conn.execute("SELECT COUNT(*) FROM b").fetchone()[0] == 0


def test_fix_is_committed_for_other_connections(tmp_path):
    path = str(tmp_path / "fk.db")
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE u (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE o (id INTEGER PRIMARY KEY, uid INTEGER REFERENCES u(id))")
    conn.execute("INSERT INTO o VALUES (1, 42)")
    conn.commit()
    assert fix_orphans(conn) == 1
    assert sqlite3.connect(path).execute("SELECT COUNT(*) FROM o").fetchone()[0] == 0


def test_orphan_rowids_are_sorted():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE u (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE o (id INTEGER PRIMARY KEY, uid INTEGER REFERENCES u(id))")
    conn.executemany("INSERT INTO o VALUES (?, ?)", [(9, 1), (3, 1), (5, 1)])
    conn.commit()
    assert check_integrity(conn)[0]["orphan_rowids"] == [3, 5, 9]


def test_unnamed_reference_to_table_without_primary_key_uses_rowid():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE p (v TEXT)")
    conn.execute("CREATE TABLE c (id INTEGER PRIMARY KEY, pref INTEGER REFERENCES p)")
    conn.execute("INSERT INTO p VALUES ('x')")
    conn.executemany("INSERT INTO c VALUES (?, ?)", [(1, 1), (2, 5)])
    conn.commit()
    report = check_integrity(conn)
    assert report[0]["referenced_column"] == "rowid"
    assert report[0]["orphan_rowids"] == [2]


def test_fix_skips_foreign_keys_without_orphans():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE u (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE clean (id INTEGER PRIMARY KEY, uid INTEGER REFERENCES u(id))")
    conn.execute("CREATE TABLE dirty (id INTEGER PRIMARY KEY, uid INTEGER REFERENCES u(id))")
    conn.execute("INSERT INTO u VALUES (1)")
    conn.execute("INSERT INTO clean VALUES (1, 1)")
    conn.execute("INSERT INTO dirty VALUES (1, 2)")
    conn.commit()
    assert fix_orphans(conn) == 1
    assert conn.execute("SELECT COUNT(*) FROM clean").fetchone()[0] == 1


def test_failed_fix_is_rolled_back():
    conn = make_conn()
    conn.execute("CREATE TRIGGER no_delete BEFORE DELETE ON orders BEGIN SELECT RAISE(ABORT, 'locked'); END;")
    conn.commit()
    with pytest.raises(sqlite3.Error):
        fix_orphans(conn)
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 4


def test_table_name_that_fails_validation_raises_value_error():
    conn = sqlite3.connect(":memory:")
    conn.execute('CREATE TABLE "bad name" (id INTEGER PRIMARY KEY)')
    conn.commit()
    with pytest.raises(ValueError):
        check_integrity(conn)


def test_composite_key_columns_keep_declaration_order():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE parent (p1 INTEGER, p2 INTEGER, PRIMARY KEY (p1, p2))")
    conn.execute("CREATE TABLE child (id INTEGER PRIMARY KEY, zc INTEGER, ac INTEGER, "
                 "FOREIGN KEY (zc, ac) REFERENCES parent (p1, p2))")
    conn.execute("INSERT INTO parent VALUES (1, 2)")
    conn.execute("INSERT INTO child VALUES (10, 1, 2)")
    conn.execute("INSERT INTO child VALUES (11, 2, 1)")
    conn.commit()
    report = check_integrity(conn)
    assert len(report) == 1
    assert report[0]["column"] == "zc,ac"
    assert report[0]["referenced_column"] == "p1,p2"
    assert report[0]["orphan_rowids"] == [11]


def test_unnamed_composite_reference_uses_primary_key_columns_in_order():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE p (a INTEGER, b INTEGER, PRIMARY KEY (a, b))")
    conn.execute("CREATE TABLE ch (id INTEGER PRIMARY KEY, pa INTEGER, pb INTEGER, FOREIGN KEY (pa, pb) REFERENCES p)")
    conn.execute("INSERT INTO p VALUES (1, 2)")
    conn.executemany("INSERT INTO ch VALUES (?, ?, ?)", [(1, 1, 2), (2, 2, 1), (3, 1, 1)])
    conn.commit()
    report = check_integrity(conn)
    assert report[0]["referenced_column"] == "a,b"
    assert report[0]["orphan_rowids"] == [2, 3]


def test_row_orphaned_under_two_foreign_keys_counts_once():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE u (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE o (id INTEGER PRIMARY KEY, u1 INTEGER REFERENCES u(id), u2 INTEGER REFERENCES u(id))")
    conn.execute("INSERT INTO o VALUES (1, 5, 6)")
    conn.commit()
    assert fix_orphans(conn, "null") == 1
    assert conn.execute("SELECT u1, u2 FROM o").fetchall() == [(None, None)]


def test_open_caller_transaction_raises_before_any_write_and_is_kept():
    conn = make_conn()
    conn.execute("INSERT INTO users VALUES (3, 'c')")
    assert conn.in_transaction
    with pytest.raises(sqlite3.OperationalError):
        fix_orphans(conn)
    assert conn.in_transaction
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 4
    assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 3


def test_named_composite_reference_does_not_need_a_composite_primary_key():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE p (a INTEGER PRIMARY KEY, b INTEGER, UNIQUE (a, b))")
    conn.execute("CREATE TABLE c (id INTEGER PRIMARY KEY, pa INTEGER, pb INTEGER, FOREIGN KEY(pa, pb) REFERENCES p(a, b))")
    conn.execute("INSERT INTO p VALUES (1, 1)")
    conn.executemany("INSERT INTO c VALUES (?, ?, ?)", [(1, 1, 1), (2, 1, 2)])
    conn.commit()
    report = check_integrity(conn)
    assert report[0]["referenced_column"] == "a,b"
    assert report[0]["orphan_rowids"] == [2]


def test_table_named_sqlitex_is_a_user_table():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE sqliteX (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id))")
    conn.execute("INSERT INTO sqliteX VALUES (1, 42)")
    conn.commit()
    report = check_integrity(conn)
    assert [r["table"] for r in report] == ["sqliteX"]
    assert report[0]["orphan_rowids"] == [1]
