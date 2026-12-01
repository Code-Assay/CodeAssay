# task386: Thread-Safe Bounded Cache with Stats

## Description

Implement class LRUCache(capacity: int), a thread-safe least-recently-used cache. The constructor raises ValueError unless capacity is an int (a bool does not count) greater than 0. get(key) -> Any returns the stored value and marks the key as most recently used, counting one hit; when the key is absent it returns None and counts one miss. put(key, value) -> None stores the value and marks the key as most recently used; when the key is new and the cache already holds capacity entries, the least recently used entry is removed first and one eviction is counted; updating an existing key never evicts. delete(key) -> bool removes the key and returns True, or returns False when the key is absent; it does not change the hit, miss, or eviction counters. clear() -> None removes every entry but keeps the counters. stats() -> dict returns a new dict with keys 'hits', 'misses', 'evictions', and 'size' (the current number of entries). get_or_compute(key, fn: Callable[[], Any]) -> Any raises TypeError when fn is not callable; otherwise it behaves like get when the key is present (one hit) and, when the key is absent, counts one miss, calls fn() exactly once while holding the cache lock, stores the result as put would (evicting if needed), and returns it; concurrent calls for the same absent key therefore call fn only once in total. Every method runs under one lock, so the number of entries never exceeds capacity and hits plus misses always equals the number of get and get_or_compute calls. Example: with capacity 2, put('a', 1), put('b', 2), get('a') returns 1, put('c', 3) evicts 'b', get('b') returns None, and stats() returns {'hits': 1, 'misses': 1, 'evictions': 1, 'size': 2}.

## Reference solution (src/solution.py)

```python
import threading
from collections import OrderedDict
from typing import Any, Callable


class LRUCache:
    def __init__(self, capacity: int) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("capacity must be a positive int")
        self.capacity = capacity
        self._data: OrderedDict = OrderedDict()
        self._lock = threading.Lock()
        self._hits = 0
        self._misses = 0
        self._evictions = 0

    def _lookup(self, key: Any) -> tuple[bool, Any]:
        if key in self._data:
            self._hits += 1
            self._data.move_to_end(key)
            return True, self._data[key]
        self._misses += 1
        return False, None

    def _store(self, key: Any, value: Any) -> None:
        if key in self._data:
            self._data.move_to_end(key)
        elif len(self._data) >= self.capacity:
            self._data.popitem(last=False)
            self._evictions += 1
        self._data[key] = value

    def get(self, key: Any) -> Any:
        with self._lock:
            return self._lookup(key)[1]

    def put(self, key: Any, value: Any) -> None:
        with self._lock:
            self._store(key, value)

    def delete(self, key: Any) -> bool:
        with self._lock:
            if key in self._data:
                del self._data[key]
                return True
            return False

    def clear(self) -> None:
        with self._lock:
            self._data.clear()

    def stats(self) -> dict:
        with self._lock:
            return {
                "hits": self._hits,
                "misses": self._misses,
                "evictions": self._evictions,
                "size": len(self._data),
            }

    def get_or_compute(self, key: Any, fn: Callable[[], Any]) -> Any:
        if not callable(fn):
            raise TypeError("fn must be callable")
        with self._lock:
            found, value = self._lookup(key)
            if found:
                return value
            value = fn()
            self._store(key, value)
            return value
```

## Full test suite (tests/test_solution.py)

```python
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


def test_put_existing_key_updates_value_and_refreshes_recency():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 9)
    cache.put("c", 3)
    assert cache.get("a") == 9
    assert cache.get("b") is None
    assert cache.stats() == {"hits": 1, "misses": 1, "evictions": 1, "size": 2}


def test_invalid_capacity_raises_value_error():
    for bad in (0, -1, True, 2.0, "2", None):
        with pytest.raises(ValueError):
            LRUCache(bad)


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


def test_get_or_compute_rejects_non_callable():
    cache = LRUCache(2)
    with pytest.raises(TypeError):
        cache.get_or_compute("k", 5)
    assert cache.stats() == {"hits": 0, "misses": 0, "evictions": 0, "size": 0}


def test_capacity_one_evicts_on_every_new_key():
    cache = LRUCache(1)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    assert cache.get("a") is None
    assert cache.get("b") is None
    assert cache.get("c") == 3
    assert cache.stats() == {"hits": 1, "misses": 2, "evictions": 2, "size": 1}


def test_stats_returns_a_fresh_dict():
    cache = LRUCache(2)
    first = cache.stats()
    first["hits"] = 100
    assert cache.stats()["hits"] == 0
    assert cache.stats() is not first


def test_get_or_compute_evicts_when_full_and_counts_miss():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get_or_compute("c", lambda: 3) == 3
    assert cache.get("a") is None
    assert cache.get("c") == 3
    assert cache.stats() == {"hits": 1, "misses": 2, "evictions": 1, "size": 2}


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


def test_values_can_be_none_and_missing_key_still_counts_miss():
    cache = LRUCache(2)
    cache.put("n", None)
    assert cache.get("n") is None
    assert cache.get("missing") is None
    assert cache.stats() == {"hits": 1, "misses": 1, "evictions": 0, "size": 1}
    assert cache.delete("n") is True
    assert cache.stats()["size"] == 0
```
