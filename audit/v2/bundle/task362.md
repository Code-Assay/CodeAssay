# task362: Nonce Registry for Replay Protection

## Description

Implement class NonceRegistry(window_seconds: int) that guards against replayed requests. window_seconds must be an int greater than 0 (bool excluded), otherwise ValueError. check_and_store(nonce: str, timestamp: int, now: int) -> bool returns True and records the nonce with its timestamp when nonce is a non-empty str, abs(now - timestamp) <= window_seconds, and the nonce is not currently stored; it returns False without storing anything when the nonce is empty or not a str, when the timestamp lies outside the window, or when the nonce is already stored; it never raises for those inputs, but a non-int timestamp or now (bool included) raises TypeError. purge(now) -> int removes every stored nonce whose timestamp is older than now - window_seconds and returns the number removed; after a purge a removed nonce can be accepted again. size is a property with the number of stored nonces. seen(nonce) -> bool reports whether a nonce is currently stored. All methods are thread-safe under one lock: a test starts 8 threads that present the same nonce simultaneously and exactly one of them receives True. Example: with window 30, check_and_store('n1', 100, 100) is True, calling it again is False, check_and_store('n2', 60, 100) is False because 40 seconds exceeds the window, and after purge(200) returns 1, check_and_store('n1', 200, 200) is True again.

## Reference solution (src/solution.py)

```python
import threading


class NonceRegistry:
    """Bounded replay-protection registry keyed by nonce."""

    def __init__(self, window_seconds: int) -> None:
        if isinstance(window_seconds, bool) or not isinstance(window_seconds, int) or window_seconds <= 0:
            raise ValueError("window_seconds must be an int > 0")
        self._window = window_seconds
        self._seen: dict = {}
        self._lock = threading.Lock()

    @staticmethod
    def _check_int(value, name: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an int")

    def check_and_store(self, nonce, timestamp: int, now: int) -> bool:
        self._check_int(timestamp, "timestamp")
        self._check_int(now, "now")
        if not isinstance(nonce, str) or not nonce:
            return False
        if abs(now - timestamp) > self._window:
            return False
        with self._lock:
            if nonce in self._seen:
                return False
            self._seen[nonce] = timestamp
            return True

    def purge(self, now: int) -> int:
        self._check_int(now, "now")
        cutoff = now - self._window
        with self._lock:
            stale = [n for n, ts in self._seen.items() if ts < cutoff]
            for n in stale:
                del self._seen[n]
            return len(stale)

    def seen(self, nonce) -> bool:
        with self._lock:
            return nonce in self._seen

    @property
    def size(self) -> int:
        with self._lock:
            return len(self._seen)
```

## Full test suite (tests/test_solution.py)

```python
import threading

import pytest

from src.solution import NonceRegistry


def test_worked_example():
    r = NonceRegistry(30)
    assert r.check_and_store("n1", 100, 100) is True
    assert r.check_and_store("n1", 100, 100) is False
    assert r.check_and_store("n2", 60, 100) is False
    assert r.purge(200) == 1
    assert r.check_and_store("n1", 200, 200) is True


def test_size_and_seen():
    r = NonceRegistry(10)
    assert r.size == 0 and r.seen("a") is False
    r.check_and_store("a", 5, 5)
    assert r.size == 1 and r.seen("a") is True


def test_invalid_window_raises_value_error():
    for bad in (0, -1, True, 2.5):
        with pytest.raises(ValueError):
            NonceRegistry(bad)


def test_window_boundaries_are_inclusive_both_directions():
    r = NonceRegistry(30)
    assert r.check_and_store("past", 70, 100) is True
    assert r.check_and_store("future", 130, 100) is True
    assert r.check_and_store("too_old", 69, 100) is False
    assert r.check_and_store("too_new", 131, 100) is False


def test_empty_or_non_str_nonce_returns_false_without_storing():
    r = NonceRegistry(30)
    assert r.check_and_store("", 1, 1) is False
    assert r.check_and_store(None, 1, 1) is False
    assert r.check_and_store(123, 1, 1) is False
    assert r.size == 0


def test_non_int_times_raise_type_error():
    r = NonceRegistry(30)
    with pytest.raises(TypeError):
        r.check_and_store("n", 1.0, 1)
    with pytest.raises(TypeError):
        r.check_and_store("n", 1, True)
    with pytest.raises(TypeError):
        r.purge("now")


def test_purge_keeps_nonces_inside_window_boundary():
    r = NonceRegistry(30)
    r.check_and_store("old", 70, 70)
    r.check_and_store("edge", 71, 71)
    assert r.purge(101) == 1
    assert r.seen("old") is False and r.seen("edge") is True


def test_rejected_nonce_is_not_stored_and_does_not_block_later_use():
    r = NonceRegistry(30)
    assert r.check_and_store("n", 0, 100) is False
    assert r.size == 0
    assert r.check_and_store("n", 100, 100) is True


def test_concurrent_same_nonce_admits_exactly_one():
    r = NonceRegistry(60)
    barrier = threading.Barrier(8)
    results = []
    lock = threading.Lock()

    def worker():
        barrier.wait()
        ok = r.check_and_store("shared", 50, 50)
        with lock:
            results.append(ok)

    threads = [threading.Thread(target=worker) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert results.count(True) == 1 and len(results) == 8
    assert r.size == 1


def test_purge_returns_zero_when_nothing_is_stale():
    r = NonceRegistry(30)
    r.check_and_store("a", 100, 100)
    assert r.purge(100) == 0
    assert r.purge(130) == 0
    assert r.purge(131) == 1


def test_distinct_nonces_are_independent():
    r = NonceRegistry(30)
    assert all(r.check_and_store(f"n{i}", 10, 10) for i in range(5))
    assert r.size == 5


def test_window_of_one_second_is_allowed():
    registry = NonceRegistry(1)
    assert registry.check_and_store("n1", 10, 10) is True
    assert registry.check_and_store("n1", 10, 10) is False
```
