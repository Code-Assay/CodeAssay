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


def test_single_shard_receives_everything():
    router = ShardRouter(shards("only"), "kv")
    for i in range(10):
        router.put(f"k{i}", "v")
    assert router.counts() == {"only": 10}
    assert router.keys() == sorted(f"k{i}" for i in range(10))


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


def test_table_created_on_every_shard_and_reused():
    conns = shards("a", "b")
    ShardRouter(conns, "kv")
    for conn in conns.values():
        assert conn.execute("SELECT name FROM sqlite_master WHERE name = 'kv'").fetchone() == ("kv",)
    ShardRouter(conns, "kv")


def test_writes_visible_from_another_connection(tmp_path):
    path = str(tmp_path / "a.db")
    router = ShardRouter({"a": sqlite3.connect(path)}, "kv")
    router.put("k", "v")
    assert sqlite3.connect(path).execute("SELECT value FROM kv").fetchone() == ("v",)
