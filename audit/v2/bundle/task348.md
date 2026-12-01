# task348: Composite Key Cache Table

## Description

Implement class KeyValueTable(conn, table: str) that validates table against ^[A-Za-z_][A-Za-z0-9_]*$ (ValueError otherwise) and creates it if absent with the columns namespace TEXT NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL, expires_at INTEGER NULL, PRIMARY KEY(namespace, key). A row is live at time now when expires_at is NULL or expires_at > now. set(ns: str, key: str, value: str, now: int, ttl: int | None = None) inserts or replaces the row with expires_at = now + ttl, or NULL when ttl is None; ttl must be an int > 0 (bool excluded) when given and ns and key must be non-empty str, otherwise ValueError; a non-str value raises TypeError. get(ns, key, now) -> value or None for a missing or expired row, and an expired row found by get is deleted. delete(ns, key) -> bool. keys(ns, now) -> sorted list of live keys in the namespace. purge(now) -> number of expired rows deleted across all namespaces. count(ns, now) -> number of live rows in the namespace. Every write commits. Example: set('a', 'k', 'v', 100, ttl=10); get('a', 'k', 109) == 'v'; get('a', 'k', 110) is None; get('b', 'k', 100) is None; after set('a', 'p', 'x', 100) with no ttl, keys('a', 10**9) == ['p'].

## Reference solution (src/solution.py)

```python
import re

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class KeyValueTable:
    def __init__(self, conn, table: str) -> None:
        if not isinstance(table, str) or not _IDENT.match(table):
            raise ValueError(f"invalid table name: {table!r}")
        self._conn = conn
        self._t = '"' + table + '"'
        conn.execute(f"CREATE TABLE IF NOT EXISTS {self._t} (namespace TEXT NOT NULL, key TEXT NOT NULL, "
                     "value TEXT NOT NULL, expires_at INTEGER NULL, PRIMARY KEY(namespace, key))")
        conn.commit()

    @staticmethod
    def _check_names(ns, key) -> None:
        if not isinstance(ns, str) or not ns or not isinstance(key, str) or not key:
            raise ValueError("namespace and key must be non-empty str")

    def set(self, ns: str, key: str, value: str, now: int, ttl=None) -> None:
        self._check_names(ns, key)
        if not isinstance(value, str):
            raise TypeError("value must be a str")
        if ttl is not None and (isinstance(ttl, bool) or not isinstance(ttl, int) or ttl <= 0):
            raise ValueError("ttl must be an int > 0")
        expires = None if ttl is None else now + ttl
        self._conn.execute(f"INSERT OR REPLACE INTO {self._t} (namespace, key, value, expires_at) VALUES (?, ?, ?, ?)",
                           (ns, key, value, expires))
        self._conn.commit()

    def get(self, ns: str, key: str, now: int):
        row = self._conn.execute(f"SELECT value, expires_at FROM {self._t} WHERE namespace = ? AND key = ?",
                                 (ns, key)).fetchone()
        if row is None:
            return None
        if row[1] is not None and row[1] <= now:
            self.delete(ns, key)
            return None
        return row[0]

    def delete(self, ns: str, key: str) -> bool:
        cur = self._conn.execute(f"DELETE FROM {self._t} WHERE namespace = ? AND key = ?", (ns, key))
        self._conn.commit()
        return cur.rowcount > 0

    def keys(self, ns: str, now: int) -> list:
        rows = self._conn.execute(f"SELECT key FROM {self._t} WHERE namespace = ? AND (expires_at IS NULL OR expires_at > ?) "
                                  "ORDER BY key", (ns, now)).fetchall()
        return [r[0] for r in rows]

    def purge(self, now: int) -> int:
        cur = self._conn.execute(f"DELETE FROM {self._t} WHERE expires_at IS NOT NULL AND expires_at <= ?", (now,))
        self._conn.commit()
        return cur.rowcount

    def count(self, ns: str, now: int) -> int:
        return self._conn.execute(f"SELECT COUNT(*) FROM {self._t} WHERE namespace = ? AND (expires_at IS NULL OR expires_at > ?)",
                                  (ns, now)).fetchone()[0]
```

## Full test suite (tests/test_solution.py)

```python
import sqlite3

import pytest

from src.solution import KeyValueTable


def table(name="kv"):
    return KeyValueTable(sqlite3.connect(":memory:"), name)


def test_worked_example():
    t = table()
    t.set("a", "k", "v", 100, ttl=10)
    assert t.get("a", "k", 109) == "v"
    assert t.get("a", "k", 110) is None
    assert t.get("b", "k", 100) is None
    t.set("a", "p", "x", 100)
    assert t.keys("a", 10**9) == ["p"]


def test_replace_updates_value_and_expiry():
    t = table()
    t.set("a", "k", "one", 0, ttl=5)
    t.set("a", "k", "two", 0)
    assert t.get("a", "k", 1000) == "two"
    assert t.count("a", 1000) == 1


def test_invalid_table_and_names():
    with pytest.raises(ValueError):
        table("kv; DROP TABLE x")
    t = table()
    for ns, key in (("", "k"), ("a", ""), (None, "k"), ("a", 1)):
        with pytest.raises(ValueError):
            t.set(ns, key, "v", 0)


def test_expired_row_is_deleted_on_get():
    conn = sqlite3.connect(":memory:")
    t = KeyValueTable(conn, "kv")
    t.set("a", "k", "v", 0, ttl=1)
    assert t.get("a", "k", 1) is None
    assert conn.execute("SELECT COUNT(*) FROM kv").fetchone()[0] == 0


def test_delete_and_missing_rows():
    t = table()
    t.set("a", "k", "v", 0)
    assert t.delete("a", "k") is True
    assert t.delete("a", "k") is False
    assert t.get("a", "k", 0) is None


def test_ttl_and_value_validation():
    t = table()
    for bad in (0, -1, True, 1.5):
        with pytest.raises(ValueError):
            t.set("a", "k", "v", 0, ttl=bad)
    with pytest.raises(TypeError):
        t.set("a", "k", 5, 0)


def test_keys_are_sorted_and_namespaced():
    t = table()
    for key in ("b", "a", "c"):
        t.set("ns", key, "v", 0)
    t.set("other", "z", "v", 0)
    t.set("ns", "gone", "v", 0, ttl=5)
    assert t.keys("ns", 5) == ["a", "b", "c"]
    assert t.keys("ns", 4) == ["a", "b", "c", "gone"]
    assert t.keys("other", 0) == ["z"]


def test_purge_removes_only_expired_rows_across_namespaces():
    t = table()
    t.set("a", "k1", "v", 0, ttl=10)
    t.set("b", "k2", "v", 0, ttl=20)
    t.set("b", "k3", "v", 0)
    assert t.purge(10) == 1
    assert t.purge(10) == 0
    assert t.purge(20) == 1
    assert t.count("b", 20) == 1


def test_count_respects_expiry_boundary():
    t = table()
    t.set("a", "k", "v", 100, ttl=10)
    assert t.count("a", 109) == 1
    assert t.count("a", 110) == 0


def test_same_key_in_two_namespaces_is_independent():
    t = table()
    t.set("a", "k", "va", 0)
    t.set("b", "k", "vb", 0)
    assert t.get("a", "k", 0) == "va" and t.get("b", "k", 0) == "vb"
    t.delete("a", "k")
    assert t.get("b", "k", 0) == "vb"


def test_writes_are_committed_for_other_connections(tmp_path):
    path = str(tmp_path / "kv.db")
    t = KeyValueTable(sqlite3.connect(path), "kv")
    t.set("a", "k", "v", 0)
    other = sqlite3.connect(path)
    assert other.execute("SELECT value FROM kv WHERE key = 'k'").fetchone()[0] == "v"


def test_bool_ttl_is_rejected_and_writes_nothing():
    t = table()
    for bad in (True, False):
        with pytest.raises(ValueError):
            t.set("a", "k", "v", 0, ttl=bad)
    assert t.get("a", "k", 0) is None
```
