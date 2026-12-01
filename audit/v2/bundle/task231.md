# task231: Duplicate Row Merger

## Description

merge_duplicates(conn: sqlite3.Connection, table: str, key_columns: list[str], keep: str = 'max_id') -> dict removes duplicate rows from an existing sqlite3 table that has an integer primary key column named id. Rows form a group when they have equal values in every column of key_columns; groups with a single row are left alone. In each group with two or more rows one row is kept, the one with the largest id when keep is 'max_id' and the one with the smallest id when keep is 'min_id', and the other rows are deleted. Before deleting, every child table is repointed: the function scans every table in sqlite_master and reads PRAGMA foreign_key_list for each one, and for every foreign key whose referenced table is table and whose referenced column is id (or is not named, which means the primary key), every child row whose foreign key column holds a deleted id is updated to hold the kept id of its group, with ids bound as parameters. The function returns {'groups': <number of groups with two or more rows>, 'deleted': <number of rows deleted>, 'remapped': <number of child rows updated>}. The whole operation runs inside one transaction that is committed at the end; if any statement fails the transaction is rolled back and the error propagates, leaving every table unchanged. When the connection already has a transaction open, the operation runs inside a savepoint in that transaction: on success the savepoint is released and the transaction stays open for the caller to commit; on failure only this call's changes are undone and the transaction stays open. Referenced table names in foreign keys are compared case-insensitively, as SQLite does. remapped counts one per child row and foreign key column that was changed. An empty table or a table without duplicates returns {'groups': 0, 'deleted': 0, 'remapped': 0}. table and every name in key_columns must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the function raises ValueError; an empty key_columns list raises ValueError; keep other than 'max_id' or 'min_id' raises ValueError. Example: users(id INTEGER PRIMARY KEY, email TEXT) holds (1, 'a@x'), (2, 'b@x'), (3, 'a@x') and orders(id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id)) holds (10, 1), (11, 3), (12, 2); merge_duplicates(conn, 'users', ['email']) returns {'groups': 1, 'deleted': 1, 'remapped': 1}; afterwards users holds (2, 'b@x') and (3, 'a@x') and orders holds (10, 3), (11, 3), (12, 2). With keep='min_id' the same call keeps user 1, deletes user 3, and changes order 11 to user 1.

## Reference solution (src/solution.py)

```python
import re
import sqlite3

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _ident(name):
    if not isinstance(name, str) or not _IDENT_RE.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def _child_links(conn, table):
    links = []
    names = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
    for child in names:
        for fk in conn.execute(f"PRAGMA foreign_key_list({_ident(child)})"):
            if fk[2].lower() == table.lower() and fk[4] in (None, "id"):
                links.append((_ident(child), _ident(fk[3])))
    return links


def merge_duplicates(conn, table, key_columns, keep="max_id"):
    table_sql = _ident(table)
    if not key_columns:
        raise ValueError("key_columns must not be empty")
    key_sql = ", ".join(_ident(c) for c in key_columns)
    if keep not in ("max_id", "min_id"):
        raise ValueError(f"unknown keep mode: {keep!r}")

    started = not conn.in_transaction
    if started:
        conn.execute("BEGIN")
    else:
        conn.execute("SAVEPOINT merge_duplicates")
    try:
        groups = {}
        for row in conn.execute(f"SELECT id, {key_sql} FROM {table_sql} ORDER BY id"):
            groups.setdefault(tuple(row[1:]), []).append(row[0])
        links = _child_links(conn, table)
        result = {"groups": 0, "deleted": 0, "remapped": 0}
        for ids in groups.values():
            if len(ids) < 2:
                continue
            result["groups"] += 1
            kept = max(ids) if keep == "max_id" else min(ids)
            for old in ids:
                if old == kept:
                    continue
                for child_sql, col_sql in links:
                    cur = conn.execute(
                        f"UPDATE {child_sql} SET {col_sql} = ? WHERE {col_sql} = ?", (kept, old)
                    )
                    result["remapped"] += cur.rowcount
                cur = conn.execute(f"DELETE FROM {table_sql} WHERE id = ?", (old,))
                result["deleted"] += cur.rowcount
        if started:
            conn.commit()
        else:
            conn.execute("RELEASE SAVEPOINT merge_duplicates")
        return result
    except Exception:
        if started:
            conn.rollback()
        else:
            conn.execute("ROLLBACK TO SAVEPOINT merge_duplicates")
            conn.execute("RELEASE SAVEPOINT merge_duplicates")
        raise
```

## Full test suite (tests/test_solution.py)

```python
import sqlite3

import pytest

from src.solution import merge_duplicates

ZERO = {"groups": 0, "deleted": 0, "remapped": 0}


def make_conn(users=((1, "a@x"), (2, "b@x"), (3, "a@x")), orders=((10, 1), (11, 3), (12, 2)),
              foreign_keys=False):
    conn = sqlite3.connect(":memory:")
    if foreign_keys:
        conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
    conn.execute(
        "CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id))"
    )
    conn.executemany("INSERT INTO users VALUES (?, ?)", list(users))
    conn.executemany("INSERT INTO orders VALUES (?, ?)", list(orders))
    conn.commit()
    return conn


def users(conn):
    return conn.execute("SELECT id, email FROM users ORDER BY id").fetchall()


def orders(conn):
    return conn.execute("SELECT id, user_id FROM orders ORDER BY id").fetchall()


def test_worked_example():
    conn = make_conn()
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 1, "deleted": 1, "remapped": 1}
    assert users(conn) == [(2, "b@x"), (3, "a@x")]
    assert orders(conn) == [(10, 3), (11, 3), (12, 2)]


def test_keep_min_id():
    conn = make_conn()
    assert merge_duplicates(conn, "users", ["email"], keep="min_id") == {
        "groups": 1, "deleted": 1, "remapped": 1
    }
    assert users(conn) == [(1, "a@x"), (2, "b@x")]
    assert orders(conn) == [(10, 1), (11, 1), (12, 2)]


def test_empty_table_returns_zero_counts():
    conn = make_conn(users=(), orders=())
    assert merge_duplicates(conn, "users", ["email"]) == ZERO
    assert users(conn) == []
    assert not conn.in_transaction


def test_no_duplicates_changes_nothing():
    conn = make_conn(users=((1, "a"), (2, "b"), (3, "c")))
    assert merge_duplicates(conn, "users", ["email"]) == ZERO
    assert users(conn) == [(1, "a"), (2, "b"), (3, "c")]
    assert orders(conn) == [(10, 1), (11, 3), (12, 2)]


def test_invalid_keep_raises_value_error():
    conn = make_conn()
    with pytest.raises(ValueError):
        merge_duplicates(conn, "users", ["email"], keep="first")
    assert users(conn) == [(1, "a@x"), (2, "b@x"), (3, "a@x")]


def test_injection_in_identifiers_raises_value_error():
    conn = make_conn()
    with pytest.raises(ValueError):
        merge_duplicates(conn, "users; DROP TABLE users", ["email"])
    with pytest.raises(ValueError):
        merge_duplicates(conn, "users", ["email; DROP TABLE orders"])
    assert users(conn) == [(1, "a@x"), (2, "b@x"), (3, "a@x")]
    assert orders(conn) == [(10, 1), (11, 3), (12, 2)]


def test_multi_column_key_only_merges_full_matches():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE p (id INTEGER PRIMARY KEY, email TEXT, region TEXT)")
    conn.executemany(
        "INSERT INTO p VALUES (?, ?, ?)",
        [(1, "a", "eu"), (2, "a", "us"), (3, "a", "eu"), (4, "b", "eu")],
    )
    conn.commit()
    assert merge_duplicates(conn, "p", ["email", "region"]) == {
        "groups": 1, "deleted": 1, "remapped": 0
    }
    assert [r[0] for r in conn.execute("SELECT id FROM p ORDER BY id")] == [2, 3, 4]


def test_group_of_three_keeps_one_and_remaps_all_children():
    conn = make_conn(
        users=((1, "dup"), (2, "dup"), (3, "dup"), (4, "solo")),
        orders=((10, 1), (11, 2), (12, 2), (13, 3), (14, 4)),
    )
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 1, "deleted": 2, "remapped": 3}
    assert users(conn) == [(3, "dup"), (4, "solo")]
    assert orders(conn) == [(10, 3), (11, 3), (12, 3), (13, 3), (14, 4)]


def test_failure_rolls_back_everything():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
    conn.execute(
        "CREATE TABLE profile (id INTEGER PRIMARY KEY, "
        "user_id INTEGER UNIQUE REFERENCES users(id))"
    )
    conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, "a"), (2, "a"), (3, "b"), (4, "b")])
    conn.executemany("INSERT INTO profile VALUES (?, ?)", [(1, 1), (2, 2), (3, 3)])
    conn.commit()
    with pytest.raises(sqlite3.IntegrityError):
        merge_duplicates(conn, "users", ["email"])
    assert users(conn) == [(1, "a"), (2, "a"), (3, "b"), (4, "b")]
    assert conn.execute("SELECT id, user_id FROM profile ORDER BY id").fetchall() == [
        (1, 1), (2, 2), (3, 3)
    ]
    assert not conn.in_transaction


def test_empty_key_columns_raises_value_error():
    conn = make_conn()
    with pytest.raises(ValueError):
        merge_duplicates(conn, "users", [])
    assert users(conn) == [(1, "a@x"), (2, "b@x"), (3, "a@x")]


def test_works_with_foreign_key_enforcement_on():
    conn = make_conn(foreign_keys=True)
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 1, "deleted": 1, "remapped": 1}
    assert users(conn) == [(2, "b@x"), (3, "a@x")]
    assert orders(conn) == [(10, 3), (11, 3), (12, 2)]


def test_two_groups_and_two_child_tables():
    conn = make_conn(
        users=((1, "a"), (2, "b"), (3, "a"), (4, "b"), (5, "c")),
        orders=((10, 1), (11, 2), (12, 5)),
    )
    conn.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, author INTEGER REFERENCES users(id))")
    conn.executemany("INSERT INTO notes VALUES (?, ?)", [(1, 1), (2, 2), (3, 3)])
    conn.execute("CREATE TABLE products (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE lines (id INTEGER PRIMARY KEY, product_id INTEGER REFERENCES products(id))")
    conn.execute("INSERT INTO products VALUES (1)")
    conn.execute("INSERT INTO lines VALUES (1, 1)")
    conn.commit()
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 2, "deleted": 2, "remapped": 4}
    assert conn.execute("SELECT product_id FROM lines").fetchall() == [(1,)]
    assert users(conn) == [(3, "a"), (4, "b"), (5, "c")]
    assert orders(conn) == [(10, 3), (11, 4), (12, 5)]
    assert conn.execute("SELECT id, author FROM notes ORDER BY id").fetchall() == [
        (1, 3), (2, 4), (3, 3)
    ]


def test_duplicate_group_after_a_singleton_group_is_still_merged():
    conn = make_conn(users=((1, "solo@x"), (2, "d@x"), (3, "d@x")), orders=((10, 3),))
    result = merge_duplicates(conn, "users", ["email"])
    assert result["groups"] == 1 and result["deleted"] == 1
    assert users(conn) == [(1, "solo@x"), (3, "d@x")]
    assert orders(conn) == [(10, 3)]


def test_failure_inside_a_caller_transaction_undoes_only_the_merge():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
    conn.execute("CREATE TABLE profile (id INTEGER PRIMARY KEY, user_id INTEGER UNIQUE REFERENCES users(id))")
    conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, "a"), (2, "a")])
    conn.executemany("INSERT INTO profile VALUES (?, ?)", [(1, 1), (2, 2)])
    conn.commit()
    conn.execute("INSERT INTO users VALUES (7, 'seven')")
    assert conn.in_transaction
    with pytest.raises(sqlite3.IntegrityError):
        merge_duplicates(conn, "users", ["email"])
    assert conn.in_transaction
    assert users(conn) == [(1, "a"), (2, "a"), (7, "seven")]
    assert conn.execute("SELECT id, user_id FROM profile ORDER BY id").fetchall() == [(1, 1), (2, 2)]
    conn.rollback()


def test_success_inside_a_caller_transaction_leaves_it_open():
    conn = make_conn()
    conn.execute("INSERT INTO users VALUES (7, 'seven')")
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 1, "deleted": 1, "remapped": 1}
    assert conn.in_transaction
    conn.commit()
    assert users(conn) == [(2, "b@x"), (3, "a@x"), (7, "seven")]


def test_referenced_table_name_is_matched_case_insensitively():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
    conn.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, owner INTEGER REFERENCES USERS(id))")
    conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, "a"), (2, "a")])
    conn.executemany("INSERT INTO notes VALUES (?, ?)", [(1, 1), (2, 2)])
    conn.commit()
    assert merge_duplicates(conn, "users", ["email"]) == {"groups": 1, "deleted": 1, "remapped": 1}
    assert conn.execute("SELECT id, owner FROM notes ORDER BY id").fetchall() == [(1, 2), (2, 2)]
```
