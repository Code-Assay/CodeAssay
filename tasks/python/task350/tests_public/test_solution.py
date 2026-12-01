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


def test_null_references_are_not_orphans_and_clean_database_reports_empty_lists():
    conn = make_conn()
    conn.execute("DELETE FROM orders WHERE id = 12")
    conn.commit()
    assert check_integrity(conn)[0]["orphan_rowids"] == []


def test_null_action_sets_reference_to_null():
    conn = make_conn()
    assert fix_orphans(conn, "null") == 1
    assert conn.execute("SELECT user_id FROM orders WHERE id = 12").fetchone() == (None,)
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 4


def test_no_foreign_keys_gives_empty_report():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE plain (x INTEGER)")
    assert check_integrity(conn) == []
    assert fix_orphans(conn) == 0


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


def test_fix_is_committed_for_other_connections(tmp_path):
    path = str(tmp_path / "fk.db")
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE u (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE o (id INTEGER PRIMARY KEY, uid INTEGER REFERENCES u(id))")
    conn.execute("INSERT INTO o VALUES (1, 42)")
    conn.commit()
    assert fix_orphans(conn) == 1
    assert sqlite3.connect(path).execute("SELECT COUNT(*) FROM o").fetchone()[0] == 0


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


def test_failed_fix_is_rolled_back():
    conn = make_conn()
    conn.execute("CREATE TRIGGER no_delete BEFORE DELETE ON orders BEGIN SELECT RAISE(ABORT, 'locked'); END;")
    conn.commit()
    with pytest.raises(sqlite3.Error):
        fix_orphans(conn)
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 4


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


def test_row_orphaned_under_two_foreign_keys_counts_once():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE u (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE o (id INTEGER PRIMARY KEY, u1 INTEGER REFERENCES u(id), u2 INTEGER REFERENCES u(id))")
    conn.execute("INSERT INTO o VALUES (1, 5, 6)")
    conn.commit()
    assert fix_orphans(conn, "null") == 1
    assert conn.execute("SELECT u1, u2 FROM o").fetchall() == [(None, None)]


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
