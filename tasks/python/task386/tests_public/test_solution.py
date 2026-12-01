import threading

import pytest

from src.solution import LRUCache


def test_put_existing_key_updates_value_and_refreshes_recency():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 9)
    cache.put("c", 3)
    assert cache.get("a") == 9
    assert cache.get("b") is None
    assert cache.stats() == {"hits": 1, "misses": 1, "evictions": 1, "size": 2}


def test_get_refreshes_recency_so_other_key_is_evicted():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1
    cache.put("c", 3)
    assert cache.get("b") is None
    assert cache.get("a") == 1
    assert cache.get("c") == 3
    assert cache.stats()["evictions"] == 1


def test_clear_empties_entries_but_keeps_counters():
    cache = LRUCache(1)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("b") == 2
    assert cache.get("a") is None
    cache.clear()
    assert cache.stats() == {"hits": 1, "misses": 1, "evictions": 1, "size": 0}
    assert cache.get("b") is None
    assert cache.stats()["misses"] == 2


def test_get_or_compute_rejects_non_callable():
    cache = LRUCache(2)
    with pytest.raises(TypeError):
        cache.get_or_compute("k", 5)
    assert cache.stats() == {"hits": 0, "misses": 0, "evictions": 0, "size": 0}


def test_stats_returns_a_fresh_dict():
    cache = LRUCache(2)
    first = cache.stats()
    first["hits"] = 100
    assert cache.stats()["hits"] == 0
    assert cache.stats() is not first


def test_threads_never_exceed_capacity_and_counts_balance():
    capacity = 5
    cache = LRUCache(capacity)
    threads = 8
    ops = 2000
    barrier = threading.Barrier(threads)
    get_counts = [0] * threads
    violations = []

    def worker(index):
        barrier.wait(timeout=5)
        gets = 0
        for j in range(ops):
            key = (index * 7 + j) % 20
            kind = j % 4
            if kind == 0:
                cache.put(key, j)
            elif kind == 1:
                cache.get(key)
                gets += 1
            elif kind == 2:
                cache.get_or_compute(key, lambda: -1)
                gets += 1
            else:
                cache.delete(key)
            if cache.stats()["size"] > capacity:
                violations.append(index)
        get_counts[index] = gets

    workers = [threading.Thread(target=worker, args=(i,)) for i in range(threads)]
    for t in workers:
        t.start()
    for t in workers:
        t.join(timeout=10)
    assert all(not t.is_alive() for t in workers)
    stats = cache.stats()
    assert violations == []
    assert stats["size"] <= capacity
    assert stats["hits"] + stats["misses"] == sum(get_counts) == threads * 1000


def test_values_can_be_none_and_missing_key_still_counts_miss():
    cache = LRUCache(2)
    cache.put("n", None)
    assert cache.get("n") is None
    assert cache.get("missing") is None
    assert cache.stats() == {"hits": 1, "misses": 1, "evictions": 0, "size": 1}
    assert cache.delete("n") is True
    assert cache.stats()["size"] == 0
