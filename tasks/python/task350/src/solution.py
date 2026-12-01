import re

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _q(name) -> str:
    if not isinstance(name, str) or not _IDENT.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def _tables(conn) -> list:
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")
    return [r[0] for r in rows if not r[0].startswith("sqlite_")]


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
