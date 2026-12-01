import hashlib
import sqlite3

import pytest

from src.solution import ShardRouter


def shards(*names):
    return {name: sqlite3.connect(":memory:") for name in names}


def test_shard_for_follows_sha256_modulo_sorted_names():
    router = ShardRouter(shards("west", "east", "north"), "kv")
    names = ["east", "north", "west"]
    for key in ("alpha", "beta", "gamma"):
        expected = names[int.from_bytes(hashlib.sha256(key.encode()).digest()[:4], "big") % 3]
        assert router.shard_for(key) == expected


def test_put_replaces_and_delete_reports():
    router = ShardRouter(shards("a", "b"), "kv")
    router.put("k", "one")
    router.put("k", "two")
    assert router.get("k") == "two"
    assert router.delete("k") is True
    assert router.delete("k") is False
    assert router.get("k") is None


def test_rows_are_stored_on_the_routed_shard_only():
    conns = shards("a", "b")
    router = ShardRouter(conns, "kv")
    router.put("key", "value")
    home = router.shard_for("key")
    other = "b" if home == "a" else "a"
    assert conns[home].execute("SELECT value FROM kv WHERE key = 'key'").fetchone() == ("value",)
    assert conns[other].execute("SELECT COUNT(*) FROM kv").fetchone()[0] == 0


def test_keys_sorted_across_shards_and_counts_shape():
    router = ShardRouter(shards("b", "a"), "kv")
    for key in ("zeta", "alpha", "mid"):
        router.put(key, "v")
    assert router.keys() == ["alpha", "mid", "zeta"]
    assert list(router.counts()) == ["a", "b"]


def test_unicode_keys_and_values():
    router = ShardRouter(shards("a", "b"), "kv")
    router.put("ключ", "значение")
    assert router.get("ключ") == "значение"
    assert router.shard_for("ключ") in ("a", "b")


def test_rebalance_rejects_reused_connections_and_leaves_shards_untouched():
    old = shards("a", "b")
    router = ShardRouter(old, "kv")
    for i in range(20):
        router.put(f"k{i}", "v")
    before = router.counts()
    with pytest.raises(ValueError):
        router.rebalance({"a": old["a"], "b": old["b"], "c": sqlite3.connect(":memory:")})
    assert router.counts() == before
