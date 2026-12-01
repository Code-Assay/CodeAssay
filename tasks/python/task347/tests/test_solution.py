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


def test_get_and_history_for_single_version():
    s = store()
    s.put(5, {"x": [1, 2]}, 1)
    assert s.get(5) == ({"x": [1, 2]}, 1)
    assert s.history(5) == []


def test_unknown_id_raises_key_error():
    s = store()
    with pytest.raises(KeyError):
        s.get(9)
    with pytest.raises(KeyError):
        s.revert(9, 1, 0)
    assert s.history(9) == []


def test_history_accumulates_in_version_order():
    s = store()
    for i in range(1, 5):
        s.put(1, {"n": i}, i * 10)
    assert [h[0] for h in s.history(1)] == [1, 2, 3]
    assert s.history(1)[2] == (3, {"n": 3}, 40)
    assert s.get(1) == ({"n": 4}, 4)


def test_data_is_stored_with_sorted_keys():
    conn = sqlite3.connect(":memory:")
    s = VersionedStore(conn)
    s.put(1, {"b": 1, "a": 2}, 0)
    assert conn.execute("SELECT data FROM items WHERE id = 1").fetchone()[0] == '{"a": 2, "b": 1}'


def test_type_errors():
    s = store()
    with pytest.raises(TypeError):
        s.put(1, ["not", "dict"], 0)
    with pytest.raises(TypeError):
        s.put("1", {}, 0)
    with pytest.raises(TypeError):
        s.put(1, {}, True)


def test_revert_to_current_version_creates_a_new_version():
    s = store()
    s.put(1, {"v": "a"}, 1)
    assert s.revert(1, 1, 2) == 2
    assert s.get(1) == ({"v": "a"}, 2)
    assert s.history(1) == [(1, {"v": "a"}, 2)]


def test_revert_unknown_version_raises_value_error():
    s = store()
    s.put(1, {"v": "a"}, 1)
    with pytest.raises(ValueError):
        s.revert(1, 7, 2)
    assert s.get(1)[1] == 1


def test_delete_keeps_history_and_reports_existence():
    s = store()
    s.put(1, {"v": 1}, 1)
    s.put(1, {"v": 2}, 2)
    assert s.delete(1) is True
    assert s.delete(1) is False
    with pytest.raises(KeyError):
        s.get(1)
    assert s.history(1) == [(1, {"v": 1}, 2)]


def test_put_after_delete_starts_at_version_one_and_fails_on_history_clash():
    s = store()
    s.put(1, {"v": 1}, 1)
    s.put(1, {"v": 2}, 2)
    s.delete(1)
    assert s.put(1, {"v": 3}, 3) == 1
    with pytest.raises(sqlite3.IntegrityError):
        s.put(1, {"v": 4}, 4)
    assert s.get(1) == ({"v": 3}, 1)


def test_tables_are_reused_on_second_store_over_same_connection():
    conn = sqlite3.connect(":memory:")
    VersionedStore(conn).put(1, {"k": 1}, 0)
    assert VersionedStore(conn).get(1) == ({"k": 1}, 1)


def test_bool_item_id_or_now_is_rejected_by_every_method():
    s = store()
    s.put(1, {"a": 1}, 0)
    for call in (lambda: s.get(True), lambda: s.history(True), lambda: s.revert(True, 1, 0),
                 lambda: s.revert(1, 1, True), lambda: s.delete(True)):
        with pytest.raises(TypeError):
            call()
    assert s.get(1) == ({"a": 1}, 1)


def test_put_after_delete_of_single_version_item_restarts_and_updates_normally():
    s = store()
    s.put(1, {"v": 1}, 1)
    assert s.delete(1) is True
    assert s.put(1, {"v": 2}, 2) == 1
    assert s.put(1, {"v": 3}, 3) == 2
    assert s.history(1) == [(1, {"v": 2}, 3)]


def test_put_inside_a_caller_transaction_keeps_earlier_uncommitted_work():
    conn = sqlite3.connect(":memory:")
    s = VersionedStore(conn)
    s.put(7, {"v": 1}, 1)
    conn.execute("INSERT INTO item_history VALUES (7, 1, '{}', 0)")
    assert conn.in_transaction
    with pytest.raises(sqlite3.IntegrityError):
        s.put(7, {"v": 2}, 2)
    assert conn.in_transaction
    assert conn.execute("SELECT COUNT(*) FROM item_history WHERE id = 7").fetchone()[0] == 1
    assert s.put(9, {"v": 1}, 3) == 1
    assert conn.in_transaction
    conn.commit()
    assert s.get(7) == ({"v": 1}, 1) and s.get(9) == ({"v": 1}, 1)


def test_delete_on_an_idle_connection_is_committed(tmp_path):
    path = str(tmp_path / "v.db")
    conn = sqlite3.connect(path)
    s = VersionedStore(conn)
    s.put(1, {"a": 1}, 10)
    assert s.delete(1) is True
    assert not conn.in_transaction
    other = sqlite3.connect(path)
    assert other.execute("SELECT COUNT(*) FROM items").fetchone() == (0,)
