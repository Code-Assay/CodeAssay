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


def test_limit_below_one_raises():
    with pytest.raises(ValueError):
        SlidingWindowLimiter(0, 1.0, FakeClock())
    with pytest.raises(ValueError):
        SlidingWindowLimiter(-1, 1.0, FakeClock())
    assert SlidingWindowLimiter(1, 1.0, FakeClock()).remaining("k") == 1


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


def test_window_seconds_not_positive_raises():
    with pytest.raises(ValueError):
        SlidingWindowLimiter(1, 0.0, FakeClock())
    with pytest.raises(ValueError):
        SlidingWindowLimiter(1, -0.5, FakeClock())
    lim = SlidingWindowLimiter(1, 0.001, FakeClock(0.0))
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
