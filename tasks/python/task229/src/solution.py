import re
import sqlite3

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _ident(name):
    if not isinstance(name, str) or not _IDENT_RE.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def insert_batch(conn, table, columns, rows, on_error="skip"):
    table_sql = _ident(table)
    if not columns:
        raise ValueError("columns must not be empty")
    column_sql = ", ".join(_ident(c) for c in columns)
    if on_error not in ("skip", "abort"):
        raise ValueError(f"unknown on_error mode: {on_error!r}")
    rows = [tuple(r) for r in rows]
    for index, row in enumerate(rows):
        if len(row) != len(columns):
            raise ValueError(f"row {index} has {len(row)} values, expected {len(columns)}")

    placeholders = ", ".join("?" for _ in columns)
    sql = f"INSERT INTO {table_sql} ({column_sql}) VALUES ({placeholders})"
    result = {"inserted": 0, "failed": []}

    started = not conn.in_transaction
    if started:
        conn.execute("BEGIN")
    conn.execute("SAVEPOINT batch_outer")
    try:
        for index, row in enumerate(rows):
            conn.execute("SAVEPOINT batch_row")
            try:
                conn.execute(sql, row)
            except sqlite3.Error as exc:
                conn.execute("ROLLBACK TO SAVEPOINT batch_row")
                conn.execute("RELEASE SAVEPOINT batch_row")
                if on_error == "abort":
                    raise
                result["failed"].append((index, str(exc)))
            else:
                conn.execute("RELEASE SAVEPOINT batch_row")
                result["inserted"] += 1
    except sqlite3.Error:
        conn.execute("ROLLBACK TO SAVEPOINT batch_outer")
        conn.execute("RELEASE SAVEPOINT batch_outer")
        if started:
            conn.commit()
        raise
    conn.execute("RELEASE SAVEPOINT batch_outer")
    if started:
        conn.commit()
    return result
