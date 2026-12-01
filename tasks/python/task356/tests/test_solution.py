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
