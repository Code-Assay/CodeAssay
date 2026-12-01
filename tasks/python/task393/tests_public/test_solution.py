import threading
import time

import pytest

from src.solution import Worker


def test_target_must_be_callable():
    with pytest.raises(TypeError):
        Worker("not callable")


def test_stop_times_out_when_target_ignores_the_event():
    release = threading.Event()
    w = Worker(lambda ev: release.wait(5))
    w.start()
    assert w.stop(0.05) is False
    assert w.is_running is True
    release.set()
    assert w.stop(1) is True
    assert w.is_running is False


def test_raise_if_failed_is_a_no_op_on_success():
    w = Worker(lambda ev: 3)
    w.start()
    w.stop(1)
    w.raise_if_failed()
    assert w.result == 3


def test_thread_is_daemon_and_named():
    w = Worker(lambda ev: threading.current_thread().daemon, name="worker-x")
    w.start()
    w.stop(1)
    assert w.result is True
    w2 = Worker(lambda ev: threading.current_thread().name, name="worker-x")
    w2.start()
    w2.stop(1)
    assert w2.result == "worker-x"


def test_is_running_reflects_thread_state():
    gate = threading.Event()
    w = Worker(lambda ev: gate.wait(5))
    assert w.is_running is False
    w.start()
    assert w.is_running is True
    gate.set()
    assert w.stop(1) is True
    assert w.is_running is False


def test_result_none_until_the_target_returns():
    gate = threading.Event()
    w = Worker(lambda ev: gate.wait(5) and "late")
    w.start()
    assert w.result is None
    gate.set()
    assert w.stop(1) is True
    assert w.result == "late"
