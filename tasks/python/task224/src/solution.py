import re
import sqlite3

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class StaleVersionError(RuntimeError):
    """Raised when the row exists but its version differs from the expected one."""


def _ident(name):
    if not isinstance(name, str) or not _IDENT_RE.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def update_with_version(conn, table, row_id, changes, expected_version):
    table_sql = _ident(table)
    if not isinstance(changes, dict) or not changes:
        raise ValueError("changes must be a non-empty dict")
    columns = []
    for name in changes:
        col_sql = _ident(name)
        if name in ("id", "version"):
            raise ValueError(f"column {name!r} cannot be changed")
        columns.append(col_sql)

    assignments = ", ".join(f"{c} = ?" for c in columns)
    sql = (
        f"UPDATE {table_sql} SET {assignments}, version = version + 1 "
        "WHERE id = ? AND version = ?"
    )
    params = list(changes.values()) + [row_id, expected_version]
    # A savepoint undoes only this statement, never the caller's earlier work.
    started = not conn.in_transaction
    conn.execute("SAVEPOINT update_with_version")
    try:
        cur = conn.execute(sql, params)
    except Exception:
        conn.execute("ROLLBACK TO SAVEPOINT update_with_version")
        conn.execute("RELEASE SAVEPOINT update_with_version")
        if started:
            conn.commit()
        raise
    if cur.rowcount == 1:
        conn.execute("RELEASE SAVEPOINT update_with_version")
        if started:
            conn.commit()
        return expected_version + 1

    conn.execute("ROLLBACK TO SAVEPOINT update_with_version")
    conn.execute("RELEASE SAVEPOINT update_with_version")
    if started:
        conn.commit()
    current = conn.execute(
        f"SELECT version FROM {table_sql} WHERE id = ?", (row_id,)
    ).fetchone()
    if current is None:
        raise KeyError(row_id)
    raise StaleVersionError(
        f"row {row_id} has version {current[0]}, expected {expected_version}"
    )
