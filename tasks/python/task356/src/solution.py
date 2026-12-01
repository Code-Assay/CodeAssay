import hashlib
import re

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class ShardRouter:
    def __init__(self, connections: dict, table: str) -> None:
        if not isinstance(connections, dict) or not connections:
            raise ValueError("connections must be a non-empty dict")
        if not isinstance(table, str) or not _IDENT.match(table):
            raise ValueError(f"invalid table name: {table!r}")
        self._table = table
        self._t = '"' + table + '"'
        self._names = sorted(connections)
        self._conns = dict(connections)
        for conn in self._conns.values():
            conn.execute(f"CREATE TABLE IF NOT EXISTS {self._t} (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
            conn.commit()

    @staticmethod
    def _check_key(key) -> None:
        if not isinstance(key, str) or not key:
            raise ValueError("key must be a non-empty str")

    def shard_for(self, key: str) -> str:
        self._check_key(key)
        digest = hashlib.sha256(key.encode("utf-8")).digest()
        return self._names[int.from_bytes(digest[:4], "big") % len(self._names)]

    def _conn(self, key: str):
        return self._conns[self.shard_for(key)]

    def put(self, key: str, value: str) -> None:
        self._check_key(key)
        if not isinstance(value, str):
            raise TypeError("value must be a str")
        conn = self._conn(key)
        conn.execute(f"INSERT OR REPLACE INTO {self._t} (key, value) VALUES (?, ?)", (key, value))
        conn.commit()

    def get(self, key: str):
        row = self._conn(key).execute(f"SELECT value FROM {self._t} WHERE key = ?", (key,)).fetchone()
        return None if row is None else row[0]

    def delete(self, key: str) -> bool:
        conn = self._conn(key)
        cur = conn.execute(f"DELETE FROM {self._t} WHERE key = ?", (key,))
        conn.commit()
        return cur.rowcount > 0

    def counts(self) -> dict:
        return {name: self._conns[name].execute(f"SELECT COUNT(*) FROM {self._t}").fetchone()[0] for name in self._names}

    def keys(self) -> list:
        found = []
        for name in self._names:
            found.extend(r[0] for r in self._conns[name].execute(f"SELECT key FROM {self._t}"))
        return sorted(found)

    def rebalance(self, new_connections: dict) -> "ShardRouter":
        if isinstance(new_connections, dict) and any(
                new is old for new in new_connections.values() for old in self._conns.values()):
            raise ValueError("new_connections must not reuse a connection of this router")
        target = ShardRouter(new_connections, self._table)
        for name in self._names:
            for key, value in self._conns[name].execute(f"SELECT key, value FROM {self._t}").fetchall():
                target.put(key, value)
        return target
