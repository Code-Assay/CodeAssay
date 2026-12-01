# task230: Read-Through Row Cache

## Description

RowCache(conn: sqlite3.Connection, table: str, max_entries: int) is a read-through cache in front of an existing sqlite3 table that has an integer primary key column named id. get(row_id: int) -> dict | None returns the row as a dict of column name to value. On a cache miss it runs SELECT * FROM table WHERE id = ? with row_id bound as a parameter, stores a copy of the row under row_id, and counts one miss; when no row has that id it returns None, counts one miss, and stores nothing. On a cache hit it counts one hit and returns a fresh copy of the cached dict, so mutating a dict returned by get never changes what a later get returns. The cache holds at most max_entries rows; when storing a new row would exceed that limit the least recently used entry is removed first and evictions is incremented, where every get that hits or stores a row makes that row the most recently used. update(row_id: int, changes: dict) -> None runs an UPDATE that sets the given columns to their values with all values bound as parameters and removes row_id from the cache; it commits when the connection had no open transaction when update was called, and inside a caller transaction it leaves that transaction open. When no row has that id it raises KeyError and changes nothing, and it never undoes changes the caller made earlier in an open transaction. invalidate_all() -> None empties the cache. The attributes hits, misses, and evictions are integer counters starting at 0 and are never reset by invalidation. max_entries less than 1 raises ValueError in the constructor; table and every key of changes must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise ValueError is raised; an empty changes dict raises ValueError. Example: table t(id INTEGER PRIMARY KEY, name TEXT) holds (1, 'a'), (2, 'b'), (3, 'c'); c = RowCache(conn, 't', 2); c.get(1) returns {'id': 1, 'name': 'a'} (miss); c.get(1) returns an equal dict, a fresh copy (hit); c.get(2) (miss); c.get(3) (miss, evicts row 1); c.get(1) (miss again, evicts row 2); now c.hits == 1, c.misses == 4, c.evictions == 2; c.update(1, {'name': 'z'}); c.get(1) returns {'id': 1, 'name': 'z'} and c.misses == 5.

## Reference solution (src/solution.py)

```python
import re
import sqlite3
from collections import OrderedDict

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _ident(name):
    if not isinstance(name, str) or not _IDENT_RE.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


class RowCache:
    def __init__(self, conn, table, max_entries):
        self._table = _ident(table)
        if isinstance(max_entries, bool) or not isinstance(max_entries, int) or max_entries < 1:
            raise ValueError("max_entries must be at least 1")
        self._conn = conn
        self._max = max_entries
        self._cache = OrderedDict()
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    def get(self, row_id):
        if row_id in self._cache:
            self.hits += 1
            self._cache.move_to_end(row_id)
            return dict(self._cache[row_id])
        self.misses += 1
        cur = self._conn.execute(f"SELECT * FROM {self._table} WHERE id = ?", (row_id,))
        found = cur.fetchone()
        if found is None:
            return None
        row = dict(zip([d[0] for d in cur.description], found))
        if len(self._cache) >= self._max:
            self._cache.popitem(last=False)
            self.evictions += 1
        self._cache[row_id] = dict(row)
        return row

    def update(self, row_id, changes):
        if not isinstance(changes, dict) or not changes:
            raise ValueError("changes must be a non-empty dict")
        assignments = ", ".join(f"{_ident(name)} = ?" for name in changes)
        started = not self._conn.in_transaction
        self._conn.execute("SAVEPOINT rowcache_update")
        cur = self._conn.execute(
            f"UPDATE {self._table} SET {assignments} WHERE id = ?",
            list(changes.values()) + [row_id],
        )
        if cur.rowcount == 0:
            self._conn.execute("ROLLBACK TO SAVEPOINT rowcache_update")
            self._conn.execute("RELEASE SAVEPOINT rowcache_update")
            if started and self._conn.in_transaction:
                self._conn.commit()
            raise KeyError(row_id)
        self._conn.execute("RELEASE SAVEPOINT rowcache_update")
        if started:
            self._conn.commit()
        self._cache.pop(row_id, None)

    def invalidate_all(self):
        self._cache.clear()
```

## Full test suite (tests/test_solution.py)

```python
import sqlite3

import pytest

from src.solution import RowCache


def make_conn(rows=((1, "a"), (2, "b"), (3, "c"))):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, name TEXT)")
    conn.executemany("INSERT INTO t VALUES (?, ?)", list(rows))
    conn.commit()
    return conn


def stats(c):
    return (c.hits, c.misses, c.evictions)


def test_worked_example():
    c = RowCache(make_conn(), "t", 2)
    assert c.get(1) == {"id": 1, "name": "a"}
    assert c.get(1) == {"id": 1, "name": "a"}
    assert c.get(2) == {"id": 2, "name": "b"}
    assert c.get(3) == {"id": 3, "name": "c"}
    assert c.get(1) == {"id": 1, "name": "a"}
    assert stats(c) == (1, 4, 2)
    c.update(1, {"name": "z"})
    assert c.get(1) == {"id": 1, "name": "z"}
    assert c.misses == 5


def test_repeated_gets_hit_the_cache():
    c = RowCache(make_conn(), "t", 5)
    for _ in range(4):
        assert c.get(2) == {"id": 2, "name": "b"}
    assert stats(c) == (3, 1, 0)


def test_max_entries_one_evicts_on_every_new_row():
    c = RowCache(make_conn(), "t", 1)
    c.get(1)
    c.get(2)
    c.get(1)
    assert stats(c) == (0, 3, 2)
    c.get(1)
    assert stats(c) == (1, 3, 2)


def test_returned_dict_is_a_copy():
    c = RowCache(make_conn(), "t", 3)
    first = c.get(1)
    first["name"] = "mutated"
    first["extra"] = True
    second = c.get(1)
    assert second == {"id": 1, "name": "a"}
    assert second is not first
    assert c.hits == 1


def test_max_entries_below_one_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        RowCache(conn, "t", 0)
    with pytest.raises(ValueError):
        RowCache(conn, "t", -3)
    assert RowCache(conn, "t", 1).get(1) == {"id": 1, "name": "a"}


def test_injection_in_table_and_change_keys_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        RowCache(conn, "t; DROP TABLE t", 2)
    c = RowCache(conn, "t", 2)
    with pytest.raises(ValueError):
        c.update(1, {"name = 'x' WHERE 1=1; --": "y"})
    assert conn.execute("SELECT name FROM t WHERE id = 1").fetchone() == ("a",)


def test_missing_row_returns_none_and_is_not_cached():
    c = RowCache(make_conn(), "t", 2)
    assert c.get(99) is None
    assert c.get(99) is None
    assert stats(c) == (0, 2, 0)
    c.get(1)
    c.get(2)
    assert c.evictions == 0


def test_hit_refreshes_recency_so_lru_is_evicted():
    c = RowCache(make_conn(), "t", 2)
    c.get(1)
    c.get(2)
    c.get(1)
    c.get(3)
    assert c.evictions == 1
    assert c.get(1) == {"id": 1, "name": "a"}
    assert c.hits == 2
    assert c.get(2) == {"id": 2, "name": "b"}
    assert c.misses == 4


def test_update_missing_row_raises_key_error():
    c = RowCache(make_conn(), "t", 2)
    with pytest.raises(KeyError):
        c.update(42, {"name": "x"})
    assert c.get(42) is None


def test_invalidate_all_forces_misses_but_keeps_counters():
    c = RowCache(make_conn(), "t", 3)
    c.get(1)
    c.get(2)
    c.get(1)
    assert stats(c) == (1, 2, 0)
    c.invalidate_all()
    c.get(1)
    c.get(2)
    assert stats(c) == (1, 4, 0)


def test_update_persists_and_binds_values():
    conn = make_conn()
    c = RowCache(conn, "t", 3)
    c.get(2)
    evil = "x'; DROP TABLE t; --"
    c.update(2, {"name": evil})
    assert conn.execute("SELECT name FROM t WHERE id = 2").fetchone() == (evil,)
    assert c.get(2) == {"id": 2, "name": evil}
    assert stats(c) == (0, 2, 0)


def test_empty_changes_raises_and_keeps_cache():
    conn = make_conn()
    c = RowCache(conn, "t", 3)
    c.get(1)
    with pytest.raises(ValueError):
        c.update(1, {})
    assert c.get(1) == {"id": 1, "name": "a"}
    assert c.hits == 1


def test_bool_max_entries_raises_value_error():
    with pytest.raises(ValueError):
        RowCache(sqlite3.connect(":memory:"), "items", True)


def test_update_inside_a_caller_transaction_keeps_earlier_uncommitted_work():
    conn = make_conn()
    c = RowCache(conn, "t", 2)
    conn.execute("INSERT INTO t VALUES (9, 'nine')")
    assert conn.in_transaction
    with pytest.raises(KeyError):
        c.update(42, {"name": "x"})
    assert conn.in_transaction
    assert conn.execute("SELECT name FROM t WHERE id = 9").fetchone() == ("nine",)
    c.update(1, {"name": "z"})
    assert conn.in_transaction
    conn.commit()
    assert conn.execute("SELECT name FROM t WHERE id IN (1, 9) ORDER BY id").fetchall() == [("z",), ("nine",)]
    assert c.get(1) == {"id": 1, "name": "z"}
```
