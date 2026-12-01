# task350: Foreign Key Integrity Checker

## Description

Implement check_integrity(conn) -> list[dict] and fix_orphans(conn, action: str = 'delete') -> int. check_integrity inspects every user table (names from sqlite_master of type table, excluding names starting with sqlite_) and every foreign key declared on it (PRAGMA foreign_key_list); for each foreign key it returns a dict with keys table, column, referenced_table, referenced_column, and orphan_rowids, where orphan_rowids is the sorted list of rowids of rows whose referencing value is not NULL and has no matching row in the referenced table; a composite foreign key (several rows of the pragma sharing one id) is reported once with column and referenced_column as the column names joined by commas in sequence order, and a row is an orphan when all its referencing values are non-NULL and no referenced row matches all of them. When the referenced columns are unnamed in the pragma, the referenced table's primary key columns are used in primary key order, one per foreign key column (ValueError when the primary key has fewer columns), and rowid is used when the referenced table has no primary key. The dicts are ordered by table name, then foreign key id. Every identifier read from the pragmas is validated against ^[A-Za-z_][A-Za-z0-9_]*$ before use (ValueError otherwise). fix_orphans applies action 'delete' (delete every orphan row) or 'null' (set the referencing columns of every orphan row to NULL) inside one transaction and returns the number of distinct rows changed (a row that is an orphan under several foreign keys counts once); 'null' raises ValueError without writing when any referencing column is declared NOT NULL; an unknown action raises ValueError. The connection must have no open transaction when fix_orphans is called; otherwise sqlite3.OperationalError is raised before any write and the caller's transaction is left open. Example: orders(user_id REFERENCES users(id)) with an order whose user was deleted gives one dict with orphan_rowids equal to that order's rowid, and fix_orphans(conn) returns 1.

## Reference solution (src/solution.py)

```python
import re

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _q(name) -> str:
    if not isinstance(name, str) or not _IDENT.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def _tables(conn) -> list:
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
    return [r[0] for r in rows]


def _pk_columns(conn, table: str) -> list:
    rows = [row for row in conn.execute(f"PRAGMA table_info({_q(table)})") if row[5]]
    return [row[1] for row in sorted(rows, key=lambda row: row[5])] or ["rowid"]


def _foreign_keys(conn, table: str) -> list:
    groups: dict = {}
    for row in conn.execute(f"PRAGMA foreign_key_list({_q(table)})"):
        fk_id, seq, ref_table, col, ref_col = row[0], row[1], row[2], row[3], row[4]
        groups.setdefault(fk_id, []).append((seq, ref_table, col, ref_col))
    result = []
    for fk_id in sorted(groups):
        parts = sorted(groups[fk_id])
        ref_table = parts[0][1]
        cols = [p[2] for p in parts]
        pks = _pk_columns(conn, ref_table)
        if any(p[3] is None for p in parts) and len(pks) < len(parts):
            raise ValueError(f"primary key of {ref_table!r} has fewer columns than the foreign key")
        ref_cols = [p[3] if p[3] is not None else pks[i] for i, p in enumerate(parts)]
        for name in [ref_table] + cols + ref_cols:
            _q(name)
        result.append((cols, ref_table, ref_cols))
    return result


def _orphans(conn, table: str, cols: list, ref_table: str, ref_cols: list) -> list:
    not_null = " AND ".join(f"t.{_q(c)} IS NOT NULL" for c in cols)
    match = " AND ".join(f"r.{_q(rc)} = t.{_q(c)}" for c, rc in zip(cols, ref_cols))
    sql = (f"SELECT t.rowid FROM {_q(table)} t WHERE {not_null} AND NOT EXISTS "
           f"(SELECT 1 FROM {_q(ref_table)} r WHERE {match}) ORDER BY t.rowid")
    return [r[0] for r in conn.execute(sql)]


def check_integrity(conn) -> list:
    report = []
    for table in _tables(conn):
        for cols, ref_table, ref_cols in _foreign_keys(conn, table):
            report.append({
                "table": table,
                "column": ",".join(cols),
                "referenced_table": ref_table,
                "referenced_column": ",".join(ref_cols),
                "orphan_rowids": _orphans(conn, table, cols, ref_table, ref_cols),
            })
    return report


def fix_orphans(conn, action: str = "delete") -> int:
    if action not in ("delete", "null"):
        raise ValueError(f"unknown action {action!r}")
    report = check_integrity(conn)
    if action == "null":
        for entry in report:
            info = {row[1]: row[3] for row in conn.execute(f"PRAGMA table_info({_q(entry['table'])})")}
            if any(info.get(c) for c in entry["column"].split(",")):
                raise ValueError("cannot null a NOT NULL referencing column")
    changed = set()
    conn.execute("BEGIN")
    try:
        for entry in report:
            if not entry["orphan_rowids"]:
                continue
            placeholders = ", ".join("?" for _ in entry["orphan_rowids"])
            if action == "delete":
                sql = f"DELETE FROM {_q(entry['table'])} WHERE rowid IN ({placeholders})"
            else:
                sets = ", ".join(f"{_q(c)} = NULL" for c in entry["column"].split(","))
                sql = f"UPDATE {_q(entry['table'])} SET {sets} WHERE rowid IN ({placeholders})"
            conn.execute(sql, entry["orphan_rowids"])
            changed.update((entry["table"], rowid) for rowid in entry["orphan_rowids"])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return len(changed)
```

## Full test suite (tests/test_solution.py)

```python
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
```
