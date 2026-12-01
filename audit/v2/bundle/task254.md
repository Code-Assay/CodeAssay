# task254: Sliding Window Rate Limiter

## Description

In src/solution.py implement class SlidingWindowLimiter using only the Python standard library. SlidingWindowLimiter(limit: int, window_seconds: float, clock: Callable[[], float]) allows at most limit calls per key in any span of window_seconds. The constructor raises ValueError if limit < 1 or window_seconds <= 0. All times come from the injected clock; the limiter never reads time.time or time.monotonic. allow(key: str) -> bool reads now = clock(), drops every recorded timestamp for the key that is <= now - window_seconds, and then, if fewer than limit timestamps remain, records now and returns True; otherwise it records nothing and returns False. remaining(key: str) -> int returns limit minus the number of unexpired timestamps for the key after dropping expired ones, so an unknown key returns limit. retry_after(key: str) -> float returns 0.0 when remaining(key) > 0, and otherwise returns oldest + window_seconds - now where oldest is the oldest unexpired timestamp. Keys are independent. The clock may move backward: expiry checks every recorded timestamp, not only the earliest recorded one, and oldest means the smallest unexpired timestamp. All three methods must be safe to call from several threads at once, which means one lock guards the per-key timestamp store and the check and the record inside allow happen under that lock; tests cannot see the lock itself, so they observe that many threads calling allow on one key with a frozen clock are admitted exactly limit times in total and that concurrent calls on different keys never lose a key. Example: with clock returning 0.0, lim = SlidingWindowLimiter(2, 10.0, clock); lim.allow("a") is True; with the clock at 1.0, lim.allow("a") is True, lim.allow("a") is False, lim.remaining("a") is 0 and lim.retry_after("a") is 9.0; with the clock at 10.0 the timestamp 0.0 is expired because it is <= 10.0 - 10.0, so lim.remaining("a") is 1 and lim.allow("a") is True; with the clock at 10.5, lim.allow("a") is False and lim.retry_after("a") is 0.5.

## Reference solution (src/solution.py)

```python
"""Per-key sliding window rate limiter driven by an injected clock."""

import collections
import threading


class SlidingWindowLimiter:
    def __init__(self, limit, window_seconds, clock):
        if limit < 1:
            raise ValueError("limit must be >= 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be > 0")
        self.limit = limit
        self.window_seconds = float(window_seconds)
        self.clock = clock
        self._lock = threading.Lock()
        self._stamps = collections.defaultdict(collections.deque)

    def _prune(self, key, now):
        cutoff = now - self.window_seconds
        dq = collections.deque(t for t in self._stamps[key] if t > cutoff)
        self._stamps[key] = dq
        return dq

    def allow(self, key):
        with self._lock:
            now = float(self.clock())
            dq = self._prune(key, now)
            if len(dq) < self.limit:
                dq.append(now)
                return True
            return False

    def remaining(self, key):
        with self._lock:
            now = float(self.clock())
            return self.limit - len(self._prune(key, now))

    def retry_after(self, key):
        with self._lock:
            now = float(self.clock())
            dq = self._prune(key, now)
            if len(dq) < self.limit:
                return 0.0
            return min(dq) + self.window_seconds - now
```

## Full test suite (tests/test_solution.py)

```python
import sys
import threading
import time

import pytest

from src.solution import SlidingWindowLimiter


class FakeClock:
    def __init__(self, now=0.0):
        self.now = now

    def __call__(self):
        return self.now


class YieldingInt(int):
    """An int whose comparisons yield the GIL, so that a check made outside the
    lock and a record made afterwards can be interleaved by another thread."""

    def __gt__(self, other):
        time.sleep(0)
        return int(self) > other

    def __ge__(self, other):
        time.sleep(0)
        return int(self) >= other

    def __lt__(self, other):
        time.sleep(0)
        return int(self) < other

    def __le__(self, other):
        time.sleep(0)
        return int(self) <= other


def run_threads(n, target):
    old = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        threads = [threading.Thread(target=target, args=(i,)) for i in range(n)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)
        assert all(not t.is_alive() for t in threads)
    finally:
        sys.setswitchinterval(old)


def test_example_from_description():
    clock = FakeClock(0.0)
    lim = SlidingWindowLimiter(2, 10.0, clock)
    assert lim.allow("a") is True
    clock.now = 1.0
    assert lim.allow("a") is True
    assert lim.allow("a") is False
    assert lim.remaining("a") == 0
    assert lim.retry_after("a") == pytest.approx(9.0)
    clock.now = 10.0
    assert lim.remaining("a") == 1
    assert lim.allow("a") is True
    clock.now = 10.5
    assert lim.allow("a") is False
    assert lim.retry_after("a") == pytest.approx(0.5)


def test_keys_are_independent():
    clock = FakeClock(5.0)
    lim = SlidingWindowLimiter(1, 2.0, clock)
    assert lim.allow("x") is True
    assert lim.allow("x") is False
    assert lim.allow("y") is True
    assert lim.remaining("x") == 0
    assert lim.remaining("y") == 0
    assert lim.remaining("z") == 1
    assert lim.retry_after("z") == 0.0


def test_expiry_boundary_is_inclusive():
    clock = FakeClock(0.0)
    lim = SlidingWindowLimiter(1, 10.0, clock)
    assert lim.allow("k") is True
    clock.now = 9.999
    assert lim.remaining("k") == 0
    assert lim.allow("k") is False
    clock.now = 10.0
    assert lim.remaining("k") == 1
    assert lim.allow("k") is True
    clock.now = 20.001
    assert lim.allow("k") is True


def test_limit_below_one_raises():
    with pytest.raises(ValueError):
        SlidingWindowLimiter(0, 1.0, FakeClock())
    with pytest.raises(ValueError):
        SlidingWindowLimiter(-1, 1.0, FakeClock())
    assert SlidingWindowLimiter(1, 1.0, FakeClock()).remaining("k") == 1


def test_frozen_clock_threads_admit_exactly_limit():
    clock = FakeClock(100.0)
    limit = 37
    lim = SlidingWindowLimiter(YieldingInt(limit), 60.0, clock)
    barrier = threading.Barrier(8)
    admitted = [0] * 8

    def worker(i):
        barrier.wait()
        count = 0
        for _ in range(100):
            if lim.allow("shared"):
                count += 1
        admitted[i] = count

    run_threads(8, worker)
    assert sum(admitted) == limit
    assert lim.remaining("shared") == 0
    assert lim.allow("shared") is False


def test_remaining_counts_down_and_recovers():
    clock = FakeClock(0.0)
    lim = SlidingWindowLimiter(3, 5.0, clock)
    assert lim.remaining("k") == 3
    for expected in (2, 1, 0):
        assert lim.allow("k") is True
        assert lim.remaining("k") == expected
    clock.now = 2.0
    assert lim.allow("k") is False
    assert lim.remaining("k") == 0
    clock.now = 5.0
    assert lim.remaining("k") == 3
    assert lim.allow("k") is True
    assert lim.remaining("k") == 2
    clock.now = 9.0
    assert lim.remaining("k") == 2
    clock.now = 10.0
    assert lim.remaining("k") == 3


def test_retry_after_uses_oldest_unexpired_timestamp():
    clock = FakeClock(0.0)
    lim = SlidingWindowLimiter(2, 4.0, clock)
    assert lim.allow("k") is True
    clock.now = 1.0
    assert lim.allow("k") is True
    assert lim.retry_after("k") == pytest.approx(3.0)
    clock.now = 3.5
    assert lim.retry_after("k") == pytest.approx(0.5)
    clock.now = 4.0
    assert lim.retry_after("k") == 0.0
    assert lim.allow("k") is True
    clock.now = 4.5
    assert lim.retry_after("k") == pytest.approx(0.5)
    assert lim.retry_after("other") == 0.0


def test_window_seconds_not_positive_raises():
    with pytest.raises(ValueError):
        SlidingWindowLimiter(1, 0.0, FakeClock())
    with pytest.raises(ValueError):
        SlidingWindowLimiter(1, -0.5, FakeClock())
    lim = SlidingWindowLimiter(1, 0.001, FakeClock(0.0))
    assert lim.allow("k") is True


def test_denied_calls_are_not_recorded():
    clock = FakeClock(0.0)
    lim = SlidingWindowLimiter(1, 10.0, clock)
    assert lim.allow("k") is True
    clock.now = 4.0
    for _ in range(5):
        assert lim.allow("k") is False
    assert lim.retry_after("k") == pytest.approx(6.0)
    clock.now = 10.0
    assert lim.remaining("k") == 1
    assert lim.allow("k") is True


def test_threads_on_distinct_keys_never_lose_a_key():
    clock = FakeClock(0.0)
    lim = SlidingWindowLimiter(YieldingInt(3), 60.0, clock)
    barrier = threading.Barrier(8)
    admitted = [0] * 8

    def worker(i):
        barrier.wait()
        key = "key%d" % i
        count = 0
        for _ in range(100):
            if lim.allow(key):
                count += 1
        admitted[i] = count

    run_threads(8, worker)
    assert admitted == [3] * 8
    assert all(lim.remaining("key%d" % i) == 0 for i in range(8))
    assert lim.remaining("unused") == 3


def test_clock_moving_backward_still_expires_every_old_timestamp():
    clock = FakeClock(10.0)
    lim = SlidingWindowLimiter(2, 10.0, clock)
    assert lim.allow("k") is True
    clock.now = 0.0
    assert lim.allow("k") is True
    clock.now = 0.5
    assert lim.remaining("k") == 0
    assert lim.retry_after("k") == pytest.approx(9.5)
    clock.now = 11.0
    assert lim.remaining("k") == 1
    assert lim.allow("k") is True
```
