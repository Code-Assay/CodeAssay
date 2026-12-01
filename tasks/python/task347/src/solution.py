import json


def _int(value, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an int")


class VersionedStore:
    def __init__(self, conn) -> None:
        self._conn = conn
        conn.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, data TEXT NOT NULL, version INTEGER NOT NULL)")
        conn.execute("CREATE TABLE IF NOT EXISTS item_history (id INTEGER NOT NULL, version INTEGER NOT NULL, "
                     "data TEXT NOT NULL, changed_at INTEGER NOT NULL, PRIMARY KEY(id, version))")
        if not conn.in_transaction:
            conn.commit()

    def _row(self, item_id: int):
        return self._conn.execute("SELECT data, version FROM items WHERE id = ?", (item_id,)).fetchone()

    def put(self, item_id: int, data: dict, now: int) -> int:
        _int(item_id, "item_id")
        _int(now, "now")
        if not isinstance(data, dict):
            raise TypeError("data must be a dict")
        encoded = json.dumps(data, sort_keys=True)
        started = not self._conn.in_transaction
        self._conn.execute("SAVEPOINT vs_put")
        try:
            row = self._row(item_id)
            if row is None:
                self._conn.execute("INSERT INTO items VALUES (?, ?, 1)", (item_id, encoded))
                version = 1
            else:
                self._conn.execute("INSERT INTO item_history VALUES (?, ?, ?, ?)", (item_id, row[1], row[0], now))
                version = row[1] + 1
                self._conn.execute("UPDATE items SET data = ?, version = ? WHERE id = ?", (encoded, version, item_id))
        except Exception:
            self._conn.execute("ROLLBACK TO SAVEPOINT vs_put")
            self._conn.execute("RELEASE SAVEPOINT vs_put")
            if started:
                self._conn.commit()
            raise
        self._conn.execute("RELEASE SAVEPOINT vs_put")
        if started:
            self._conn.commit()
        return version

    def get(self, item_id: int) -> tuple:
        _int(item_id, "item_id")
        row = self._row(item_id)
        if row is None:
            raise KeyError(item_id)
        return json.loads(row[0]), row[1]

    def history(self, item_id: int) -> list:
        _int(item_id, "item_id")
        rows = self._conn.execute("SELECT version, data, changed_at FROM item_history WHERE id = ? ORDER BY version",
                                  (item_id,)).fetchall()
        return [(v, json.loads(d), t) for v, d, t in rows]

    def revert(self, item_id: int, version: int, now: int) -> int:
        _int(item_id, "item_id")
        _int(now, "now")
        row = self._row(item_id)
        if row is None:
            raise KeyError(item_id)
        if version == row[1]:
            data = json.loads(row[0])
        else:
            match = [d for v, d, _ in self.history(item_id) if v == version]
            if not match:
                raise ValueError(f"unknown version {version}")
            data = match[0]
        return self.put(item_id, data, now)

    def delete(self, item_id: int) -> bool:
        _int(item_id, "item_id")
        started = not self._conn.in_transaction
        cur = self._conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        if started:
            self._conn.commit()
        return cur.rowcount > 0
