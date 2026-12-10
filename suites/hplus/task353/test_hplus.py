import sqlite3

import pytest

from src.solution import EventStore, VersionConflict


def test_rule01_version_conflict_is_a_runtime_error():
    """Rule 1: class VersionConflict(RuntimeError)"""
    assert issubclass(VersionConflict, RuntimeError)
    s = EventStore(sqlite3.connect(":memory:"))
    s.append("cart-4", "created", {}, 10)
    with pytest.raises(RuntimeError):
        s.append("cart-4", "paid", {}, 11, expected_version=7)


def test_rule03_second_store_keeps_the_existing_table(tmp_path):
    """Rule 3: if absent"""
    conn = sqlite3.connect(":memory:")
    EventStore(conn).append("cart-4", "created", {"n": 1}, 10)
    EventStore(conn)
    assert conn.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 1

    path = str(tmp_path / "events.db")
    first = sqlite3.connect(path)
    EventStore(first).append("cart-5", "created", {}, 20)
    first.close()
    again = sqlite3.connect(path)
    EventStore(again)
    assert again.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 1
    again.close()


def test_rule04_seq_is_an_autoincrement_primary_key():
    """Rule 4: seq INTEGER PRIMARY KEY AUTOINCREMENT"""
    conn = sqlite3.connect(":memory:")
    EventStore(conn)
    columns = {row[1]: row for row in conn.execute("PRAGMA table_info(events)")}
    assert columns["seq"][2].upper() == "INTEGER"
    assert columns["seq"][5] == 1
    sql = conn.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'events'").fetchone()[0]
    assert "AUTOINCREMENT" in sql.upper()


def test_rule05_the_five_other_columns_are_not_null():
    """Rule 5: stream TEXT NOT NULL, type TEXT NOT NULL, payload TEXT NOT NULL, version INTEGER NOT NULL, recorded_at INTEGER NOT NULL"""
    conn = sqlite3.connect(":memory:")
    EventStore(conn)
    not_null = {row[1]: row[3] for row in conn.execute("PRAGMA table_info(events)")}
    for column in ("stream", "type", "payload", "version", "recorded_at"):
        assert not_null[column] == 1


def test_rule06_stream_and_version_are_unique_together():
    """Rule 6: with a unique index on (stream, version)"""
    conn = sqlite3.connect(":memory:")
    EventStore(conn)
    insert = "INSERT INTO events (stream, type, payload, version, recorded_at) VALUES (?, 'made', '{}', ?, 0)"
    conn.execute(insert, ("cart-4", 1))
    conn.execute(insert, ("cart-4", 2))
    conn.execute(insert, ("cart-5", 1))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(insert, ("cart-4", 2))


def test_rule09_conflict_writes_no_event():
    """Rule 9: without writing"""
    conn = sqlite3.connect(":memory:")
    s = EventStore(conn)
    s.append("cart-4", "created", {}, 10)
    s.append("cart-4", "filled", {"items": 3}, 11)
    with pytest.raises(VersionConflict):
        s.append("cart-4", "paid", {"sum": 30}, 12, expected_version=5)
    with pytest.raises(VersionConflict):
        s.append("cart-9", "created", {}, 13, expected_version=2)
    assert conn.execute("SELECT stream, type FROM events ORDER BY seq").fetchall() == [("cart-4", "created"), ("cart-4", "filled")]


def test_rule14_append_commits_the_event(tmp_path):
    """Rule 14: commits"""
    path = str(tmp_path / "shop.db")
    conn = sqlite3.connect(path)
    s = EventStore(conn)
    s.append("cart-4", "created", {"n": 1}, 10)
    s.append("cart-4", "paid", {"n": 2}, 11)
    other = sqlite3.connect(path)
    assert other.execute("SELECT type, version FROM events ORDER BY version").fetchall() == [("created", 1), ("paid", 2)]
    other.close()
    conn.close()


def _store_with_open_transaction():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE notes (line TEXT)")
    conn.commit()
    s = EventStore(conn)
    s.append("cart-4", "created", {}, 10)
    conn.execute("INSERT INTO notes VALUES ('draft')")
    assert conn.in_transaction
    return conn, s


def test_rule16_append_inside_a_caller_transaction_does_not_commit():
    """Rule 16: it commits only when the connection had no open transaction when append was called, and inside a caller transaction it works through a savepoint, leaves that transaction open"""
    conn, s = _store_with_open_transaction()
    s.append("cart-4", "paid", {"sum": 30}, 11)
    assert conn.in_transaction
    conn.rollback()
    assert conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0] == 0
    assert conn.execute("SELECT type FROM events").fetchall() == [("created",)]


def test_rule17_conflict_inside_a_caller_transaction_keeps_the_earlier_work():
    """Rule 17: a conflict [...] undoes only its own write"""
    conn, s = _store_with_open_transaction()
    with pytest.raises(VersionConflict):
        s.append("cart-4", "paid", {"sum": 30}, 11, expected_version=4)
    assert conn.in_transaction
    assert conn.execute("SELECT line FROM notes").fetchall() == [("draft",)]
    conn.commit()
    assert conn.execute("SELECT line FROM notes").fetchall() == [("draft",)]


def test_rule18_failure_inside_a_caller_transaction_keeps_the_earlier_work():
    """Rule 18: or failure undoes only its own write"""
    for bad_now in (None, object()):
        conn, s = _store_with_open_transaction()
        try:
            s.append("cart-4", "paid", {"sum": 30}, bad_now)
        except Exception:
            pass
        assert conn.in_transaction
        assert conn.execute("SELECT line FROM notes").fetchall() == [("draft",)]
        conn.commit()
        assert conn.execute("SELECT line FROM notes").fetchall() == [("draft",)]


def test_rule22_read_starts_at_from_version():
    """Rule 22: with version >= from_version"""
    s = EventStore(sqlite3.connect(":memory:"))
    for step, kind in enumerate(("made", "paid", "sent", "done")):
        s.append("order-9", kind, {"step": step}, 100 + step)
    s.append("order-7", "made", {}, 200)
    assert [event[0] for event in s.read("order-9", 3)] == [3, 4]
    assert [event[0] for event in s.read("order-9", from_version=4)] == [4]
    assert list(s.read("order-9", from_version=5)) == []


def test_rule23_read_gives_version_order_when_the_scan_order_differs():
    """Rule 23: in version order"""
    conn = sqlite3.connect(":memory:")
    s = EventStore(conn)
    for step, kind in enumerate(("made", "paid", "sent", "done")):
        s.append("order-9", kind, {"step": step}, 100 + step)
    # SQLite leaves the order of a SELECT without ORDER BY open; this setting reverses it.
    conn.execute("PRAGMA reverse_unordered_selects = ON")
    assert [event[0] for event in s.read("order-9")] == [1, 2, 3, 4]
    assert [event[1] for event in s.read("order-9", 2)] == ["paid", "sent", "done"]


def test_rule31_constructor_inside_a_caller_transaction_leaves_it_open():
    """Rule 31: The constructor creates its tables and commits only when the connection had no transaction open; inside a caller transaction it leaves that transaction open"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE notes (line TEXT)")
    conn.commit()
    conn.execute("INSERT INTO notes VALUES ('draft')")
    assert conn.in_transaction
    EventStore(conn)
    assert conn.in_transaction
    conn.rollback()
    assert conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0] == 0
