# task258: Circuit Breaker

## Description

In src/solution.py implement class CircuitOpenError(RuntimeError) and class CircuitBreaker using only the Python standard library. CircuitBreaker(failure_threshold: int, recovery_seconds: float, clock: Callable[[], float]) raises TypeError if failure_threshold is not an int (bool is not accepted), ValueError if failure_threshold < 1, and ValueError if recovery_seconds < 0. All times come from the injected clock; the breaker never reads time.time or time.monotonic. call(fn: Callable, *args, **kwargs) -> Any runs fn(*args, **kwargs) through the breaker and returns its result. A failure is any exception raised by fn; it is re-raised unchanged after the bookkeeping below. The read-only property state returns 'closed', 'open', or 'half_open', computed from the clock at the moment it is read. Closed: calls pass through; consecutive failures are counted, a success resets the count to 0, and when the count reaches failure_threshold the breaker opens and records clock() as the open time. Open: call raises CircuitOpenError without calling fn while clock() minus the open time is < recovery_seconds. Half_open: once clock() minus the open time is >= recovery_seconds, exactly one trial call may run fn; if the trial succeeds the breaker closes and the count is reset to 0; if the trial fails the breaker opens again with a fresh open time of clock(); any other call that arrives while the trial is still running raises CircuitOpenError without calling fn. reset() -> None closes the breaker and clears the count. All methods are safe to call from several threads: one lock guards the state, the state check and the reservation of the half_open trial happen under that lock, and fn runs outside the lock. Tests cannot see the lock; they observe that every failure from many threads failing concurrently on a frozen clock is counted, so that a sequential remainder of failures opens the breaker on exactly the call that brings the total to failure_threshold, and that only one trial runs in half_open while other concurrent callers receive CircuitOpenError. Example: with clock returning 0.0, cb = CircuitBreaker(2, 10.0, clock) and def boom(): raise KeyError('x'); cb.call(boom) raises KeyError and cb.state is 'closed'; cb.call(boom) raises KeyError and cb.state is 'open'; cb.call(len, 'abc') raises CircuitOpenError; with the clock at 9.999 cb.state is 'open'; with the clock at 10.0 cb.state is 'half_open', cb.call(len, 'abc') returns 3 and cb.state is 'closed'; cb.call(boom) then raises KeyError and cb.state is still 'closed' because the count restarted from 0.

## Reference solution (src/solution.py)

```python
"""Circuit breaker with closed, open and half_open states driven by an injected clock."""

import threading


class CircuitOpenError(RuntimeError):
    pass


class CircuitBreaker:
    def __init__(self, failure_threshold, recovery_seconds, clock):
        if isinstance(failure_threshold, bool) or not isinstance(failure_threshold, int):
            raise TypeError("failure_threshold must be an int")
        if failure_threshold < 1:
            raise ValueError("failure_threshold must be >= 1")
        if recovery_seconds < 0:
            raise ValueError("recovery_seconds must be >= 0")
        self.failure_threshold = failure_threshold
        self.recovery_seconds = float(recovery_seconds)
        self.clock = clock
        self._lock = threading.Lock()
        self._failures = 0
        self._opened_at = None
        self._trial_running = False

    def _state_locked(self):
        if self._opened_at is None:
            return "closed"
        if self.clock() - self._opened_at >= self.recovery_seconds:
            return "half_open"
        return "open"

    @property
    def state(self):
        with self._lock:
            return self._state_locked()

    def reset(self):
        with self._lock:
            self._failures = 0
            self._opened_at = None
            self._trial_running = False

    def call(self, fn, *args, **kwargs):
        with self._lock:
            trial_busy = self._trial_running
            state = self._state_locked()
            if state == "open" or (state == "half_open" and trial_busy):
                raise CircuitOpenError("circuit is open")
            if state == "half_open":
                self._trial_running = True
        try:
            result = fn(*args, **kwargs)
        except BaseException:
            with self._lock:
                if state == "half_open":
                    self._trial_running = False
                    self._opened_at = self.clock()
                else:
                    self._failures += 1
                    if self._failures >= self.failure_threshold:
                        self._opened_at = self.clock()
            raise
        with self._lock:
            self._failures = 0
            if state == "half_open":
                self._trial_running = False
                self._opened_at = None
        return result
```

## Full test suite (tests/test_solution.py)

```python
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
```
