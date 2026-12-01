import re
import sqlite3

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _ident(name):
    if not isinstance(name, str) or not _IDENT_RE.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def _columns(conn, table):
    exists = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)
    ).fetchone()
    if exists is None:
        raise ValueError(f"unknown table: {table!r}")
    return [row[1] for row in conn.execute(f"PRAGMA table_info({_ident(table)})")]


def fetch_page(conn, table, order_col, page_size, after=None):
    table_sql = _ident(table)
    col_sql = _ident(order_col)
    columns = _columns(conn, table)
    if order_col not in columns:
        raise ValueError(f"unknown column: {order_col!r}")
    if isinstance(page_size, bool) or not isinstance(page_size, int) or page_size < 1:
        raise ValueError("page_size must be at least 1")

    select_cols = ", ".join(_ident(c) for c in columns)
    sql = f"SELECT rowid, {select_cols} FROM {table_sql}"
    params = []
    if after is not None:
        after_value, after_rowid = after
        if after_value is None:
            # NULL sorts first: continue past the NULL row, then every non-NULL row.
            sql += f" WHERE ({col_sql} IS NULL AND rowid > ?) OR {col_sql} IS NOT NULL"
            params.append(after_rowid)
        else:
            sql += f" WHERE {col_sql} > ? OR ({col_sql} = ? AND rowid > ?)"
            params.extend([after_value, after_value, after_rowid])
    sql += f" ORDER BY {col_sql} ASC, rowid ASC LIMIT ?"
    params.append(page_size)

    fetched = conn.execute(sql, params).fetchall()
    rows = [dict(zip(columns, r[1:])) for r in fetched]
    if len(fetched) < page_size:
        return rows, None
    last = fetched[-1]
    return rows, (last[1 + columns.index(order_col)], last[0])
