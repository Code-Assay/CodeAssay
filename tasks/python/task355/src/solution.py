import json


class Outbox:
    def __init__(self, conn, max_attempts: int = 5) -> None:
        if isinstance(max_attempts, bool) or not isinstance(max_attempts, int) or max_attempts < 1:
            raise ValueError("max_attempts must be an int >= 1")
        self._conn = conn
        self._max = max_attempts
        conn.execute("CREATE TABLE IF NOT EXISTS outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, topic TEXT NOT NULL, "
                     "payload TEXT NOT NULL, created_at INTEGER NOT NULL, sent_at INTEGER NULL, "
                     "attempts INTEGER NOT NULL DEFAULT 0)")
        conn.commit()

    def enqueue(self, topic: str, payload: dict, now: int) -> int:
        if not isinstance(topic, str) or not topic:
            raise ValueError("topic must be a non-empty str")
        if not isinstance(payload, dict):
            raise TypeError("payload must be a dict")
        cur = self._conn.execute("INSERT INTO outbox (topic, payload, created_at) VALUES (?, ?, ?)",
                                 (topic, json.dumps(payload, sort_keys=True), now))
        return cur.lastrowid

    def drain(self, sender, now: int, batch: int = 10) -> tuple:
        if isinstance(batch, bool) or not isinstance(batch, int) or batch < 1:
            raise ValueError("batch must be an int >= 1")
        rows = self._conn.execute("SELECT id, topic, payload FROM outbox WHERE sent_at IS NULL AND attempts < ? "
                                  "ORDER BY id LIMIT ?", (self._max, batch)).fetchall()
        sent = failed = 0
        for row_id, topic, payload in rows:
            try:
                sender(topic, json.loads(payload))
            except Exception:
                self._conn.execute("UPDATE outbox SET attempts = attempts + 1 WHERE id = ?", (row_id,))
                failed += 1
            else:
                self._conn.execute("UPDATE outbox SET sent_at = ? WHERE id = ?", (now, row_id))
                sent += 1
            self._conn.commit()
        return sent, failed

    def pending(self) -> int:
        return self._conn.execute("SELECT COUNT(*) FROM outbox WHERE sent_at IS NULL AND attempts < ?",
                                  (self._max,)).fetchone()[0]

    def dead_letters(self) -> list:
        return self._conn.execute("SELECT id, topic, attempts FROM outbox WHERE sent_at IS NULL AND attempts >= ? ORDER BY id",
                                  (self._max,)).fetchall()

    def sent(self) -> list:
        return [r[0] for r in self._conn.execute("SELECT id FROM outbox WHERE sent_at IS NOT NULL ORDER BY id")]
