# task354: Schema Introspection Report

## Description

Implement describe_schema(conn) -> dict, diff_schema(conn_a, conn_b) -> dict, and to_markdown(schema: dict) -> str. describe_schema maps every user table (type table in sqlite_master, name not starting with sqlite_, sorted by name) to a dict with 'columns': list of (name, type, notnull as bool, default value as stored, pk as int) from PRAGMA table_info in column order; 'indexes': sorted list of (index name, unique as bool, list of column names from PRAGMA index_info in sequence order) from PRAGMA index_list; and 'foreign_keys': list of (column, referenced table, referenced column) from PRAGMA foreign_key_list ordered by id then seq, with a None referenced column left as None. Every name read from the pragmas is validated against ^[A-Za-z_][A-Za-z0-9_]*$ before it is used in another pragma (ValueError otherwise). diff_schema returns {'added_tables': sorted names only in b, 'removed_tables': sorted names only in a, 'changed_tables': sorted names present in both whose descriptions differ}. to_markdown renders, for each table in order, a line '## <table>' followed by one line per column '- <name> <type>' with ' NOT NULL' appended when notnull, ' PRIMARY KEY' appended when pk is nonzero, and ' DEFAULT <value>' appended when the default is not None, then a blank line; tables are separated only by that blank line and the result has no trailing newline. Example: a database with users(id INTEGER PRIMARY KEY, email TEXT UNIQUE) describes one table whose columns are [('id', 'INTEGER', False, None, 1), ('email', 'TEXT', False, None, 0)], whose indexes hold one unique index on ['email'], and whose foreign_keys list is empty.

## Reference solution (src/solution.py)

```python
import re

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _check(name) -> str:
    if not isinstance(name, str) or not _IDENT.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return name


def _q(name: str) -> str:
    return '"' + _check(name) + '"'


def _tables(conn) -> list:
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")
    return [_check(r[0]) for r in rows if not r[0].startswith("sqlite_")]


def _describe_table(conn, table: str) -> dict:
    columns = [(r[1], r[2], bool(r[3]), r[4], r[5]) for r in conn.execute(f"PRAGMA table_info({_q(table)})")]
    indexes = []
    for row in conn.execute(f"PRAGMA index_list({_q(table)})"):
        name, unique = _check(row[1]), bool(row[2])
        cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[0])]
        indexes.append((name, unique, cols))
    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
    return {"columns": columns, "indexes": sorted(indexes), "foreign_keys": fks}


def describe_schema(conn) -> dict:
    return {table: _describe_table(conn, table) for table in _tables(conn)}


def diff_schema(conn_a, conn_b) -> dict:
    a, b = describe_schema(conn_a), describe_schema(conn_b)
    return {
        "added_tables": sorted(t for t in b if t not in a),
        "removed_tables": sorted(t for t in a if t not in b),
        "changed_tables": sorted(t for t in a if t in b and a[t] != b[t]),
    }


def to_markdown(schema: dict) -> str:
    blocks = []
    for table, info in schema.items():
        lines = [f"## {table}"]
        for name, type_, notnull, default, pk in info["columns"]:
            line = f"- {name} {type_}"
            if notnull:
                line += " NOT NULL"
            if pk:
                line += " PRIMARY KEY"
            if default is not None:
                line += f" DEFAULT {default}"
            lines.append(line)
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)
```

## Full test suite (tests/test_solution.py)

```python
import sqlite3

import pytest

from src.solution import describe_schema, diff_schema, to_markdown


def users_db(extra=""):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT UNIQUE)")
    if extra:
        conn.execute(extra)
    conn.commit()
    return conn


def test_worked_example():
    schema = describe_schema(users_db())
    assert list(schema) == ["users"]
    assert schema["users"]["columns"] == [("id", "INTEGER", False, None, 1), ("email", "TEXT", False, None, 0)]
    assert len(schema["users"]["indexes"]) == 1
    name, unique, cols = schema["users"]["indexes"][0]
    assert unique is True and cols == ["email"]
    assert schema["users"]["foreign_keys"] == []


def test_not_null_and_default_and_explicit_index():
    conn = users_db("CREATE TABLE items (id INTEGER PRIMARY KEY, qty INTEGER NOT NULL DEFAULT 0, note TEXT DEFAULT 'x')")
    conn.execute("CREATE INDEX items_qty ON items (qty, id)")
    schema = describe_schema(conn)
    assert schema["items"]["columns"][1] == ("qty", "INTEGER", True, "0", 0)
    assert schema["items"]["columns"][2] == ("note", "TEXT", False, "'x'", 0)
    assert schema["items"]["indexes"] == [("items_qty", False, ["qty", "id"])]


def test_empty_database_and_internal_tables_hidden():
    conn = sqlite3.connect(":memory:")
    assert describe_schema(conn) == {}
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY AUTOINCREMENT)")
    conn.execute("INSERT INTO t DEFAULT VALUES")
    assert list(describe_schema(conn)) == ["t"]


def test_foreign_keys_ordered_and_unnamed_reference():
    conn = users_db("CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), owner INTEGER REFERENCES users)")
    fks = describe_schema(conn)["orders"]["foreign_keys"]
    assert fks == [("owner", "users", None), ("user_id", "users", "id")] or fks == [("user_id", "users", "id"), ("owner", "users", None)]
    assert len(fks) == 2


def test_diff_added_removed_and_changed():
    a = users_db("CREATE TABLE gone (x INTEGER)")
    b = users_db("CREATE TABLE fresh (y INTEGER)")
    b.execute("ALTER TABLE users ADD COLUMN name TEXT")
    b.commit()
    assert diff_schema(a, b) == {"added_tables": ["fresh"], "removed_tables": ["gone"], "changed_tables": ["users"]}
    assert diff_schema(a, a) == {"added_tables": [], "removed_tables": [], "changed_tables": []}


def test_to_markdown_format():
    conn = users_db("CREATE TABLE items (qty INTEGER NOT NULL DEFAULT 0)")
    text = to_markdown(describe_schema(conn))
    assert text == "## items\n- qty INTEGER NOT NULL DEFAULT 0\n\n## users\n- id INTEGER PRIMARY KEY\n- email TEXT"


def test_to_markdown_empty_schema():
    assert to_markdown({}) == ""


def test_tables_sorted_by_name():
    conn = sqlite3.connect(":memory:")
    for name in ("zeta", "alpha", "Mid"):
        conn.execute(f"CREATE TABLE {name} (id INTEGER)")
    assert list(describe_schema(conn)) == ["Mid", "alpha", "zeta"]


def test_composite_primary_key_reports_positions():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE p (a INTEGER, b INTEGER, c TEXT, PRIMARY KEY (b, a))")
    cols = describe_schema(conn)["p"]["columns"]
    assert [(c[0], c[4]) for c in cols] == [("a", 2), ("b", 1), ("c", 0)]


def test_index_change_counts_as_changed_table():
    a = users_db()
    b = users_db()
    b.execute("CREATE INDEX users_email_idx ON users (email)")
    assert diff_schema(a, b)["changed_tables"] == ["users"]


def test_unique_flag_false_for_plain_index():
    conn = users_db("CREATE TABLE t (v TEXT)")
    conn.execute("CREATE INDEX t_v ON t (v)")
    assert describe_schema(conn)["t"]["indexes"] == [("t_v", False, ["v"])]


def test_foreign_keys_ordered_by_id_then_seq():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE a (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE b (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE child (id INTEGER PRIMARY KEY, a_id INTEGER, b_id INTEGER, "
                 "FOREIGN KEY (a_id) REFERENCES a (id), FOREIGN KEY (b_id) REFERENCES b (id))")
    rows = conn.execute("PRAGMA foreign_key_list(child)").fetchall()
    expected = [(r[3], r[2], r[4]) for r in sorted(rows, key=lambda r: (r[0], r[1]))]
    assert describe_schema(conn)["child"]["foreign_keys"] == expected
    assert sorted(expected) == [("a_id", "a", "id"), ("b_id", "b", "id")]


def test_table_named_sqlitex_is_a_user_table():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE sqliteX (id INTEGER)")
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY AUTOINCREMENT)")
    conn.execute("INSERT INTO t DEFAULT VALUES")
    assert list(describe_schema(conn)) == ["sqliteX", "t"]


def test_invalid_table_or_index_name_raises_value_error():
    conn = sqlite3.connect(":memory:")
    conn.execute('CREATE TABLE "bad name" (id INTEGER)')
    with pytest.raises(ValueError):
        describe_schema(conn)
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (v TEXT)")
    conn.execute('CREATE INDEX "bad idx" ON t (v)')
    with pytest.raises(ValueError):
        describe_schema(conn)
```
