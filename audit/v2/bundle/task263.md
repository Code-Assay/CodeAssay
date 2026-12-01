# task263: Observable Value with Wait

## Description

In src/solution.py implement class Observable using only the Python standard library. Observable(initial: Any) holds a value. get() -> Any returns the current value. version is a read-only int property that starts at 0. set(value: Any) -> None compares value with the current value using ==; when they are equal nothing happens; otherwise the value is replaced, version increases by 1, every waiting wait_for call is woken, and then every subscribed callback is called as callback(old, new) synchronously inside set, in subscription order, before set returns. When a callback raises, the remaining callbacks still run and the first exception raised is re-raised by set after all callbacks ran; the value and version changes stay in place. watch(callback: Callable[[Any, Any], None]) -> Callable[[], None] subscribes and returns an unsubscribe function; calling it removes that subscription, and calling it a second time does nothing. wait_for(predicate: Callable[[Any], bool], timeout: float | None = None) -> bool returns True as soon as predicate(value) is true, checking it at once and again after every change, or False when timeout seconds elapse first; timeout None waits without limit and timeout 0 checks once. wait_for blocks on a threading.Condition and never polls with sleep. All methods are safe to call from several threads: one reentrant lock guards the value, the version and the subscription list, and the comparison, the replacement and the callbacks all happen while that lock is held, so the callbacks of different set calls from different threads never interleave. A callback may itself call set on the same observable; the reentrant lock allows it, and that nested set completes, including its callbacks, before the outer callback continues. Tests cannot see the lock or the Condition; they observe that a wait_for blocked in one thread returns True promptly after another thread sets a matching value, that a waiter whose predicate never matches returns False after its timeout, and that when many threads set distinct values at once every callback receives as old exactly the new value of the previous callback and version equals the number of callback calls. Example: obs = Observable(0); seen = []; unsub = obs.watch(lambda old, new: seen.append((old, new))); obs.set(1); obs.set(1); obs.set(2); obs.version is 2; seen is [(0, 1), (1, 2)]; obs.get() is 2; unsub(); obs.set(3); seen is still [(0, 1), (1, 2)]; obs.version is 3; obs.wait_for(lambda v: v == 3) is True; obs.wait_for(lambda v: v > 10, timeout=0.01) is False.

## Reference solution (src/solution.py)

```python
"""Thread-safe observable value with synchronous watchers and condition-based waiting."""

import threading


class Observable:
    def __init__(self, initial):
        self._value = initial
        self._version = 0
        self._cond = threading.Condition(threading.RLock())
        self._watchers = []

    def get(self):
        with self._cond:
            return self._value

    @property
    def version(self):
        with self._cond:
            return self._version

    def watch(self, callback):
        token = object()
        with self._cond:
            self._watchers.append((token, callback))

        def unsubscribe():
            with self._cond:
                self._watchers = [
                    entry for entry in self._watchers if entry[0] is not token
                ]

        return unsubscribe

    def set(self, value):
        with self._cond:
            old = self._value
            if value == old:
                return
            self._value = value
            self._version += 1
            self._cond.notify_all()
            first_error = None
            for _, callback in list(self._watchers):
                try:
                    callback(old, value)
                except Exception as exc:
                    if first_error is None:
                        first_error = exc
            if first_error is not None:
                raise first_error

    def wait_for(self, predicate, timeout=None):
        with self._cond:
            return bool(self._cond.wait_for(lambda: predicate(self._value), timeout))
```

## Full test suite (tests/test_solution.py)

```python
import sys
import threading
import time

import pytest

from src.solution import Observable


class YieldingValue:
    """A value whose equality check yields the GIL, so that a comparison made
    outside the lock can be interleaved with another thread's replacement."""

    def __init__(self, n):
        self.n = n

    def __eq__(self, other):
        time.sleep(0)
        return isinstance(other, YieldingValue) and other.n == self.n

    __hash__ = None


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
    obs = Observable(0)
    seen = []
    unsub = obs.watch(lambda old, new: seen.append((old, new)))
    obs.set(1)
    obs.set(1)
    obs.set(2)
    assert obs.version == 2
    assert seen == [(0, 1), (1, 2)]
    assert obs.get() == 2
    unsub()
    obs.set(3)
    assert seen == [(0, 1), (1, 2)]
    assert obs.version == 3
    assert obs.wait_for(lambda v: v == 3) is True
    assert obs.wait_for(lambda v: v > 10, timeout=0.01) is False


def test_waiter_is_released_by_a_set_from_another_thread():
    obs = Observable(0)
    barrier = threading.Barrier(2)
    outcome = []

    def waiter(i):
        barrier.wait()
        started = time.monotonic()
        outcome.append((obs.wait_for(lambda v: v == 5, timeout=2.0), time.monotonic() - started))

    t = threading.Thread(target=waiter, args=(0,))
    t.start()
    barrier.wait()
    obs.set(4)
    obs.set(5)
    t.join(timeout=5)
    assert outcome[0][0] is True
    assert outcome[0][1] < 1.0
    assert obs.version == 2


def test_raising_callback_does_not_stop_others_and_first_error_is_reraised():
    obs = Observable("a")
    calls = []

    def first(old, new):
        calls.append("first")
        raise KeyError("first")

    def second(old, new):
        calls.append("second")
        raise ValueError("second")

    obs.watch(first)
    obs.watch(second)
    obs.watch(lambda old, new: calls.append("third"))
    with pytest.raises(KeyError):
        obs.set("b")
    assert calls == ["first", "second", "third"]
    assert obs.get() == "b"
    assert obs.version == 1


def test_setting_an_equal_value_changes_nothing():
    obs = Observable(1)
    seen = []
    obs.watch(lambda old, new: seen.append((old, new)))
    obs.set(1)
    obs.set(1.0)
    assert obs.version == 0
    assert seen == []
    assert obs.get() == 1
    assert obs.wait_for(lambda v: v == 1, timeout=0) is True
    obs.set(2)
    assert obs.version == 1
    assert seen == [(1, 2)]


def test_callbacks_run_in_subscription_order_and_middle_can_unsubscribe():
    obs = Observable(0)
    log = []
    obs.watch(lambda old, new: log.append(("a", old, new)))
    unsub_b = obs.watch(lambda old, new: log.append(("b", old, new)))
    obs.watch(lambda old, new: log.append(("c", old, new)))
    obs.set(1)
    assert log == [("a", 0, 1), ("b", 0, 1), ("c", 0, 1)]
    unsub_b()
    obs.set(2)
    assert log[3:] == [("a", 1, 2), ("c", 1, 2)]
    assert obs.version == 2


def test_wait_for_times_out_and_zero_timeout_checks_once():
    obs = Observable(3)
    started = time.monotonic()
    assert obs.wait_for(lambda v: v > 100, timeout=0.02) is False
    assert time.monotonic() - started >= 0.015
    assert obs.wait_for(lambda v: v == 3, timeout=0) is True
    assert obs.wait_for(lambda v: v == 4, timeout=0) is False
    assert obs.wait_for(lambda v: v == 3) is True
    assert obs.version == 0


def test_unsubscribing_twice_is_a_no_op_and_keeps_other_watchers():
    obs = Observable(0)
    seen = []
    unsub_one = obs.watch(lambda old, new: seen.append(("one", new)))
    unsub_two = obs.watch(lambda old, new: seen.append(("two", new)))
    unsub_one()
    unsub_one()
    obs.set(1)
    assert seen == [("two", 1)]
    unsub_two()
    unsub_two()
    obs.set(2)
    assert seen == [("two", 1)]
    assert obs.version == 2


def test_predicate_exception_propagates_from_wait_for():
    obs = Observable(None)

    def bad(value):
        raise ZeroDivisionError("bad predicate")

    with pytest.raises(ZeroDivisionError):
        obs.wait_for(bad, timeout=0)
    with pytest.raises(ZeroDivisionError):
        obs.wait_for(bad)
    obs.set(1)
    assert obs.version == 1


def test_concurrent_sets_keep_callbacks_chained_and_version_exact():
    initial = YieldingValue(-1)
    obs = Observable(initial)
    seen = []
    obs.watch(lambda old, new: seen.append((old, new)))
    barrier = threading.Barrier(8)

    def worker(i):
        barrier.wait()
        for k in range(100):
            obs.set(YieldingValue(i * 1000 + k))

    run_threads(8, worker)
    assert len(seen) == 800
    assert obs.version == 800
    assert seen[0][0] is initial
    assert all(seen[j][0] is seen[j - 1][1] for j in range(1, 800))
    assert obs.get() is seen[-1][1]


def test_one_set_releases_only_waiters_whose_predicate_matches():
    obs = Observable(None)
    barrier = threading.Barrier(5)
    outcome = [None] * 4

    def waiter(i):
        barrier.wait()
        outcome[i] = obs.wait_for(lambda v: v is not None and v % 2 == i % 2, timeout=0.05)

    threads = [threading.Thread(target=waiter, args=(i,)) for i in range(4)]
    for t in threads:
        t.start()
    barrier.wait()
    obs.set(7)
    for t in threads:
        t.join(timeout=5)
    assert outcome == [False, True, False, True]
    assert obs.get() == 7


def test_none_values_and_watcher_receives_old_and_new():
    obs = Observable(None)
    seen = []
    obs.watch(lambda old, new: seen.append((old, new)))
    obs.set(None)
    assert obs.version == 0
    obs.set(0)
    obs.set(None)
    assert seen == [(None, 0), (0, None)]
    assert obs.version == 2
    assert obs.get() is None
    assert obs.wait_for(lambda v: v is None, timeout=0) is True


def test_set_from_inside_a_callback_completes_before_the_outer_callback_continues():
    obs = Observable(0)
    seen = []

    def watcher(old, new):
        seen.append(("enter", old, new))
        if new == 1:
            obs.set(2)
        seen.append(("exit", old, new))

    obs.watch(watcher)
    obs.set(1)
    assert seen == [("enter", 0, 1), ("enter", 1, 2), ("exit", 1, 2), ("exit", 0, 1)]
    assert obs.get() == 2 and obs.version == 2
```
