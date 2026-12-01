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
