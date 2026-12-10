import sqlite3

from src.solution import Outbox


def always_fails(topic, payload):
    raise RuntimeError("down")


def accepts(topic, payload):
    return None


def test_rule02_second_outbox_on_a_database_that_has_the_table():
    """Rule 2: creates, if absent, the table outbox"""
    conn = sqlite3.connect(":memory:")
    first = Outbox(conn)
    first.enqueue("t", {"k": 1}, 0)
    conn.commit()
    second = Outbox(conn)
    assert second.pending() == 1


def test_rule06_enqueue_returns_the_id_of_the_inserted_row():
    """Rule 6: and returns its id"""
    conn = sqlite3.connect(":memory:")
    box = Outbox(conn)
    first = box.enqueue("alpha", {"k": 1}, 5)
    second = box.enqueue("beta", {"k": 2}, 6)
    assert conn.execute("SELECT topic FROM outbox WHERE id = ?", (first,)).fetchone() == ("alpha",)
    assert conn.execute("SELECT topic FROM outbox WHERE id = ?", (second,)).fetchone() == ("beta",)


def test_rule07_enqueue_shares_the_transaction_of_the_caller():
    """Rule 7: without committing, so a caller that wraps its own work and the enqueue in one transaction gets both or neither"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, item TEXT)")
    conn.commit()
    box = Outbox(conn)
    conn.execute("BEGIN")
    conn.execute("INSERT INTO orders (item) VALUES ('book')")
    box.enqueue("order_created", {"item": "book"}, 3)
    conn.rollback()
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM outbox").fetchone()[0] == 0
    conn.execute("BEGIN")
    conn.execute("INSERT INTO orders (item) VALUES ('pen')")
    box.enqueue("order_created", {"item": "pen"}, 4)
    conn.commit()
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 1
    assert conn.execute("SELECT COUNT(*) FROM outbox").fetchone()[0] == 1


def test_rule15_sent_at_holds_the_now_of_the_drain_that_sent_the_row():
    """Rule 15: on success sets sent_at = now"""
    conn = sqlite3.connect(":memory:")
    box = Outbox(conn)
    box.enqueue("a", {}, 10)
    box.drain(accepts, 1234)
    box.enqueue("b", {}, 11)
    box.drain(accepts, 5678)
    rows = conn.execute("SELECT topic, sent_at FROM outbox ORDER BY id").fetchall()
    assert rows == [("a", 1234), ("b", 5678)]


def test_rule25_sent_row_is_not_a_dead_letter():
    """Rule 25: dead_letters() [...] for unsent rows"""
    conn = sqlite3.connect(":memory:")
    box = Outbox(conn, max_attempts=3)
    box.enqueue("flaky", {}, 0)
    box.drain(always_fails, 1)
    box.drain(accepts, 2)
    strict = Outbox(conn, max_attempts=1)
    assert strict.dead_letters() == []


def test_rule26_unsent_row_below_max_attempts_is_not_a_dead_letter():
    """Rule 26: whose attempts reached max_attempts"""
    box = Outbox(sqlite3.connect(":memory:"), max_attempts=3)
    box.enqueue("bad", {}, 0)
    assert box.dead_letters() == []
    box.drain(always_fails, 1)
    assert box.dead_letters() == []
    box.drain(always_fails, 2)
    assert box.dead_letters() == []
    box.drain(always_fails, 3)
    assert len(box.dead_letters()) == 1


def test_rule27_dead_letters_are_listed_in_id_order():
    """Rule 27: dead_letters() [...], in id order"""
    conn = sqlite3.connect(":memory:")
    box = Outbox(conn, max_attempts=1)
    for topic in ("c", "a", "b"):
        box.enqueue(topic, {}, 0)
    box.drain(always_fails, 1)
    ids = [row[0] for row in conn.execute("SELECT id FROM outbox ORDER BY id")]
    assert len(ids) == 3
    assert [row[0] for row in box.dead_letters()] == ids


def test_rule28_sent_lists_only_rows_that_were_sent():
    """Rule 28: sent() -> list of ids sent"""
    conn = sqlite3.connect(":memory:")
    box = Outbox(conn)
    for topic in ("good", "bad", "good"):
        box.enqueue(topic, {}, 0)
    assert box.sent() == []

    def sender(topic, payload):
        if topic == "bad":
            raise RuntimeError("down")

    box.drain(sender, 4)
    good = [row[0] for row in conn.execute("SELECT id FROM outbox WHERE topic = 'good' ORDER BY id")]
    assert sorted(box.sent()) == good


def test_rule29_sent_is_in_id_order_when_a_low_id_was_sent_last():
    """Rule 29: sent() [...], in id order"""
    conn = sqlite3.connect(":memory:")
    box = Outbox(conn)
    for topic in ("late", "early", "early"):
        box.enqueue(topic, {}, 0)
    gate = {"open": False}

    def sender(topic, payload):
        if topic == "late" and not gate["open"]:
            raise RuntimeError("not yet")

    box.drain(sender, 1)
    gate["open"] = True
    box.drain(sender, 2)
    ids = [row[0] for row in conn.execute("SELECT id FROM outbox ORDER BY id")]
    assert len(ids) == 3
    assert box.sent() == ids
