import sqlite3


class ReplicaReader:
    def __init__(self, primary, replicas: list, health) -> None:
        if not callable(health):
            raise TypeError("health must be callable")
        self._primary = primary
        self._replicas = list(replicas)
        self._health = health
        self._next = 0
        self._stats: dict = {}
        self.failures: list = []

    @staticmethod
    def _check_sql(sql) -> str:
        if not isinstance(sql, str):
            raise TypeError("sql must be a str")
        text = sql.strip()
        if not text.upper().startswith("SELECT") or ";" in text:
            raise ValueError("only single SELECT statements are allowed")
        return text

    def _count(self, source: str) -> None:
        self._stats[source] = self._stats.get(source, 0) + 1

    def query(self, sql: str, params: tuple = ()) -> list:
        text = self._check_sql(sql)
        params = tuple(params)
        n = len(self._replicas)
        for offset in range(n):
            index = (self._next + offset) % n
            conn = self._replicas[index]
            if not self._health(conn):
                continue
            try:
                rows = conn.execute(text, params).fetchall()
            except sqlite3.Error as exc:
                self.failures.append((index, str(exc)))
                continue
            self._next = (index + 1) % n
            self._count(f"replica{index}")
            return rows
        rows = self._primary.execute(text, params).fetchall()
        self._count("primary")
        return rows

    def stats(self) -> dict:
        return dict(self._stats)
