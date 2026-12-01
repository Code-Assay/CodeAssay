import threading
import time

import pytest

from src.solution import Worker


def test_worked_example():
    w = Worker(lambda ev: ev.wait(5) and "done")
    w.start()
    started = time.monotonic()
    assert w.stop(1) is True
    assert time.monotonic() - started < 1.0
    assert w.result == "done"
    assert w.exception is None
    assert w.is_running is False


def test_start_twice_raises_and_stop_before_start_is_true():
    w = Worker(lambda ev: None)
    assert w.stop() is True
    assert w.stop_event is None
    w.start()
    with pytest.raises(RuntimeError):
        w.start()
    assert w.stop(1) is True


def test_exception_is_captured_and_reraised_as_the_same_instance():
    def boom(ev):
        raise KeyError("bad")

    w = Worker(boom)
    w.start()
    assert w.stop(1) is True
    assert isinstance(w.exception, KeyError)
    assert w.result is None
    with pytest.raises(KeyError) as info:
        w.raise_if_failed()
    assert info.value is w.exception


def test_stop_is_idempotent_and_event_is_shared():
    seen = []
    w = Worker(lambda ev: seen.append(ev) or ev.wait(5))
    w.start()
    assert w.stop(1) is True
    assert w.stop(1) is True
    assert w.stop() is True
    assert seen[0] is w.stop_event
    assert w.stop_event.is_set()


def test_negative_timeout_raises_value_error():
    w = Worker(lambda ev: None)
    w.start()
    with pytest.raises(ValueError):
        w.stop(-1)
    assert w.stop(1) is True


def test_target_that_polls_the_event_stops_promptly():
    ticks = []

    def loop(ev):
        while not ev.is_set():
            ticks.append(1)
            ev.wait(0.001)
        return len(ticks)

    w = Worker(loop)
    w.start()
    time.sleep(0.02)
    assert w.stop(1) is True
    assert w.result == len(ticks) and w.result >= 1


def test_zero_timeout_is_allowed():
    gate = threading.Event()
    w = Worker(lambda ev: gate.wait(5))
    w.start()
    assert w.stop(0) is False
    gate.set()
    assert w.stop(1) is True
