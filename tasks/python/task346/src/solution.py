import re
import sqlite3

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_TYPE = re.compile(r"([A-Za-z_][A-Za-z0-9_ ]*(\(\s*[+-]?\d+\s*(,\s*[+-]?\d+\s*)?\))?)?")


def _q(name) -> str:
    if not isinstance(name, str) or not _IDENT.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def _columns(conn, table: str) -> list:
    return [(row[1], row[2]) for row in conn.execute(f"PRAGMA table_info({_q(table)})")]


def export_table(conn, table: str) -> dict:
    columns = _columns(conn, table)
    if not columns:
        raise ValueError(f"table {table!r} does not exist")
    select = ", ".join(_q(name) for name, _ in columns)
    rows = [list(r) for r in conn.execute(f"SELECT {select} FROM {_q(table)} ORDER BY rowid")]
    return {"columns": columns, "rows": rows}


def import_table(conn, table: str, data: dict, mode: str = "append") -> int:
    if mode not in ("append", "replace", "fail"):
        raise ValueError(f"unknown mode {mode!r}")
    columns = [(n, t) for n, t in data["columns"]]
    if not columns:
        raise ValueError("at least one column is required")
    for n, t in columns:
        _q(n)
        if not isinstance(t, str) or not _TYPE.fullmatch(t):
            raise ValueError(f"invalid declared type: {t!r}")
    rows = data["rows"]
    for row in rows:
        if len(row) != len(columns):
            raise ValueError("row length does not match the column count")
    qualified = _q(table)
    col_defs = ", ".join(f"{_q(n)} {t}" if t else _q(n) for n, t in columns)
    existing = _columns(conn, table)
    started = not conn.in_transaction
    conn.execute("BEGIN" if started else "SAVEPOINT import_table")
    try:
        if not existing:
            conn.execute(f"CREATE TABLE {qualified} ({col_defs})")
        elif [n for n, _ in existing] != [n for n, _ in columns]:
            raise ValueError("existing table columns differ from the data")
        elif mode == "fail" and conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
            raise ValueError("table already holds rows")
        elif mode == "replace":
            conn.execute(f"DELETE FROM {qualified}")
        placeholders = ", ".join("?" for _ in columns)
        names = ", ".join(_q(n) for n, _ in columns)
        conn.executemany(f"INSERT INTO {qualified} ({names}) VALUES ({placeholders})", [tuple(r) for r in rows])
        if started:
            conn.commit()
        else:
            conn.execute("RELEASE SAVEPOINT import_table")
    except Exception:
        if started:
            conn.rollback()
        else:
            conn.execute("ROLLBACK TO SAVEPOINT import_table")
            conn.execute("RELEASE SAVEPOINT import_table")
        raise
    return len(rows)


def round_trip(source_conn, dest_conn, table: str) -> int:
    return import_table(dest_conn, table, export_table(source_conn, table), mode="replace")
