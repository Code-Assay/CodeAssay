import json
import sqlite3

import pytest

from src.solution import VersionedStore


def test_rule02_item_history_table_holds_the_copied_row():
    """Rule 2: and item_history(id INTEGER NOT NULL, version INTEGER NOT NULL, data TEXT NOT NULL, changed_at INTEGER NOT NULL, PRIMARY KEY(id, version))"""
    conn = sqlite3.connect(":memory:")
    s = VersionedStore(conn)
    s.put(4, {"k": "old"}, 5)
    s.put(4, {"k": "new"}, 9)
    columns = [row[1] for row in conn.execute("PRAGMA table_info(item_history)")]
    assert columns == ["id", "version", "data", "changed_at"]
    rows = conn.execute("SELECT id, version, data, changed_at FROM item_history").fetchall()
    assert len(rows) == 1
    assert (rows[0][0], rows[0][1], rows[0][3]) == (4, 1, 9)
    assert json.loads(rows[0][2]) == {"k": "old"}


def test_rule15_history_is_ascending_by_version():
    """Rule 15: ascending by version"""
    s = VersionedStore(sqlite3.connect(":memory:"))
    for step, now in enumerate((50, 40, 30, 20, 10, 5)):
        s.put(3, {"step": step}, now)
    assert [entry[0] for entry in s.history(3)] == [1, 2, 3, 4, 5]


def test_rule21_revert_to_a_version_that_never_existed_raises_value_error():
    """Rule 21: ValueError for a version that is neither current nor in history"""
    s = VersionedStore(sqlite3.connect(":memory:"))
    s.put(2, {"n": 1}, 10)
    s.put(2, {"n": 2}, 20)
    s.put(2, {"n": 3}, 30)
    for missing in (4, 0, 99):
        with pytest.raises(ValueError):
            s.revert(2, missing, 40)


def test_rule25_put_after_delete_starts_again_at_version_one():
    """Rule 25: After delete, put for the same id inserts version 1 again"""
    s = VersionedStore(sqlite3.connect(":memory:"))
    s.put(8, {"n": 1}, 1)
    s.put(8, {"n": 2}, 2)
    s.put(8, {"n": 3}, 3)
    s.delete(8)
    assert s.put(8, {"n": 4}, 4) == 1
    assert s.get(8) == ({"n": 4}, 1)


def test_rule26_put_that_would_copy_a_kept_version_raises_integrity_error():
    """Rule 26: a later put on that id raises sqlite3.IntegrityError when the kept history already holds the version it would copy"""
    s = VersionedStore(sqlite3.connect(":memory:"))
    s.put(6, {"n": 1}, 1)
    s.put(6, {"n": 2}, 2)
    s.put(6, {"n": 3}, 3)
    s.delete(6)
    s.put(6, {"n": 4}, 4)
    with pytest.raises(sqlite3.IntegrityError):
        s.put(6, {"n": 5}, 5)


def test_rule27_data_that_is_not_a_dict_raises_type_error():
    """Rule 27: Non-dict data raises TypeError"""
    s = VersionedStore(sqlite3.connect(":memory:"))
    for bad in ("text", 5, None, (("a", 1),)):
        with pytest.raises(TypeError):
            s.put(1, bad, 0)


def test_rule28_item_id_and_now_that_are_not_ints_raise_type_error():
    """Rule 28: item_id and now must be ints in every method ([...] TypeError)"""
    s = VersionedStore(sqlite3.connect(":memory:"))
    s.put(1, {"a": 1}, 0)
    for call in (
        lambda: s.put(1.5, {"a": 2}, 1),
        lambda: s.put(1, {"a": 2}, "1"),
        lambda: s.put(1, {"a": 2}, None),
        lambda: s.get("1"),
        lambda: s.history(1.0),
        lambda: s.revert("1", 1, 2),
        lambda: s.revert(1, 1, 2.5),
        lambda: s.delete(None),
    ):
        with pytest.raises(TypeError):
            call()


def test_rule29_bool_item_id_or_now_raises_type_error():
    """Rule 29: (bool excluded, TypeError)"""
    s = VersionedStore(sqlite3.connect(":memory:"))
    s.put(1, {"a": 1}, 0)
    for call in (
        lambda: s.put(True, {"a": 2}, 1),
        lambda: s.put(1, {"a": 2}, False),
        lambda: s.get(False),
        lambda: s.history(False),
        lambda: s.revert(1, 1, False),
        lambda: s.delete(False),
    ):
        with pytest.raises(TypeError):
            call()


def test_rule31_put_and_delete_leave_a_caller_transaction_open():
    """Rule 31: inside a caller transaction they leave that transaction open"""
    conn = sqlite3.connect(":memory:")
    s = VersionedStore(conn)
    conn.execute("CREATE TABLE notes (t TEXT)")
    conn.commit()
    s.put(3, {"n": 1}, 1)
    conn.execute("INSERT INTO notes VALUES ('draft')")
    assert conn.in_transaction
    s.put(3, {"n": 2}, 2)
    assert conn.in_transaction
    s.put(4, {"n": 1}, 3)
    assert conn.in_transaction
    s.delete(4)
    assert conn.in_transaction
    conn.rollback()
    assert conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0] == 0


def test_rule32_failing_put_keeps_the_uncommitted_work_of_the_caller():
    """Rule 32: a failing put undoes only its own changes"""
    conn = sqlite3.connect(":memory:")
    s = VersionedStore(conn)
    conn.execute("CREATE TABLE notes (t TEXT)")
    conn.commit()
    s.put(5, {"n": 1}, 1)
    s.put(5, {"n": 2}, 2)
    s.delete(5)
    s.put(5, {"n": 3}, 3)
    conn.execute("INSERT INTO notes VALUES ('draft')")
    with pytest.raises(sqlite3.IntegrityError):
        s.put(5, {"n": 4}, 4)
    assert conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0] == 1
    assert s.get(5) == ({"n": 3}, 1)


def test_rule34_constructor_leaves_a_caller_transaction_open():
    """Rule 34: inside a caller transaction it leaves that transaction open"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE notes (t TEXT)")
    conn.commit()
    conn.execute("INSERT INTO notes VALUES ('draft')")
    assert conn.in_transaction
    VersionedStore(conn)
    assert conn.in_transaction
    conn.rollback()
    assert conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0] == 0
