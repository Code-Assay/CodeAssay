import threading

import pytest

from src.solution import PriorityScheduler


def test_rule01_submit_returns_an_int():
    """Rule 1: submit(priority: int, fn: Callable, *args) -> int"""
    s = PriorityScheduler()
    first = s.submit(4, len, "ab")
    second = s.submit(-2, len, "abc")
    assert isinstance(first, int)
    assert isinstance(second, int)


def test_rule12_cancel_of_the_running_task_returns_false():
    """Rule 12: for a task that has already started"""
    s = PriorityScheduler()
    ids = {}
    answers = []

    def probe():
        answers.append(s.cancel(ids["probe"]))

    ids["other"] = s.submit(3, lambda: "other")
    ids["probe"] = s.submit(8, probe)
    s.run()
    assert len(answers) == 1
    assert answers[0] is False


def test_rule18_workers_that_is_not_an_int_raises_type_error():
    """Rule 18: raises TypeError if workers is not an int"""
    for workers in (1.5, "2", None):
        s = PriorityScheduler()
        s.submit(1, lambda: "x")
        with pytest.raises(TypeError):
            s.run(workers)


def test_rule19_workers_true_raises_type_error():
    """Rule 19: raises TypeError if workers [...] (bool is not accepted)"""
    s = PriorityScheduler()
    s.submit(2, lambda: None)
    with pytest.raises(TypeError):
        s.run(True)


def test_rule20_workers_below_one_raises_value_error():
    """Rule 20: ValueError if workers < 1"""
    for workers in (0, -4):
        s = PriorityScheduler()
        s.submit(1, lambda: None)
        with pytest.raises(ValueError):
            s.run(workers)


def test_rule25_raised_exception_instance_is_the_value_of_the_task():
    """Rule 25: or to the exception instance when fn raised an Exception"""
    s = PriorityScheduler()
    error = KeyError("missing")

    def boom():
        raise error

    bad = s.submit(1, boom)
    zero = s.submit(2, lambda: 1 // 0)
    results = s.run()
    assert results[bad] is error
    assert isinstance(results[zero], ZeroDivisionError)


def test_rule28_second_run_raises_runtime_error():
    """Rule 28: a second call to run raises RuntimeError"""
    s = PriorityScheduler()
    s.submit(3, lambda: "a")
    s.submit(1, lambda: "b")
    s.run(2)
    with pytest.raises(RuntimeError):
        s.run(2)
    with pytest.raises(RuntimeError):
        s.run()


def test_rule29_running_task_cancels_a_pending_task():
    """Rule 29: cancel keeps working for tasks that are still pending during the run"""
    s = PriorityScheduler()
    ids = {}
    answers = []
    ran = []

    def first():
        ran.append("first")
        answers.append(s.cancel(ids["last"]))

    ids["first"] = s.submit(0, first)
    ids["middle"] = s.submit(5, ran.append, "middle")
    ids["last"] = s.submit(9, ran.append, "last")
    results = s.run()
    assert len(answers) == 1
    assert answers[0] is True
    assert "last" not in ran
    assert ids["last"] not in results


def test_rule30_three_workers_run_three_tasks_at_the_same_time():
    """Rule 30: with several workers tasks run at the same time"""
    s = PriorityScheduler()
    barrier = threading.Barrier(3, timeout=10)

    def meet(tag):
        barrier.wait()
        return tag

    ids = [s.submit(6, meet, tag) for tag in ("a", "b", "c")]
    results = s.run(3)
    assert results == {ids[0]: "a", ids[1]: "b", ids[2]: "c"}


def test_rule32_default_run_never_overlaps_two_tasks():
    """Rule 32: with the default worker count tasks never overlap"""
    s = PriorityScheduler()
    running = []
    overlap = threading.Event()

    def first():
        running.append("first")
        overlap.wait(0.5)
        running.remove("first")

    def second():
        if running:
            overlap.set()

    s.submit(1, first)
    s.submit(2, second)
    s.run()
    assert not overlap.is_set()
