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


def test_success_resets_consecutive_failure_count():
    clock = FakeClock(0.0)
    cb = CircuitBreaker(3, 5.0, clock)
    for _ in range(2):
        with pytest.raises(KeyError):
            cb.call(boom)
    assert cb.call(lambda: "ok") == "ok"
    assert cb.state == "closed"
    for _ in range(2):
        with pytest.raises(KeyError):
            cb.call(boom)
    assert cb.state == "closed"
    with pytest.raises(KeyError):
        cb.call(boom)
    assert cb.state == "open"


def test_threshold_below_one_or_bool_raises():
    with pytest.raises(ValueError):
        CircuitBreaker(0, 1.0, FakeClock())
    with pytest.raises(ValueError):
        CircuitBreaker(-3, 1.0, FakeClock())
    with pytest.raises(TypeError):
        CircuitBreaker(True, 1.0, FakeClock())
    with pytest.raises(TypeError):
        CircuitBreaker(2.0, 1.0, FakeClock())
    assert CircuitBreaker(1, 1.0, FakeClock()).state == "closed"


def test_recovery_seconds_negative_raises_and_zero_allowed():
    with pytest.raises(ValueError):
        CircuitBreaker(1, -0.001, FakeClock())
    with pytest.raises(ValueError):
        CircuitBreaker(1, -5, FakeClock())
    clock = FakeClock(3.0)
    cb = CircuitBreaker(1, 0, clock)
    with pytest.raises(KeyError):
        cb.call(boom)
    assert cb.state == "half_open"
    assert cb.call(len, "x") == 1
    assert cb.state == "closed"


def test_reset_closes_and_clears_count():
    clock = FakeClock(0.0)
    cb = CircuitBreaker(2, 10.0, clock)
    with pytest.raises(KeyError):
        cb.call(boom)
    cb.reset()
    with pytest.raises(KeyError):
        cb.call(boom)
    assert cb.state == "closed"
    with pytest.raises(KeyError):
        cb.call(boom)
    assert cb.state == "open"
    cb.reset()
    assert cb.state == "closed"
    assert cb.call(len, "abc") == 3
    with pytest.raises(KeyError):
        cb.call(boom)
    assert cb.state == "closed"


def test_arguments_and_result_are_forwarded():
    cb = CircuitBreaker(5, 1.0, FakeClock())
    seen = []

    def fn(a, b, *, c=0):
        seen.append((a, b, c))
        return a + b + c

    assert cb.call(fn, 1, 2, c=3) == 6
    assert cb.call(fn, 4, 5) == 9
    assert seen == [(1, 2, 3), (4, 5, 0)]
    assert cb.call(lambda: None) is None
    assert cb.state == "closed"


def test_exception_from_fn_is_reraised_unchanged():
    class Custom(Exception):
        pass

    cb = CircuitBreaker(3, 1.0, FakeClock())
    err = Custom("payload", 7)

    def fail():
        raise err

    with pytest.raises(Custom) as info:
        cb.call(fail)
    assert info.value is err
    assert info.value.args == ("payload", 7)
    with pytest.raises(ZeroDivisionError):
        cb.call(lambda: 1 / 0)
    assert cb.state == "closed"
