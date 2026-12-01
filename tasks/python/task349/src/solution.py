import re
import sqlite3

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _q(name) -> str:
    if not isinstance(name, str) or not _IDENT.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def upsert_rows(conn, table: str, key_columns: list, rows: list) -> dict:
    t = _q(table)
    if not key_columns:
        raise ValueError("key_columns must not be empty")
    keys = [_q(k) for k in key_columns]
    result = {"inserted": 0, "updated": 0, "unchanged": 0, "errors": []}
    if not rows:
        return result
    columns = None
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("rows must be dicts")
        names = set(row)
        if columns is None:
            columns = list(row)
            for c in columns:
                _q(c)
        elif names != set(columns):
            raise ValueError("all rows must have the same keys")
    if not set(key_columns) <= set(columns):
        raise ValueError("every key column must be present in the rows")
    non_keys = [c for c in columns if c not in key_columns]
    where = " AND ".join(f"{_q(k)} IS ?" for k in key_columns)
    select = (", ".join(_q(c) for c in non_keys) or "1")
    insert = f"INSERT INTO {t} ({', '.join(_q(c) for c in columns)}) VALUES ({', '.join('?' for _ in columns)})"
    update = f"UPDATE {t} SET {', '.join(f'{_q(c)} = ?' for c in non_keys)} WHERE {where}" if non_keys else None
    conn.execute("BEGIN")
    try:
        for index, row in enumerate(rows):
            key_values = tuple(row[k] for k in key_columns)
            conn.execute("SAVEPOINT row_sp")
            try:
                existing = conn.execute(f"SELECT {select} FROM {t} WHERE {where}", key_values).fetchone()
                if existing is None:
                    conn.execute(insert, tuple(row[c] for c in columns))
                    result["inserted"] += 1
                elif not non_keys or tuple(existing) == tuple(row[c] for c in non_keys):
                    result["unchanged"] += 1
                else:
                    conn.execute(update, tuple(row[c] for c in non_keys) + key_values)
                    result["updated"] += 1
                conn.execute("RELEASE SAVEPOINT row_sp")
            except sqlite3.Error as exc:
                conn.execute("ROLLBACK TO SAVEPOINT row_sp")
                conn.execute("RELEASE SAVEPOINT row_sp")
                result["errors"].append((index, str(exc)))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return result
