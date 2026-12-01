# task347: Row Version History

## Description

Implement class VersionedStore(conn) that creates, if absent, the tables items(id INTEGER PRIMARY KEY, data TEXT NOT NULL, version INTEGER NOT NULL) and item_history(id INTEGER NOT NULL, version INTEGER NOT NULL, data TEXT NOT NULL, changed_at INTEGER NOT NULL, PRIMARY KEY(id, version)). Data is stored as json.dumps(data, sort_keys=True) and returned as the parsed dict. put(item_id: int, data: dict, now: int) -> int: for a new id it inserts the row with version 1 and writes nothing to history; for an existing id it copies the current (version, data) into item_history with changed_at = now, then stores the new data with version + 1; it returns the new version. get(item_id) -> (data, version) or KeyError. history(item_id) -> list of (version, data, changed_at) ascending by version (empty list for an unknown id or an item with one version). revert(item_id, version, now) -> int restores the data of that historical version or of the current version as a new version through put, raising KeyError for an unknown id and ValueError for a version that is neither current nor in history. delete(item_id) -> bool removes the item row and keeps its history. After delete, put for the same id inserts version 1 again, and a later put on that id raises sqlite3.IntegrityError when the kept history already holds the version it would copy. Non-dict data raises TypeError; item_id and now must be ints in every method (bool excluded, TypeError). Every method that writes runs in a transaction: put and delete commit when the connection had no open transaction when they were called; inside a caller transaction they leave that transaction open and a failing put undoes only its own changes. Example: put(1, {'a': 1}, 10) == 1; put(1, {'a': 2}, 20) == 2; history(1) == [(1, {'a': 1}, 20)]; revert(1, 1, 30) == 3 and get(1) == ({'a': 1}, 3).

## Reference solution (src/solution.py)

```python
import json


def _int(value, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an int")


class VersionedStore:
    def __init__(self, conn) -> None:
        self._conn = conn
        conn.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, data TEXT NOT NULL, version INTEGER NOT NULL)")
        conn.execute("CREATE TABLE IF NOT EXISTS item_history (id INTEGER NOT NULL, version INTEGER NOT NULL, "
                     "data TEXT NOT NULL, changed_at INTEGER NOT NULL, PRIMARY KEY(id, version))")
        conn.commit()

    def _row(self, item_id: int):
        return self._conn.execute("SELECT data, version FROM items WHERE id = ?", (item_id,)).fetchone()

    def put(self, item_id: int, data: dict, now: int) -> int:
        _int(item_id, "item_id")
        _int(now, "now")
        if not isinstance(data, dict):
            raise TypeError("data must be a dict")
        encoded = json.dumps(data, sort_keys=True)
        started = not self._conn.in_transaction
        self._conn.execute("SAVEPOINT vs_put")
        try:
            row = self._row(item_id)
            if row is None:
                self._conn.execute("INSERT INTO items VALUES (?, ?, 1)", (item_id, encoded))
                version = 1
            else:
                self._conn.execute("INSERT INTO item_history VALUES (?, ?, ?, ?)", (item_id, row[1], row[0], now))
                version = row[1] + 1
                self._conn.execute("UPDATE items SET data = ?, version = ? WHERE id = ?", (encoded, version, item_id))
        except Exception:
            self._conn.execute("ROLLBACK TO SAVEPOINT vs_put")
            self._conn.execute("RELEASE SAVEPOINT vs_put")
            if started:
                self._conn.commit()
            raise
        self._conn.execute("RELEASE SAVEPOINT vs_put")
        if started:
            self._conn.commit()
        return version

    def get(self, item_id: int) -> tuple:
        _int(item_id, "item_id")
        row = self._row(item_id)
        if row is None:
            raise KeyError(item_id)
        return json.loads(row[0]), row[1]

    def history(self, item_id: int) -> list:
        _int(item_id, "item_id")
        rows = self._conn.execute("SELECT version, data, changed_at FROM item_history WHERE id = ? ORDER BY version",
                                  (item_id,)).fetchall()
        return [(v, json.loads(d), t) for v, d, t in rows]

    def revert(self, item_id: int, version: int, now: int) -> int:
        _int(item_id, "item_id")
        _int(now, "now")
        row = self._row(item_id)
        if row is None:
            raise KeyError(item_id)
        if version == row[1]:
            data = json.loads(row[0])
        else:
            match = [d for v, d, _ in self.history(item_id) if v == version]
            if not match:
                raise ValueError(f"unknown version {version}")
            data = match[0]
        return self.put(item_id, data, now)

    def delete(self, item_id: int) -> bool:
        _int(item_id, "item_id")
        started = not self._conn.in_transaction
        cur = self._conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        if started:
            self._conn.commit()
        return cur.rowcount > 0
```

## Full test suite (tests/test_solution.py)

```python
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
```
