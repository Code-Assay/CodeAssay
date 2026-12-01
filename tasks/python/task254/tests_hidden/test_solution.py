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
