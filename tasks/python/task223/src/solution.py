import re
import sqlite3

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _fixed_clock():
    return "2000-01-01T00:00:00"


class SoftDeleteRepo:
    def __init__(self, conn, table, now=None):
        if not isinstance(table, str) or not _IDENT_RE.match(table):
            raise ValueError(f"invalid SQL identifier: {table!r}")
        self._conn = conn
        self._table = '"' + table + '"'
        self._now = now if now is not None else _fixed_clock

    def _row(self, row_id):
        cur = self._conn.execute(f"SELECT * FROM {self._table} WHERE id = ?", (row_id,))
        found = cur.fetchone()
        if found is None:
            return None
        return dict(zip([d[0] for d in cur.description], found))

    def _rows(self, where):
        cur = self._conn.execute(f"SELECT * FROM {self._table} WHERE {where} ORDER BY id ASC")
        names = [d[0] for d in cur.description]
        return [dict(zip(names, r)) for r in cur.fetchall()]

    def delete(self, row_id):
        row = self._row(row_id)
        if row is None or row["deleted_at"] is not None:
            raise KeyError(row_id)
        stamp = self._now()
        self._conn.execute(
            f"UPDATE {self._table} SET deleted_at = ? WHERE id = ?", (stamp, row_id)
        )
        self._conn.commit()
        return stamp

    def restore(self, row_id):
        row = self._row(row_id)
        if row is None:
            raise KeyError(row_id)
        if row["deleted_at"] is None:
            raise ValueError(f"row {row_id} is not deleted")
        self._conn.execute(f"UPDATE {self._table} SET deleted_at = NULL WHERE id = ?", (row_id,))
        self._conn.commit()

    def purge(self, older_than_iso):
        cur = self._conn.execute(
            f"DELETE FROM {self._table} WHERE deleted_at IS NOT NULL AND deleted_at <= ?",
            (older_than_iso,),
        )
        self._conn.commit()
        return cur.rowcount

    def get(self, row_id):
        row = self._row(row_id)
        if row is None or row["deleted_at"] is not None:
            return None
        return row

    def list_all(self):
        return self._rows("deleted_at IS NULL")

    def list_deleted(self):
        return self._rows("deleted_at IS NOT NULL")
