import sys
import threading

import pytest

from src.solution import PriorityScheduler


def fast_run(scheduler, workers):
    """Run with a tiny switch interval so double pops show up, and record any
    exception that escapes a worker thread."""
    old = sys.getswitchinterval()
    old_hook = threading.excepthook
    escaped = []
    threading.excepthook = lambda args: escaped.append(args.exc_value)
    sys.setswitchinterval(1e-6)
    try:
        results = scheduler.run(workers)
    finally:
        sys.setswitchinterval(old)
        threading.excepthook = old_hook
    assert escaped == []
    return results


def test_exception_instance_is_stored_and_other_tasks_still_run():
    s = PriorityScheduler()

    def fail(msg):
        raise ValueError(msg)

    a = s.submit(2, fail, "bad")
    b = s.submit(1, lambda: "first")
    c = s.submit(3, lambda: "last")
    results = s.run()
    assert set(results) == {a, b, c}
    assert results[b] == "first"
    assert results[c] == "last"
    assert isinstance(results[a], ValueError)
    assert results[a].args == ("bad",)


def test_workers_below_one_or_bool_raises():
    s = PriorityScheduler()
    s.submit(1, lambda: "x")
    with pytest.raises(ValueError):
        s.run(0)
    with pytest.raises(ValueError):
        s.run(-1)
    with pytest.raises(TypeError):
        s.run(True)
    with pytest.raises(TypeError):
        s.run(2.0)
    assert s.pending() == [(1, 1)]
    assert s.run(1) == {1: "x"}


def test_submit_after_run_and_second_run_raise():
    s = PriorityScheduler()
    s.submit(1, lambda: 1)
    assert s.run() == {1: 1}
    with pytest.raises(RuntimeError):
        s.submit(1, lambda: 2)
    with pytest.raises(RuntimeError):
        s.run()
    assert s.pending() == []


def test_workers_run_at_the_same_time_and_default_is_one_worker():
    s = PriorityScheduler()
    barrier = threading.Barrier(4, timeout=2)
    ids = [s.submit(1, lambda i=i: (barrier.wait(), i)[1]) for i in range(4)]
    results = s.run(workers=4)
    assert results == {ids[i]: i for i in range(4)}
    single = PriorityScheduler()
    pair = threading.Barrier(2, timeout=0.02)
    single.submit(1, pair.wait)
    single.submit(1, pair.wait)
    results = single.run()
    assert len(results) == 2
    assert all(isinstance(v, threading.BrokenBarrierError) for v in results.values())


def test_empty_scheduler():
    s = PriorityScheduler()
    assert s.pending() == []
    assert s.run(3) == {}
    with pytest.raises(RuntimeError):
        s.submit(1, lambda: 1)


def test_cancel_from_inside_a_running_task():
    s = PriorityScheduler()
    outcome = {}

    def first():
        outcome["self"] = s.cancel(1)
        outcome["later"] = s.cancel(3)
        return "first"

    s.submit(1, first)
    s.submit(2, lambda: "second")
    s.submit(3, lambda: "third")
    results = s.run()
    assert outcome == {"self": False, "later": True}
    assert results == {1: "first", 2: "second"}
