import threading

import pytest

from src.solution import LRUCache


def test_rule09_put_returns_none():
    """Rule 9: put(key, value) -> None"""
    cache = LRUCache(1)
    assert cache.put("x", 10) is None
    assert cache.put("x", 11) is None
    assert cache.put("y", 12) is None


def test_rule11_put_of_present_key_marks_it_most_recently_used():
    """Rule 11: put(key, value) [...] marks the key as most recently used"""
    cache = LRUCache(3)
    cache.put("x", 1)
    cache.put("y", 2)
    cache.put("z", 3)
    cache.put("x", 1)
    cache.put("w", 4)
    assert cache.get("y") is None
    assert cache.get("x") == 1


def test_rule14_put_of_present_key_into_full_cache_evicts_nothing():
    """Rule 14: updating an existing key never evicts"""
    cache = LRUCache(2)
    cache.put("m", 1)
    cache.put("n", 2)
    cache.put("m", 5)
    stats = cache.stats()
    assert stats["evictions"] == 0
    assert stats["size"] == 2
    assert cache.get("n") == 2
    single = LRUCache(1)
    single.put("q", 1)
    single.put("q", 2)
    stats = single.stats()
    assert stats["evictions"] == 0
    assert stats["size"] == 1


def test_rule19_clear_returns_none():
    """Rule 19: clear() -> None"""
    cache = LRUCache(2)
    assert cache.clear() is None
    cache.put("x", 1)
    cache.put("y", 2)
    assert cache.clear() is None


def test_rule20_clear_removes_every_entry():
    """Rule 20: removes every entry"""
    cache = LRUCache(3)
    cache.put("x", 1)
    cache.put("y", 2)
    cache.put("z", 3)
    cache.clear()
    assert cache.stats()["size"] == 0
    assert cache.get("x") is None
    assert cache.get("y") is None
    assert cache.get("z") is None


def test_rule21_clear_keeps_the_counters():
    """Rule 21: but keeps the counters"""
    cache = LRUCache(2)
    cache.put("x", 1)
    cache.put("y", 2)
    cache.put("z", 3)
    cache.get("y")
    cache.get("z")
    cache.get("x")
    cache.clear()
    stats = cache.stats()
    assert stats["hits"] == 2
    assert stats["misses"] == 1
    assert stats["evictions"] == 1


def test_rule22_stats_returns_a_new_dict_at_every_call():
    """Rule 22: returns a new dict"""
    cache = LRUCache(3)
    cache.put("x", 1)
    first = cache.stats()
    first["size"] = 50
    first["misses"] = 7
    second = cache.stats()
    assert second is not first
    assert second["size"] == 1
    assert second["misses"] == 0


def test_rule25_fn_that_is_not_callable_raises_type_error_for_present_and_absent_key():
    """Rule 25: raises TypeError when fn is not callable"""
    cache = LRUCache(2)
    cache.put("k", 1)
    for bad in (7, "text", None, [1]):
        with pytest.raises(TypeError):
            cache.get_or_compute("k", bad)
        with pytest.raises(TypeError):
            cache.get_or_compute("absent", bad)


def test_rule29_second_call_for_the_key_during_fn_does_not_call_fn_again():
    """Rule 29: while holding the cache lock [...] concurrent calls for the same absent key therefore call fn only once in total"""
    cache = LRUCache(3)
    calls = []
    first_started = threading.Event()
    release_first = threading.Event()
    second_called = threading.Event()

    def first_fn():
        calls.append("first")
        first_started.set()
        release_first.wait(timeout=30)
        return "from first"

    def second_fn():
        calls.append("second")
        second_called.set()
        return "from second"

    first = threading.Thread(target=cache.get_or_compute, args=("job", first_fn), daemon=True)
    second = threading.Thread(target=cache.get_or_compute, args=("job", second_fn), daemon=True)
    first.start()
    try:
        assert first_started.wait(timeout=30)
        second.start()
        # fn of the first call is still running: give the second call time to reach fn if it is going to
        second_called.wait(timeout=1.0)
    finally:
        release_first.set()
        first.join(timeout=30)
        if second.ident is not None:
            second.join(timeout=30)
    assert not first.is_alive() and not second.is_alive()
    assert calls == ["first"]


def test_rule33_puts_from_several_threads_never_exceed_capacity():
    """Rule 33: Every method runs under one lock, so the number of entries never exceeds capacity"""
    never_set = threading.Event()

    class SlowKey:
        def __init__(self, name):
            self.name = name

        def __hash__(self):
            # lets the other threads run in the middle of a put
            never_set.wait(timeout=0.05)
            return hash(self.name)

        def __eq__(self, other):
            return isinstance(other, SlowKey) and other.name == self.name

    capacity = 2
    threads = 6
    cache = LRUCache(capacity)
    barrier = threading.Barrier(threads)

    def worker(index):
        barrier.wait(timeout=30)
        cache.put(SlowKey(index), index)

    workers = [threading.Thread(target=worker, args=(i,), daemon=True) for i in range(threads)]
    for t in workers:
        t.start()
    for t in workers:
        t.join(timeout=60)
    assert all(not t.is_alive() for t in workers)
    assert cache.stats()["size"] <= capacity
