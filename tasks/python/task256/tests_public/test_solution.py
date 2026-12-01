import sys
import threading
import time

import pytest

from src.solution import debounce, throttle


class FakeClock:
    def __init__(self, now=0.0):
        self.now = now

    def __call__(self):
        return self.now


class YieldingFloat(float):
    """A float whose arithmetic and comparisons yield the GIL, so that a check
    made outside the lock can be interleaved with another thread's update."""

    def __sub__(self, other):
        time.sleep(0)
        return YieldingFloat(float(self) - other)

    def __rsub__(self, other):
        time.sleep(0)
        return YieldingFloat(other - float(self))

    def __ge__(self, other):
        time.sleep(0)
        return float(self) >= other

    def __gt__(self, other):
        time.sleep(0)
        return float(self) > other

    def __lt__(self, other):
        time.sleep(0)
        return float(self) < other

    def __le__(self, other):
        time.sleep(0)
        return float(self) <= other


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


def test_throttle_passes_arguments_and_counts_runs():
    clock = FakeClock(100.0)
    seen = []

    @throttle(1.0, clock)
    def f(a, b=0):
        seen.append((a, b))
        return a + b

    assert f.call_count == 0
    assert f(1, b=2) == 3
    assert f.call_count == 1
    assert f(5, b=5) == 3
    assert f.call_count == 1
    clock.now = 101.5
    assert f(5, b=5) == 10
    assert f(7) == 10
    assert seen == [(1, 2), (5, 5)]
    assert f.call_count == 2


def test_throttle_negative_seconds_raises():
    with pytest.raises(ValueError):
        throttle(-1.0, FakeClock())
    with pytest.raises(ValueError):
        throttle(-0.001, FakeClock())


def test_debounce_keeps_latest_arguments_and_kwargs():
    clock = FakeClock(0.0)
    seen = []

    @debounce(1.0, clock)
    def g(a, b=0):
        seen.append((a, b))
        return a * b

    assert g.pending() is False
    assert g(1, b=1) is None
    assert g(2, b=3) is None
    assert g(4, b=5) is None
    assert g.call_count == 0
    clock.now = 1.0
    assert g.flush() == 20
    assert seen == [(4, 5)]
    assert g.pending() is False
    assert g.call_count == 1


def test_debounce_second_cycle_restarts_timer_from_latest_record():
    clock = FakeClock(0.0)

    @debounce(2.0, clock)
    def g(x):
        return x

    g(1)
    clock.now = 2.0
    assert g.flush() == 1
    g(2)
    clock.now = 3.0
    g(3)
    clock.now = 4.0
    assert g.flush() is None
    clock.now = 5.0
    assert g.flush() == 3
    assert g.call_count == 2

    @debounce(0, clock)
    def h(x):
        return x

    h(9)
    assert h.flush() == 9


def test_debounce_frozen_clock_many_threads_then_one_flush():
    clock = FakeClock(0.0)
    runs = []

    @debounce(1.0, clock)
    def g(i, k):
        runs.append((i, k))
        return i

    barrier = threading.Barrier(8)

    def worker(i):
        barrier.wait()
        for k in range(100):
            assert g(i, k) is None

    run_threads(8, worker)
    assert g.pending() is True
    assert g.call_count == 0
    clock.now = 1.0
    result = g.flush()
    assert result in range(8)
    assert runs == [(result, 99)]
    assert g.call_count == 1
    assert g.pending() is False
