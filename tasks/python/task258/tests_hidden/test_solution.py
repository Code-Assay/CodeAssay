import sys
import threading
import time

import pytest

from src.solution import CircuitBreaker, CircuitOpenError


class FakeClock:
    def __init__(self, now=0.0):
        self.now = now

    def __call__(self):
        return self.now


class YieldingClock(FakeClock):
    """A clock whose read yields the GIL, so that a state check made outside
    the lock can be interleaved with another thread's reservation."""

    def __call__(self):
        time.sleep(0)
        return self.now


def boom():
    raise KeyError("x")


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
    cb = CircuitBreaker(2, 10.0, clock)
    with pytest.raises(KeyError):
        cb.call(boom)
    assert cb.state == "closed"
    with pytest.raises(KeyError):
        cb.call(boom)
    assert cb.state == "open"
    with pytest.raises(CircuitOpenError):
        cb.call(len, "abc")
    clock.now = 9.999
    assert cb.state == "open"
    clock.now = 10.0
    assert cb.state == "half_open"
    assert cb.call(len, "abc") == 3
    assert cb.state == "closed"
    with pytest.raises(KeyError):
        cb.call(boom)
    assert cb.state == "closed"


def test_recovery_boundary_is_inclusive():
    clock = FakeClock(100.0)
    cb = CircuitBreaker(1, 4.0, clock)
    with pytest.raises(KeyError):
        cb.call(boom)
    assert cb.state == "open"
    clock.now = 103.999
    assert cb.state == "open"
    with pytest.raises(CircuitOpenError):
        cb.call(len, "")
    clock.now = 104.0
    assert cb.state == "half_open"
    assert cb.call(len, "ab") == 2
    assert cb.state == "closed"


def test_half_open_failure_reopens_with_fresh_open_time():
    clock = FakeClock(0.0)
    cb = CircuitBreaker(1, 10.0, clock)
    with pytest.raises(KeyError):
        cb.call(boom)
    clock.now = 10.0
    assert cb.state == "half_open"
    with pytest.raises(KeyError):
        cb.call(boom)
    assert cb.state == "open"
    clock.now = 19.999
    assert cb.state == "open"
    with pytest.raises(CircuitOpenError):
        cb.call(len, "")
    clock.now = 20.0
    assert cb.state == "half_open"
    assert cb.call(len, "abcd") == 4
    assert cb.state == "closed"


def test_open_breaker_raises_runtime_error_subclass_without_calling_fn():
    clock = FakeClock(0.0)
    cb = CircuitBreaker(1, 10.0, clock)
    with pytest.raises(KeyError):
        cb.call(boom)
    calls = []
    with pytest.raises(RuntimeError) as info:
        cb.call(calls.append, 1)
    assert isinstance(info.value, CircuitOpenError)
    assert calls == []
    clock.now = 5.0
    with pytest.raises(CircuitOpenError):
        cb.call(calls.append, 2)
    assert calls == []
    assert cb.state == "open"


def test_half_open_allows_exactly_one_trial_and_rejects_concurrent_callers():
    clock = YieldingClock(0.0)
    cb = CircuitBreaker(1, 1.0, clock)
    for round_no in range(20):
        cb.reset()
        with pytest.raises(KeyError):
            cb.call(boom)
        assert cb.state == "open"
        clock.now += 1.0
        assert cb.state == "half_open"
        entered = []
        start = threading.Barrier(8)
        checked = threading.Barrier(8)
        rejected = [0] * 8

        def trial():
            entered.append(1)
            checked.wait(timeout=5)
            return "trial"

        def worker(i):
            start.wait()
            try:
                assert cb.call(trial) == "trial"
            except CircuitOpenError:
                rejected[i] = 1
                checked.wait(timeout=5)

        run_threads(8, worker)
        assert len(entered) == 1, round_no
        assert sum(rejected) == 7
        assert cb.state == "closed"
    assert cb.call(lambda: "after") == "after"


def test_threads_failing_on_frozen_clock_are_all_counted():
    clock = FakeClock(50.0)
    threshold = 1000
    cb = CircuitBreaker(threshold, 60.0, clock)
    barrier = threading.Barrier(8)
    fn_calls = [0] * 8

    def worker(i):
        barrier.wait()
        for _ in range(100):
            try:
                cb.call(boom)
                assert False
            except KeyError:
                fn_calls[i] += 1

    run_threads(8, worker)
    assert sum(fn_calls) == 800
    assert cb.state == "closed"
    for _ in range(threshold - 800 - 1):
        with pytest.raises(KeyError):
            cb.call(boom)
    assert cb.state == "closed"
    with pytest.raises(KeyError):
        cb.call(boom)
    assert cb.state == "open"
    clock.now = 110.0
    assert cb.state == "half_open"


def test_half_open_trial_is_allowed_again_after_an_earlier_recovery():
    now = [0.0]
    breaker = CircuitBreaker(1, 10, lambda: now[0])
    with pytest.raises(ZeroDivisionError):
        breaker.call(lambda: 1 / 0)
    now[0] = 10.0
    assert breaker.call(lambda: "recovered") == "recovered"
    assert breaker.state == "closed"
    with pytest.raises(ZeroDivisionError):
        breaker.call(lambda: 1 / 0)
    assert breaker.state == "open"
    now[0] = 20.0
    assert breaker.state == "half_open"
    assert breaker.call(lambda: "second trial") == "second trial"
    assert breaker.state == "closed"
