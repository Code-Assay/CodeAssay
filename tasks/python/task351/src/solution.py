import re

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _q(name) -> str:
    if not isinstance(name, str) or not _IDENT.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


class SummaryTable:
    def __init__(self, conn, source: str, group_column: str, value_column: str) -> None:
        self._conn = conn
        self._src, self._g, self._v = _q(source), _q(group_column), _q(value_column)
        columns = {row[1] for row in conn.execute(f"PRAGMA table_info({self._src})")}
        if not columns or group_column not in columns or value_column not in columns:
            raise ValueError("source table must exist with the given columns")
        self._sum = _q(source + "_summary")
        conn.execute(f"CREATE TABLE IF NOT EXISTS {self._sum} (group_key TEXT PRIMARY KEY, total REAL NOT NULL, count INTEGER NOT NULL)")
        if not conn.in_transaction:
            conn.commit()

    def _aggregate(self) -> dict:
        rows = self._conn.execute(f"SELECT {self._g}, SUM({self._v}), COUNT({self._v}) FROM {self._src} "
                                  f"WHERE {self._v} IS NOT NULL GROUP BY {self._g}")
        groups: dict = {}
        for g, total, count in rows:
            old = groups.get(str(g), (0.0, 0))
            groups[str(g)] = (old[0] + float(total), old[1] + count)
        return groups

    def rebuild(self) -> int:
        started = not self._conn.in_transaction
        self._conn.execute("BEGIN" if started else "SAVEPOINT summary_write")
        try:
            groups = self._aggregate()
            self._conn.execute(f"DELETE FROM {self._sum}")
            self._conn.executemany(f"INSERT INTO {self._sum} VALUES (?, ?, ?)",
                                   [(g, t, c) for g, (t, c) in groups.items()])
            if started:
                self._conn.commit()
            else:
                self._conn.execute("RELEASE SAVEPOINT summary_write")
        except Exception:
            if started:
                self._conn.rollback()
            else:
                self._conn.execute("ROLLBACK TO SAVEPOINT summary_write")
                self._conn.execute("RELEASE SAVEPOINT summary_write")
            raise
        return len(groups)

    def record(self, group_key: str, value) -> int:
        if not isinstance(group_key, str):
            raise ValueError("group_key must be a str")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("value must be a number")
        started = not self._conn.in_transaction
        self._conn.execute("BEGIN" if started else "SAVEPOINT summary_write")
        try:
            cur = self._conn.execute(f"INSERT INTO {self._src} ({self._g}, {self._v}) VALUES (?, ?)", (group_key, value))
            self._conn.execute(f"INSERT INTO {self._sum} VALUES (?, ?, 1) ON CONFLICT(group_key) DO UPDATE SET "
                               "total = total + excluded.total, count = count + 1", (group_key, float(value)))
            if started:
                self._conn.commit()
            else:
                self._conn.execute("RELEASE SAVEPOINT summary_write")
        except Exception:
            if started:
                self._conn.rollback()
            else:
                self._conn.execute("ROLLBACK TO SAVEPOINT summary_write")
                self._conn.execute("RELEASE SAVEPOINT summary_write")
            raise
        return cur.lastrowid

    def remove(self, rowid: int) -> bool:
        row = self._conn.execute(f"SELECT {self._g}, {self._v} FROM {self._src} WHERE rowid = ?", (rowid,)).fetchone()
        if row is None:
            return False
        group_key, value = str(row[0]), (None if row[1] is None else float(row[1]))
        started = not self._conn.in_transaction
        self._conn.execute("BEGIN" if started else "SAVEPOINT summary_write")
        try:
            self._conn.execute(f"DELETE FROM {self._src} WHERE rowid = ?", (rowid,))
            if value is not None:
                self._conn.execute(f"UPDATE {self._sum} SET total = total - ?, count = count - 1 WHERE group_key = ?",
                                   (value, group_key))
                self._conn.execute(f"DELETE FROM {self._sum} WHERE group_key = ? AND count <= 0", (group_key,))
            if started:
                self._conn.commit()
            else:
                self._conn.execute("RELEASE SAVEPOINT summary_write")
        except Exception:
            if started:
                self._conn.rollback()
            else:
                self._conn.execute("ROLLBACK TO SAVEPOINT summary_write")
                self._conn.execute("RELEASE SAVEPOINT summary_write")
            raise
        return True

    def get(self, group_key: str) -> tuple:
        row = self._conn.execute(f"SELECT total, count FROM {self._sum} WHERE group_key = ?", (group_key,)).fetchone()
        if row is None:
            raise KeyError(group_key)
        return float(row[0]), row[1]

    def verify(self) -> bool:
        stored = {g: (float(t), c) for g, t, c in self._conn.execute(f"SELECT group_key, total, count FROM {self._sum}")}
        fresh = self._aggregate()
        if set(stored) != set(fresh):
            return False
        return all(abs(stored[g][0] - fresh[g][0]) <= 1e-9 and stored[g][1] == fresh[g][1] for g in fresh)
