import hashlib
import sqlite3

import pytest

from src.solution import ShardRouter


def shards(*names):
    return {name: sqlite3.connect(":memory:") for name in names}


def stated_shard(names, key):
    # the shard that the description states for a key
    digest = hashlib.sha256(key.encode("utf-8")).digest()
    return sorted(names)[int.from_bytes(digest[:4], "big") % len(names)]


def test_rule02_shard_names_are_used_in_sorted_order():
    """Rule 2: shard names are sorted once and kept in that order"""
    names = ("top", "low", "mid")
    router = ShardRouter(shards(*names), "kv")
    for key in ("first", "second", "third", "fourth", "fifth"):
        assert router.shard_for(key) == stated_shard(names, key)


def test_rule05_table_has_the_stated_columns():
    """Rule 5: as (key TEXT PRIMARY KEY, value TEXT NOT NULL)"""
    conns = shards("n1", "n2")
    ShardRouter(conns, "entries")
    for conn in conns.values():
        # one row per column: (cid, name, type, notnull, default, pk)
        info = conn.execute("PRAGMA table_info(entries)").fetchall()
        assert [row[1] for row in info] == ["key", "value"]
        assert [row[2].upper() for row in info] == ["TEXT", "TEXT"]
        assert [row[5] for row in info] == [1, 0]
        assert info[1][3] == 1


def test_rule07_shard_for_returns_a_str():
    """Rule 7: shard_for(key: str) -> str"""
    router = ShardRouter(shards("s1", "s2"), "kv")
    assert isinstance(router.shard_for("anything"), str)
    assert isinstance(router.shard_for("other key"), str)


def test_rule08_shard_index_from_sha256_modulo_shard_count():
    """Rule 8: returns the shard at index ([...] hashlib.sha256 of the [...] key [...]) modulo the number of shards"""
    names = ("east", "low", "mid", "top", "west")
    router = ShardRouter(shards(*names), "kv")
    for key in ("invoice-17", "user:42", "Session 3", "zebra", "tmp_0001", "A"):
        assert router.shard_for(key) == stated_shard(names, key)


def test_rule09_only_the_first_four_bytes_of_the_digest_count():
    """Rule 9: first 4 bytes"""
    names = ("alpha", "beta", "delta", "gamma")
    router = ShardRouter(shards(*names), "kv")
    for key in ("x", "report.pdf", "id=7", "Mixed Case", "north pole"):
        assert router.shard_for(key) == stated_shard(names, key)


def test_rule10_non_ascii_key_is_hashed_as_utf8():
    """Rule 10: of the UTF-8 key"""
    for names in (("left", "right"), ("east", "low", "mid", "top", "west")):
        router = ShardRouter(shards(*names), "kv")
        for key in ("naïve", "größe", "日本語", "señor", "π"):
            assert router.shard_for(key) == stated_shard(names, key)


def test_rule11_four_bytes_are_read_big_endian():
    """Rule 11: as a big-endian integer"""
    # with 2 or 4 shards the index depends on the byte order
    for names in (("left", "right"), ("alpha", "beta", "delta", "gamma")):
        router = ShardRouter(shards(*names), "kv")
        for key in ("lamp", "door-12", "queue", "Zed", "p/q/r", "0042"):
            assert router.shard_for(key) == stated_shard(names, key)


def test_rule14_second_put_replaces_the_value():
    """Rule 14: put(key, value: str) upserts"""
    router = ShardRouter(shards("s1", "s2", "s3"), "kv")
    router.put("color", "red")
    router.put("color", "blue")
    assert router.get("color") == "blue"
    assert sum(router.counts().values()) == 1


def test_rule19_get_of_a_key_that_is_not_stored_is_none():
    """Rule 19: or None"""
    router = ShardRouter(shards("s1", "s2"), "kv")
    assert router.get("never stored") is None
    router.put("present", "v")
    assert router.get("absent") is None


def test_rule20_delete_returns_a_bool():
    """Rule 20: delete(key) -> bool"""
    router = ShardRouter(shards("s1", "s2"), "kv")
    router.put("gone", "v")
    assert isinstance(router.delete("gone"), bool)
    assert isinstance(router.delete("never stored"), bool)


def test_rule22_keys_holds_the_keys_of_every_shard():
    """Rule 22: keys() -> [...] list of all keys across shards"""
    router = ShardRouter(shards("s1", "s2", "s3"), "kv")
    stored = [f"item-{i}" for i in range(30)]
    for key in stored:
        router.put(key, "v")
    assert sorted(router.keys()) == sorted(stored)


def test_rule23_keys_are_sorted_over_all_shards():
    """Rule 23: sorted list"""
    router = ShardRouter(shards("s1", "s2", "s3"), "kv")
    stored = ["pear", "apple", "quince", "fig", "banana", "olive", "cherry", "lemon", "grape", "date", "melon", "kiwi"]
    for key in stored:
        router.put(key, "v")
    assert router.keys() == sorted(stored)


def test_rule25_rebalance_uses_the_same_table_name():
    """Rule 25: and the same table"""
    router = ShardRouter(shards("old1", "old2"), "entries")
    for i in range(12):
        router.put(f"e{i}", "v")
    new = shards("n1", "n2", "n3")
    router.rebalance(new)
    total = sum(conn.execute("SELECT COUNT(*) FROM entries").fetchone()[0] for conn in new.values())
    assert total == 12


def test_rule28_rebalance_rejects_a_connection_of_the_old_router():
    """Rule 28: new_connections must not contain any connection object of the old router (ValueError [...] otherwise)"""
    old = shards("a", "b")
    router = ShardRouter(old, "kv")
    router.put("k", "v")
    with pytest.raises(ValueError):
        router.rebalance({"x": sqlite3.connect(":memory:"), "y": old["b"]})
    with pytest.raises(ValueError):
        router.rebalance({"only": old["a"]})


def test_rule29_no_row_is_copied_when_rebalance_is_rejected():
    """Rule 29: (ValueError before any copy otherwise)"""
    old = shards("a", "b")
    router = ShardRouter(old, "kv")
    for i in range(16):
        router.put(f"row{i}", "v")
    before = router.counts()
    fresh = sqlite3.connect(":memory:")
    ShardRouter({"fresh": fresh}, "kv")  # the table now exists on the fresh connection, without rows
    with pytest.raises(ValueError):
        router.rebalance({"p": old["a"], "q": fresh})
    assert fresh.execute("SELECT COUNT(*) FROM kv").fetchone()[0] == 0
    assert router.counts() == before
