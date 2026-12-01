# task261: Priority Task Scheduler

## Description

In src/solution.py implement class PriorityScheduler using only the Python standard library. PriorityScheduler() takes no arguments. submit(priority: int, fn: Callable, *args) -> int registers a task and returns its id; ids start at 1 and increase by one per submit, including for tasks that are later cancelled. priority raises TypeError if it is not an int (bool is not accepted); a lower priority value runs first and tasks with equal priority run in submission order (lower id first). cancel(task_id: int) -> bool removes a task that has not started and returns True; it returns False for an unknown id, for a task that was already cancelled, and for a task that has already started or finished. pending() -> list[tuple[int, int]] returns (priority, id) pairs for the tasks not yet started, sorted in the order they would run. run(workers: int = 1) -> dict[int, Any] raises TypeError if workers is not an int (bool is not accepted) and ValueError if workers < 1; it starts workers threads that each repeatedly take the lowest (priority, id) task from a shared queue under one lock and call fn(*args), waits for all of them, and returns a dict mapping each executed task id to its return value, or to the exception instance when fn raised an Exception. Cancelled tasks are absent from the dict. Once run has been called the scheduler is started: submit raises RuntimeError and a second call to run raises RuntimeError, while cancel keeps working for tasks that are still pending during the run. With workers 1 the execution order is exactly the sorted (priority, id) order. Tests cannot see the lock or the threads; they observe that with one worker the order recorded by the tasks equals the sorted (priority, id) order, that with several workers tasks run at the same time, every task runs exactly once, every result is present and no exception escapes a worker thread, and that with the default worker count tasks never overlap. Example: order = []; def rec(x): order.append(x); return x * 2; s = PriorityScheduler(); s.submit(5, rec, 1) returns 1; s.submit(1, rec, 2) returns 2; s.submit(5, rec, 3) returns 3; s.submit(1, rec, 4) returns 4; s.pending() is [(1, 2), (1, 4), (5, 1), (5, 3)]; s.cancel(3) is True and s.cancel(3) is False; s.run() returns {2: 4, 4: 8, 1: 2}; order is [2, 4, 1]; s.submit(0, rec, 9) then raises RuntimeError.

## Reference solution (src/solution.py)

```python
"""Priority scheduler that runs submitted tasks on worker threads."""

import heapq
import threading


def _check_int(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("%s must be an int" % name)


class PriorityScheduler:
    def __init__(self):
        self._lock = threading.Lock()
        self._heap = []
        self._next_id = 1
        self._started = False

    def submit(self, priority, fn, *args):
        _check_int(priority, "priority")
        with self._lock:
            if self._started:
                raise RuntimeError("scheduler already started")
            task_id = self._next_id
            self._next_id += 1
            heapq.heappush(self._heap, (priority, task_id, fn, args))
            return task_id

    def cancel(self, task_id):
        with self._lock:
            for index, entry in enumerate(self._heap):
                if entry[1] == task_id:
                    del self._heap[index]
                    heapq.heapify(self._heap)
                    return True
            return False

    def _take(self):
        priority, task_id, fn, args = heapq.heappop(self._heap)
        return task_id, fn, args

    def pending(self):
        with self._lock:
            return [(priority, task_id) for priority, task_id, _, _ in sorted(self._heap)]

    def run(self, workers=1):
        _check_int(workers, "workers")
        if workers < 1:
            raise ValueError("workers must be >= 1")
        with self._lock:
            if self._started:
                raise RuntimeError("scheduler already started")
            self._started = True
        results = {}

        def worker():
            while True:
                with self._lock:
                    if not self._heap:
                        return
                    task_id, fn, args = self._take()
                try:
                    outcome = fn(*args)
                except Exception as exc:
                    outcome = exc
                with self._lock:
                    results[task_id] = outcome

        threads = [threading.Thread(target=worker) for _ in range(workers)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        return results
```

## Full test suite (tests/test_solution.py)

```python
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
```
