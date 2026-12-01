import sqlite3

import pytest

from src.solution import Outbox


def failing_sender(delivered):
    def sender(topic, payload):
        if topic == "bad":
            raise RuntimeError("down")
        delivered.append((topic, payload))
    return sender


def test_sent_ids_and_sent_at():
    conn = sqlite3.connect(":memory:")
    box = Outbox(conn)
    a = box.enqueue("t", {}, 1)
    b = box.enqueue("t", {}, 2)
    assert box.drain(lambda t, p: None, 50) == (2, 0)
    assert box.sent() == [a, b]
    assert conn.execute("SELECT sent_at FROM outbox WHERE id = ?", (b,)).fetchone() == (50,)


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


def test_failed_rows_keep_payload_and_attempt_count():
    conn = sqlite3.connect(":memory:")
    box = Outbox(conn, max_attempts=2)
    box.enqueue("bad", {"x": 1}, 0)
    box.drain(failing_sender([]), 1)
    assert conn.execute("SELECT attempts, sent_at FROM outbox").fetchone() == (1, None)
    assert box.pending() == 1
    box.drain(failing_sender([]), 2)
    assert box.dead_letters() == [(1, "bad", 2)] and box.pending() == 0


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


def test_empty_outbox_drain():
    box = Outbox(sqlite3.connect(":memory:"))
    assert box.drain(lambda t, p: None, 0) == (0, 0)
    assert box.pending() == 0 and box.dead_letters() == [] and box.sent() == []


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
