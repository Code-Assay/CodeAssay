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


def test_example_from_description():
    order = []

    def rec(x):
        order.append(x)
        return x * 2

    s = PriorityScheduler()
    assert s.submit(5, rec, 1) == 1
    assert s.submit(1, rec, 2) == 2
    assert s.submit(5, rec, 3) == 3
    assert s.submit(1, rec, 4) == 4
    assert s.pending() == [(1, 2), (1, 4), (5, 1), (5, 3)]
    assert s.cancel(3) is True
    assert s.cancel(3) is False
    assert s.run() == {2: 4, 4: 8, 1: 2}
    assert order == [2, 4, 1]
    with pytest.raises(RuntimeError):
        s.submit(0, rec, 9)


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


def test_priority_must_be_an_int_and_bool_is_rejected():
    s = PriorityScheduler()
    with pytest.raises(TypeError):
        s.submit(True, lambda: 1)
    with pytest.raises(TypeError):
        s.submit(1.0, lambda: 1)
    with pytest.raises(TypeError):
        s.submit("1", lambda: 1)
    assert s.pending() == []
    assert s.submit(0, lambda: 1) == 1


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


def test_equal_priorities_run_in_submission_order():
    order = []
    s = PriorityScheduler()
    ids = [s.submit(7, order.append, i) for i in range(20)]
    assert ids == list(range(1, 21))
    assert s.pending() == [(7, i) for i in range(1, 21)]
    results = s.run(1)
    assert order == list(range(20))
    assert results == {i: None for i in range(1, 21)}


def test_submit_after_run_and_second_run_raise():
    s = PriorityScheduler()
    s.submit(1, lambda: 1)
    assert s.run() == {1: 1}
    with pytest.raises(RuntimeError):
        s.submit(1, lambda: 2)
    with pytest.raises(RuntimeError):
        s.run()
    assert s.pending() == []


def test_cancel_unknown_and_ids_keep_increasing():
    s = PriorityScheduler()
    assert s.cancel(1) is False
    assert s.submit(1, lambda: "a") == 1
    assert s.submit(1, lambda: "b") == 2
    assert s.cancel(2) is True
    assert s.cancel(2) is False
    assert s.cancel(0) is False
    assert s.submit(1, lambda: "c") == 3
    assert s.pending() == [(1, 1), (1, 3)]
    assert s.run() == {1: "a", 3: "c"}
    assert s.cancel(1) is False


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


def test_negative_priorities_and_mixed_order_with_one_worker():
    order = []
    s = PriorityScheduler()
    for priority in (3, -1, 0, 3, -5, 0, -1):
        s.submit(priority, order.append, priority)
    assert s.pending() == [(-5, 5), (-1, 2), (-1, 7), (0, 3), (0, 6), (3, 1), (3, 4)]
    assert s.cancel(6) is True
    results = s.run(1)
    assert order == [-5, -1, -1, 0, 3, 3]
    assert sorted(results) == [1, 2, 3, 4, 5, 7]


def test_empty_scheduler():
    s = PriorityScheduler()
    assert s.pending() == []
    assert s.run(3) == {}
    with pytest.raises(RuntimeError):
        s.submit(1, lambda: 1)


def test_many_workers_run_every_task_exactly_once():
    for _ in range(20):
        s = PriorityScheduler()
        seen = []
        ids = [s.submit(i % 7, lambda i=i: (seen.append(i), i * i)[1]) for i in range(200)]
        results = fast_run(s, 8)
        assert results == {ids[i]: i * i for i in range(200)}
        assert sorted(seen) == list(range(200))
        assert s.pending() == []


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
