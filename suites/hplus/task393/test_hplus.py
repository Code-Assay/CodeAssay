import threading

import pytest

from src.solution import Worker


def test_rule01_target_that_is_not_callable_raises_type_error():
    """Rule 1: target must be callable (TypeError otherwise)"""
    for bad in (42, None, {"run": print}):
        with pytest.raises(TypeError):
            Worker(bad)
    with pytest.raises(TypeError):
        Worker(3.5, name="w-1")


def test_rule02_start_returns_none():
    """Rule 2: start() -> None"""
    w = Worker(lambda ev: None)
    returned = w.start()
    w.stop(30)
    assert returned is None


def test_rule13_is_running_is_true_while_the_target_runs():
    """Rule 13: is_running (True between start and the thread finishing)"""
    gate = threading.Event()
    w = Worker(lambda ev: gate.wait(30))
    w.start()
    try:
        assert w.is_running is True
    finally:
        gate.set()
        w.stop(30)
    second = Worker(lambda ev: ev.wait(30))
    second.start()
    try:
        assert second.is_running is True
    finally:
        second.stop(30)


def test_rule15_result_is_none_before_the_target_returns():
    """Rule 15: None until it returns"""
    gate = threading.Event()
    w = Worker(lambda ev: gate.wait(30) and 41)
    assert w.result is None
    w.start()
    try:
        assert w.result is None
    finally:
        gate.set()
        w.stop(30)


def test_rule21_raise_if_failed_does_nothing_without_an_exception():
    """Rule 21: or does nothing"""
    not_started = Worker(lambda ev: None)
    not_started.raise_if_failed()
    w = Worker(lambda ev: [1, 2])
    w.start()
    w.stop(30)
    w.raise_if_failed()


def test_rule24_thread_that_runs_the_target_is_a_daemon_thread():
    """Rule 24: The thread must be a daemon thread so it never blocks interpreter exit"""
    seen = []
    w = Worker(lambda ev: seen.append(threading.current_thread()))
    w.start()
    w.stop(30)
    assert seen[0].daemon
