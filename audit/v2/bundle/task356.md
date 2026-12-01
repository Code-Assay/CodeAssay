# task356: Sharded Key Router

## Description

Implement class ShardRouter(connections: dict[str, sqlite3.Connection], table: str). connections maps shard names to connections and must be non-empty (ValueError otherwise); shard names are sorted once and kept in that order; table is validated against ^[A-Za-z_][A-Za-z0-9_]*$ (ValueError otherwise) and created on every shard as (key TEXT PRIMARY KEY, value TEXT NOT NULL) if absent. shard_for(key: str) -> str returns the shard at index (first 4 bytes of hashlib.sha256 of the UTF-8 key as a big-endian integer) modulo the number of shards in the sorted order; keys must be non-empty str (ValueError otherwise). put(key, value: str) upserts into the routed shard and commits (non-str value raises TypeError); get(key) -> value or None; delete(key) -> bool; counts() -> dict shard name -> row count; keys() -> sorted list of all keys across shards. rebalance(new_connections: dict) -> ShardRouter builds a router over the new connections and the same table, copies every row into its new shard, and returns the new router without modifying the old shards; new_connections must not contain any connection object of the old router (ValueError before any copy otherwise). Example: with shards 'a' and 'b', 200 keys 'k0' .. 'k199' land on both shards, get returns what put stored for every key, and after rebalance to three shards every key is still found and the new counts sum to 200.

## Reference solution (src/solution.py)

```python
import hashlib
import re

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class ShardRouter:
    def __init__(self, connections: dict, table: str) -> None:
        if not isinstance(connections, dict) or not connections:
            raise ValueError("connections must be a non-empty dict")
        if not isinstance(table, str) or not _IDENT.match(table):
            raise ValueError(f"invalid table name: {table!r}")
        self._table = table
        self._t = '"' + table + '"'
        self._names = sorted(connections)
        self._conns = dict(connections)
        for conn in self._conns.values():
            conn.execute(f"CREATE TABLE IF NOT EXISTS {self._t} (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
            conn.commit()

    @staticmethod
    def _check_key(key) -> None:
        if not isinstance(key, str) or not key:
            raise ValueError("key must be a non-empty str")

    def shard_for(self, key: str) -> str:
        self._check_key(key)
        digest = hashlib.sha256(key.encode("utf-8")).digest()
        return self._names[int.from_bytes(digest[:4], "big") % len(self._names)]

    def _conn(self, key: str):
        return self._conns[self.shard_for(key)]

    def put(self, key: str, value: str) -> None:
        self._check_key(key)
        if not isinstance(value, str):
            raise TypeError("value must be a str")
        conn = self._conn(key)
        conn.execute(f"INSERT OR REPLACE INTO {self._t} (key, value) VALUES (?, ?)", (key, value))
        conn.commit()

    def get(self, key: str):
        row = self._conn(key).execute(f"SELECT value FROM {self._t} WHERE key = ?", (key,)).fetchone()
        return None if row is None else row[0]

    def delete(self, key: str) -> bool:
        conn = self._conn(key)
        cur = conn.execute(f"DELETE FROM {self._t} WHERE key = ?", (key,))
        conn.commit()
        return cur.rowcount > 0

    def counts(self) -> dict:
        return {name: self._conns[name].execute(f"SELECT COUNT(*) FROM {self._t}").fetchone()[0] for name in self._names}

    def keys(self) -> list:
        found = []
        for name in self._names:
            found.extend(r[0] for r in self._conns[name].execute(f"SELECT key FROM {self._t}"))
        return sorted(found)

    def rebalance(self, new_connections: dict) -> "ShardRouter":
        if isinstance(new_connections, dict) and any(
                new is old for new in new_connections.values() for old in self._conns.values()):
            raise ValueError("new_connections must not reuse a connection of this router")
        target = ShardRouter(new_connections, self._table)
        for name in self._names:
            for key, value in self._conns[name].execute(f"SELECT key, value FROM {self._t}").fetchall():
                target.put(key, value)
        return target
```

## Full test suite (tests/test_solution.py)

```python
import hashlib
import sqlite3

import pytest

from src.solution import ShardRouter


def shards(*names):
    return {name: sqlite3.connect(":memory:") for name in names}


def test_worked_example():
    router = ShardRouter(shards("a", "b"), "kv")
    for i in range(200):
        router.put(f"k{i}", f"v{i}")
    counts = router.counts()
    assert counts["a"] > 0 and counts["b"] > 0 and counts["a"] + counts["b"] == 200
    assert all(router.get(f"k{i}") == f"v{i}" for i in range(200))
    moved = router.rebalance(shards("a", "b", "c"))
    assert all(moved.get(f"k{i}") == f"v{i}" for i in range(200))
    assert sum(moved.counts().values()) == 200


def test_shard_for_follows_sha256_modulo_sorted_names():
    router = ShardRouter(shards("west", "east", "north"), "kv")
    names = ["east", "north", "west"]
    for key in ("alpha", "beta", "gamma"):
        expected = names[int.from_bytes(hashlib.sha256(key.encode()).digest()[:4], "big") % 3]
        assert router.shard_for(key) == expected


def test_invalid_construction_and_keys():
    with pytest.raises(ValueError):
        ShardRouter({}, "kv")
    with pytest.raises(ValueError):
        ShardRouter(shards("a"), "kv; DROP TABLE kv")
    router = ShardRouter(shards("a"), "kv")
    with pytest.raises(ValueError):
        router.put("", "v")
    with pytest.raises(ValueError):
        router.get(5)
    with pytest.raises(TypeError):
        router.put("k", 5)


def test_put_replaces_and_delete_reports():
    router = ShardRouter(shards("a", "b"), "kv")
    router.put("k", "one")
    router.put("k", "two")
    assert router.get("k") == "two"
    assert router.delete("k") is True
    assert router.delete("k") is False
    assert router.get("k") is None


def test_single_shard_receives_everything():
    router = ShardRouter(shards("only"), "kv")
    for i in range(10):
        router.put(f"k{i}", "v")
    assert router.counts() == {"only": 10}
    assert router.keys() == sorted(f"k{i}" for i in range(10))


def test_rows_are_stored_on_the_routed_shard_only():
    conns = shards("a", "b")
    router = ShardRouter(conns, "kv")
    router.put("key", "value")
    home = router.shard_for("key")
    other = "b" if home == "a" else "a"
    assert conns[home].execute("SELECT value FROM kv WHERE key = 'key'").fetchone() == ("value",)
    assert conns[other].execute("SELECT COUNT(*) FROM kv").fetchone()[0] == 0


def test_rebalance_leaves_old_shards_untouched_and_returns_new_router():
    old = shards("a", "b")
    router = ShardRouter(old, "kv")
    for i in range(20):
        router.put(f"k{i}", "v")
    before = router.counts()
    moved = router.rebalance(shards("x"))
    assert isinstance(moved, ShardRouter)
    assert moved.counts() == {"x": 20}
    assert router.counts() == before


def test_keys_sorted_across_shards_and_counts_shape():
    router = ShardRouter(shards("b", "a"), "kv")
    for key in ("zeta", "alpha", "mid"):
        router.put(key, "v")
    assert router.keys() == ["alpha", "mid", "zeta"]
    assert list(router.counts()) == ["a", "b"]


def test_table_created_on_every_shard_and_reused():
    conns = shards("a", "b")
    ShardRouter(conns, "kv")
    for conn in conns.values():
        assert conn.execute("SELECT name FROM sqlite_master WHERE name = 'kv'").fetchone() == ("kv",)
    ShardRouter(conns, "kv")


def test_unicode_keys_and_values():
    router = ShardRouter(shards("a", "b"), "kv")
    router.put("ключ", "значение")
    assert router.get("ключ") == "значение"
    assert router.shard_for("ключ") in ("a", "b")


def test_writes_visible_from_another_connection(tmp_path):
    path = str(tmp_path / "a.db")
    router = ShardRouter({"a": sqlite3.connect(path)}, "kv")
    router.put("k", "v")
    assert sqlite3.connect(path).execute("SELECT value FROM kv").fetchone() == ("v",)


def test_rebalance_rejects_reused_connections_and_leaves_shards_untouched():
    old = shards("a", "b")
    router = ShardRouter(old, "kv")
    for i in range(20):
        router.put(f"k{i}", "v")
    before = router.counts()
    with pytest.raises(ValueError):
        router.rebalance({"a": old["a"], "b": old["b"], "c": sqlite3.connect(":memory:")})
    assert router.counts() == before
```
