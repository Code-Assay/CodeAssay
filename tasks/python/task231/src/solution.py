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
