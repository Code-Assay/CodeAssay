import threading

import pytest

from src.solution import LRUCache


def test_example_from_description():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1
    cache.put("c", 3)
    assert cache.get("b") is None
    assert cache.stats() == {"hits": 1, "misses": 1, "evictions": 1, "size": 2}
    assert cache.get("c") == 3


def test_invalid_capacity_raises_value_error():
    for bad in (0, -1, True, 2.0, "2", None):
        with pytest.raises(ValueError):
            LRUCache(bad)


def test_delete_returns_flag_and_leaves_counters():
    cache = LRUCache(3)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1
    assert cache.delete("a") is True
    assert cache.delete("a") is False
    assert cache.delete("zzz") is False
    assert cache.stats() == {"hits": 1, "misses": 0, "evictions": 0, "size": 1}
    assert cache.get("a") is None


def test_get_or_compute_calls_fn_once_then_hits():
    calls = []
    cache = LRUCache(2)

    def compute():
        calls.append(1)
        return 42

    assert cache.get_or_compute("k", compute) == 42
    assert cache.get_or_compute("k", compute) == 42
    assert cache.get("k") == 42
    assert len(calls) == 1
    assert cache.stats() == {"hits": 2, "misses": 1, "evictions": 0, "size": 1}


def test_capacity_one_evicts_on_every_new_key():
    cache = LRUCache(1)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    assert cache.get("a") is None
    assert cache.get("b") is None
    assert cache.get("c") == 3
    assert cache.stats() == {"hits": 1, "misses": 2, "evictions": 2, "size": 1}


def test_get_or_compute_evicts_when_full_and_counts_miss():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get_or_compute("c", lambda: 3) == 3
    assert cache.get("a") is None
    assert cache.get("c") == 3
    assert cache.stats() == {"hits": 1, "misses": 2, "evictions": 1, "size": 2}


def test_get_or_compute_under_contention_computes_once():
    cache = LRUCache(4)
    threads = 8
    barrier = threading.Barrier(threads)
    calls = []
    lock = threading.Lock()
    results = [None] * threads

    def compute():
        with lock:
            calls.append(1)
        return "value"

    def worker(index):
        barrier.wait(timeout=5)
        results[index] = cache.get_or_compute("shared", compute)

    workers = [threading.Thread(target=worker, args=(i,)) for i in range(threads)]
    for t in workers:
        t.start()
    for t in workers:
        t.join(timeout=5)
    assert all(not t.is_alive() for t in workers)
    assert len(calls) == 1
    assert results == ["value"] * threads
    stats = cache.stats()
    assert stats["hits"] + stats["misses"] == threads
    assert stats["misses"] == 1
