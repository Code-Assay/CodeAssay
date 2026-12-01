# task355: Transactional Outbox

## Description

Implement class Outbox(conn, max_attempts: int = 5) that creates, if absent, the table outbox(id INTEGER PRIMARY KEY AUTOINCREMENT, topic TEXT NOT NULL, payload TEXT NOT NULL, created_at INTEGER NOT NULL, sent_at INTEGER NULL, attempts INTEGER NOT NULL DEFAULT 0); max_attempts must be an int >= 1 (bool excluded) else ValueError. enqueue(topic: str, payload: dict, now: int) -> int inserts a row with json.dumps(payload, sort_keys=True) and returns its id without committing, so a caller that wraps its own work and the enqueue in one transaction gets both or neither; an empty topic raises ValueError and a non-dict payload raises TypeError. drain(sender, now: int, batch: int = 10) -> tuple[int, int] selects up to batch unsent rows (sent_at IS NULL) with attempts below max_attempts in id order, and for each calls sender(topic, payload dict): on success sets sent_at = now, on any exception increments attempts and keeps the row unsent (the exception is not propagated); each row's outcome is committed before the next row is processed; it returns (sent_count, failed_count). batch must be an int >= 1 (ValueError). pending() -> number of unsent rows with attempts below max_attempts; dead_letters() -> list of (id, topic, attempts) for unsent rows whose attempts reached max_attempts, in id order; sent() -> list of ids sent, in id order. Example: two enqueued rows with topics 'ok' and 'bad' and a sender that raises for 'bad': drain gives (1, 1), pending() == 1, and after four more drains dead_letters() == [(2, 'bad', 5)] and pending() == 0.

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import sqlite3

import pytest

from src.solution import Outbox


def failing_sender(delivered):
    def sender(topic, payload):
        if topic == "bad":
            raise RuntimeError("down")
        delivered.append((topic, payload))
    return sender


def test_worked_example():
    box = Outbox(sqlite3.connect(":memory:"))
    box.enqueue("ok", {"n": 1}, 0)
    box.enqueue("bad", {"n": 2}, 0)
    delivered = []
    assert box.drain(failing_sender(delivered), 10) == (1, 1)
    assert box.pending() == 1
    for _ in range(4):
        box.drain(failing_sender(delivered), 11)
    assert box.dead_letters() == [(2, "bad", 5)]
    assert box.pending() == 0
    assert delivered == [("ok", {"n": 1})]


def test_sent_ids_and_sent_at():
    conn = sqlite3.connect(":memory:")
    box = Outbox(conn)
    a = box.enqueue("t", {}, 1)
    b = box.enqueue("t", {}, 2)
    assert box.drain(lambda t, p: None, 50) == (2, 0)
    assert box.sent() == [a, b]
    assert conn.execute("SELECT sent_at FROM outbox WHERE id = ?", (b,)).fetchone() == (50,)


def test_validation_errors():
    conn = sqlite3.connect(":memory:")
    with pytest.raises(ValueError):
        Outbox(conn, max_attempts=0)
    with pytest.raises(ValueError):
        Outbox(conn, max_attempts=True)
    box = Outbox(conn)
    with pytest.raises(ValueError):
        box.enqueue("", {}, 0)
    with pytest.raises(TypeError):
        box.enqueue("t", "payload", 0)
    with pytest.raises(ValueError):
        box.drain(lambda t, p: None, 0, batch=0)


def test_enqueue_does_not_commit_so_caller_transaction_controls_it(tmp_path):
    path = str(tmp_path / "o.db")
    conn = sqlite3.connect(path)
    box = Outbox(conn)
    conn.execute("BEGIN")
    box.enqueue("t", {}, 0)
    other = sqlite3.connect(path)
    assert other.execute("SELECT COUNT(*) FROM outbox").fetchone()[0] == 0
    conn.rollback()
    assert other.execute("SELECT COUNT(*) FROM outbox").fetchone()[0] == 0
    box.enqueue("t", {}, 0)
    conn.commit()
    assert other.execute("SELECT COUNT(*) FROM outbox").fetchone()[0] == 1


def test_batch_limits_rows_per_drain_in_id_order():
    box = Outbox(sqlite3.connect(":memory:"))
    for i in range(5):
        box.enqueue("t", {"i": i}, 0)
    seen = []
    assert box.drain(lambda t, p: seen.append(p["i"]), 1, batch=2) == (2, 0)
    assert seen == [0, 1] and box.pending() == 3


def test_failed_rows_keep_payload_and_attempt_count():
    conn = sqlite3.connect(":memory:")
    box = Outbox(conn, max_attempts=2)
    box.enqueue("bad", {"x": 1}, 0)
    box.drain(failing_sender([]), 1)
    assert conn.execute("SELECT attempts, sent_at FROM outbox").fetchone() == (1, None)
    assert box.pending() == 1
    box.drain(failing_sender([]), 2)
    assert box.dead_letters() == [(1, "bad", 2)] and box.pending() == 0


def test_each_row_outcome_is_committed_before_the_next(tmp_path):
    path = str(tmp_path / "o.db")
    conn = sqlite3.connect(path)
    box = Outbox(conn)
    box.enqueue("first", {}, 0)
    box.enqueue("second", {}, 0)
    conn.commit()
    other = sqlite3.connect(path)
    observed = []

    def sender(topic, payload):
        observed.append(other.execute("SELECT COUNT(*) FROM outbox WHERE sent_at IS NOT NULL").fetchone()[0])

    box.drain(sender, 9)
    assert observed == [0, 1]


def test_sender_exception_is_not_propagated_and_success_after_failure():
    box = Outbox(sqlite3.connect(":memory:"))
    box.enqueue("flaky", {}, 0)
    calls = {"n": 0}

    def sender(topic, payload):
        calls["n"] += 1
        if calls["n"] == 1:
            raise ValueError("first time fails")

    assert box.drain(sender, 1) == (0, 1)
    assert box.drain(sender, 2) == (1, 0)
    assert box.sent() == [1] and box.dead_letters() == []


def test_payload_round_trip_with_sorted_keys():
    conn = sqlite3.connect(":memory:")
    box = Outbox(conn)
    box.enqueue("t", {"b": 1, "a": [2]}, 0)
    assert conn.execute("SELECT payload FROM outbox").fetchone()[0] == '{"a": [2], "b": 1}'
    received = []
    box.drain(lambda t, p: received.append(p), 0)
    assert received == [{"a": [2], "b": 1}]


def test_empty_outbox_drain():
    box = Outbox(sqlite3.connect(":memory:"))
    assert box.drain(lambda t, p: None, 0) == (0, 0)
    assert box.pending() == 0 and box.dead_letters() == [] and box.sent() == []


def test_dead_letters_are_skipped_by_drain():
    box = Outbox(sqlite3.connect(":memory:"), max_attempts=1)
    box.enqueue("bad", {}, 0)
    box.drain(failing_sender([]), 0)
    calls = []
    assert box.drain(lambda t, p: calls.append(t), 1) == (0, 0)
    assert calls == []


def test_default_batch_is_ten_and_batch_one_is_allowed():
    box = Outbox(sqlite3.connect(":memory:"))
    for i in range(11):
        box.enqueue("t", {"n": i}, 0)
    delivered = []
    assert box.drain(lambda topic, payload: delivered.append(payload), 5) == (10, 0)
    assert box.pending() == 1
    assert box.drain(lambda topic, payload: delivered.append(payload), 6, batch=1) == (1, 0)
    with pytest.raises(ValueError):
        box.drain(lambda topic, payload: None, 7, batch=True)


def test_failed_count_accumulates():
    box = Outbox(sqlite3.connect(":memory:"))
    for i in range(3):
        box.enqueue("t", {"n": i}, 0)

    def sender(topic, payload):
        raise RuntimeError("down")

    assert box.drain(sender, 1) == (0, 3)
```
