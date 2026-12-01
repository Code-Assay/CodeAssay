import re
import sqlite3
from collections import OrderedDict

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _ident(name):
    if not isinstance(name, str) or not _IDENT_RE.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


class RowCache:
    def __init__(self, conn, table, max_entries):
        self._table = _ident(table)
        if isinstance(max_entries, bool) or not isinstance(max_entries, int) or max_entries < 1:
            raise ValueError("max_entries must be at least 1")
        self._conn = conn
        self._max = max_entries
        self._cache = OrderedDict()
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    def get(self, row_id):
        if row_id in self._cache:
            self.hits += 1
            self._cache.move_to_end(row_id)
            return dict(self._cache[row_id])
        self.misses += 1
        cur = self._conn.execute(f"SELECT * FROM {self._table} WHERE id = ?", (row_id,))
        found = cur.fetchone()
        if found is None:
            return None
        row = dict(zip([d[0] for d in cur.description], found))
        if len(self._cache) >= self._max:
            self._cache.popitem(last=False)
            self.evictions += 1
        self._cache[row_id] = dict(row)
        return row

    def update(self, row_id, changes):
        if not isinstance(changes, dict) or not changes:
            raise ValueError("changes must be a non-empty dict")
        assignments = ", ".join(f"{_ident(name)} = ?" for name in changes)
        started = not self._conn.in_transaction
        self._conn.execute("SAVEPOINT rowcache_update")
        try:
            cur = self._conn.execute(
                f"UPDATE {self._table} SET {assignments} WHERE id = ?",
                list(changes.values()) + [row_id],
            )
        except Exception:
            self._conn.execute("ROLLBACK TO SAVEPOINT rowcache_update")
            self._conn.execute("RELEASE SAVEPOINT rowcache_update")
            if started and self._conn.in_transaction:
                self._conn.commit()
            raise
        if cur.rowcount == 0:
            self._conn.execute("ROLLBACK TO SAVEPOINT rowcache_update")
            self._conn.execute("RELEASE SAVEPOINT rowcache_update")
            if started and self._conn.in_transaction:
                self._conn.commit()
            raise KeyError(row_id)
        self._conn.execute("RELEASE SAVEPOINT rowcache_update")
        if started:
            self._conn.commit()
        self._cache.pop(row_id, None)

    def invalidate_all(self):
        self._cache.clear()
