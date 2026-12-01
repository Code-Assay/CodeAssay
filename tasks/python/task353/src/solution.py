import json


class VersionConflict(RuntimeError):
    """The stream's version differs from the version the caller expected."""


class EventStore:
    def __init__(self, conn) -> None:
        self._conn = conn
        conn.execute("CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY AUTOINCREMENT, stream TEXT NOT NULL, "
                     "type TEXT NOT NULL, payload TEXT NOT NULL, version INTEGER NOT NULL, recorded_at INTEGER NOT NULL)")
        conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS events_stream_version ON events (stream, version)")
        if not conn.in_transaction:
            conn.commit()

    def version(self, stream: str) -> int:
        return self._conn.execute("SELECT COUNT(*) FROM events WHERE stream = ?", (stream,)).fetchone()[0]

    def append(self, stream: str, type: str, payload: dict, now: int, expected_version=None) -> int:
        if not isinstance(stream, str) or not stream or not isinstance(type, str) or not type:
            raise ValueError("stream and type must be non-empty str")
        if not isinstance(payload, dict):
            raise TypeError("payload must be a dict")
        try:
            encoded = json.dumps(payload, sort_keys=True)
        except (TypeError, ValueError) as exc:
            raise TypeError("payload must be JSON-serializable") from exc
        started = not self._conn.in_transaction
        self._conn.execute("SAVEPOINT es_append")
        try:
            current = self.version(stream)
            if expected_version is not None and expected_version != current:
                raise VersionConflict(f"expected version {expected_version}, stream is at {current}")
            self._conn.execute("INSERT INTO events (stream, type, payload, version, recorded_at) VALUES (?, ?, ?, ?, ?)",
                               (stream, type, encoded, current + 1, now))
        except Exception:
            self._conn.execute("ROLLBACK TO SAVEPOINT es_append")
            self._conn.execute("RELEASE SAVEPOINT es_append")
            if started:
                self._conn.commit()
            raise
        self._conn.execute("RELEASE SAVEPOINT es_append")
        if started:
            self._conn.commit()
        return current + 1

    def read(self, stream: str, from_version: int = 1) -> list:
        rows = self._conn.execute("SELECT version, type, payload FROM events WHERE stream = ? AND version >= ? ORDER BY version",
                                  (stream, from_version)).fetchall()
        return [(v, t, json.loads(p)) for v, t, p in rows]

    def project(self, stream: str, reducer, initial):
        state = initial
        for _, type_, payload in self.read(stream):
            state = reducer(state, type_, payload)
        return state

    def streams(self) -> list:
        return [r[0] for r in self._conn.execute("SELECT DISTINCT stream FROM events ORDER BY stream")]
