import sqlite3

import pytest

from src.solution import VersionedStore


def store():
    return VersionedStore(sqlite3.connect(":memory:"))


def test_worked_example():
    s = store()
    assert s.put(1, {"a": 1}, 10) == 1
    assert s.put(1, {"a": 2}, 20) == 2
    assert s.history(1) == [(1, {"a": 1}, 20)]
    assert s.revert(1, 1, 30) == 3
    assert s.get(1) == ({"a": 1}, 3)


def test_unknown_id_raises_key_error():
    s = store()
    with pytest.raises(KeyError):
        s.get(9)
    with pytest.raises(KeyError):
        s.revert(9, 1, 0)
    assert s.history(9) == []


def test_data_is_stored_with_sorted_keys():
    conn = sqlite3.connect(":memory:")
    s = VersionedStore(conn)
    s.put(1, {"b": 1, "a": 2}, 0)
    assert conn.execute("SELECT data FROM items WHERE id = 1").fetchone()[0] == '{"a": 2, "b": 1}'


def test_revert_to_current_version_creates_a_new_version():
    s = store()
    s.put(1, {"v": "a"}, 1)
    assert s.revert(1, 1, 2) == 2
    assert s.get(1) == ({"v": "a"}, 2)
    assert s.history(1) == [(1, {"v": "a"}, 2)]


def test_delete_keeps_history_and_reports_existence():
    s = store()
    s.put(1, {"v": 1}, 1)
    s.put(1, {"v": 2}, 2)
    assert s.delete(1) is True
    assert s.delete(1) is False
    with pytest.raises(KeyError):
        s.get(1)
    assert s.history(1) == [(1, {"v": 1}, 2)]


def test_tables_are_reused_on_second_store_over_same_connection():
    conn = sqlite3.connect(":memory:")
    VersionedStore(conn).put(1, {"k": 1}, 0)
    assert VersionedStore(conn).get(1) == ({"k": 1}, 1)


def test_put_after_delete_of_single_version_item_restarts_and_updates_normally():
    s = store()
    s.put(1, {"v": 1}, 1)
    assert s.delete(1) is True
    assert s.put(1, {"v": 2}, 2) == 1
    assert s.put(1, {"v": 3}, 3) == 2
    assert s.history(1) == [(1, {"v": 2}, 3)]


def test_delete_on_an_idle_connection_is_committed(tmp_path):
    path = str(tmp_path / "v.db")
    conn = sqlite3.connect(path)
    s = VersionedStore(conn)
    s.put(1, {"a": 1}, 10)
    assert s.delete(1) is True
    assert not conn.in_transaction
    other = sqlite3.connect(path)
    assert other.execute("SELECT COUNT(*) FROM items").fetchone() == (0,)
