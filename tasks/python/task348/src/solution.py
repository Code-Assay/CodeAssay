import re

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class KeyValueTable:
    def __init__(self, conn, table: str) -> None:
        if not isinstance(table, str) or not _IDENT.match(table):
            raise ValueError(f"invalid table name: {table!r}")
        self._conn = conn
        self._t = '"' + table + '"'
        conn.execute(f"CREATE TABLE IF NOT EXISTS {self._t} (namespace TEXT NOT NULL, key TEXT NOT NULL, "
                     "value TEXT NOT NULL, expires_at INTEGER NULL, PRIMARY KEY(namespace, key))")
        conn.commit()

    @staticmethod
    def _check_names(ns, key) -> None:
        if not isinstance(ns, str) or not ns or not isinstance(key, str) or not key:
            raise ValueError("namespace and key must be non-empty str")

    def set(self, ns: str, key: str, value: str, now: int, ttl=None) -> None:
        self._check_names(ns, key)
        if not isinstance(value, str):
            raise TypeError("value must be a str")
        if ttl is not None and (isinstance(ttl, bool) or not isinstance(ttl, int) or ttl <= 0):
            raise ValueError("ttl must be an int > 0")
        expires = None if ttl is None else now + ttl
        self._conn.execute(f"INSERT OR REPLACE INTO {self._t} (namespace, key, value, expires_at) VALUES (?, ?, ?, ?)",
                           (ns, key, value, expires))
        self._conn.commit()

    def get(self, ns: str, key: str, now: int):
        row = self._conn.execute(f"SELECT value, expires_at FROM {self._t} WHERE namespace = ? AND key = ?",
                                 (ns, key)).fetchone()
        if row is None:
            return None
        if row[1] is not None and row[1] <= now:
            self.delete(ns, key)
            return None
        return row[0]

    def delete(self, ns: str, key: str) -> bool:
        cur = self._conn.execute(f"DELETE FROM {self._t} WHERE namespace = ? AND key = ?", (ns, key))
        self._conn.commit()
        return cur.rowcount > 0

    def keys(self, ns: str, now: int) -> list:
        rows = self._conn.execute(f"SELECT key FROM {self._t} WHERE namespace = ? AND (expires_at IS NULL OR expires_at > ?) "
                                  "ORDER BY key", (ns, now)).fetchall()
        return [r[0] for r in rows]

    def purge(self, now: int) -> int:
        cur = self._conn.execute(f"DELETE FROM {self._t} WHERE expires_at IS NOT NULL AND expires_at <= ?", (now,))
        self._conn.commit()
        return cur.rowcount

    def count(self, ns: str, now: int) -> int:
        return self._conn.execute(f"SELECT COUNT(*) FROM {self._t} WHERE namespace = ? AND (expires_at IS NULL OR expires_at > ?)",
                                  (ns, now)).fetchone()[0]
