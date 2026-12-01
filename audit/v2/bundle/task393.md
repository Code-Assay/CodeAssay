# task393: Stoppable Worker Thread

## Description

Implement class Worker(target: Callable[[threading.Event], Any], name: str | None = None) that wraps one thread. target must be callable (TypeError otherwise). start() -> None creates a threading.Thread running target with a fresh threading.Event as its only argument, and raises RuntimeError when called a second time. stop(timeout: float | None = None) -> bool sets the event, joins the thread with the given timeout, and returns True when the thread has finished (or was never started) and False when it is still alive after the timeout; a negative timeout raises ValueError. stop may be called any number of times. The properties is_running (True between start and the thread finishing), result (the value returned by target, None until it returns or when it raised), and exception (the exception instance raised by target, None otherwise) describe the state, and raise_if_failed() -> None re-raises the captured exception (the same instance) or does nothing. The stop event is exposed as the property stop_event (None before start). The thread must be a daemon thread so it never blocks interpreter exit. Example: w = Worker(lambda ev: ev.wait(5) and 'done'); w.start(); w.stop(1) returns True almost at once because the target sees the event, and w.result == 'done'.

## Reference solution (src/solution.py)

```python
import threading


class Worker:
    def __init__(self, target, name=None):
        if not callable(target):
            raise TypeError("target must be callable")
        self._target = target
        self._name = name
        self._thread = None
        self._event = None
        self._result = None
        self._exception = None
        self._lock = threading.Lock()

    def _run(self) -> None:
        try:
            value = self._target(self._event)
        except BaseException as exc:  # noqa: BLE001 - captured for the caller
            self._exception = exc
        else:
            self._result = value

    def start(self) -> None:
        with self._lock:
            if self._thread is not None:
                raise RuntimeError("worker already started")
            self._event = threading.Event()
            self._thread = threading.Thread(target=self._run, name=self._name, daemon=True)
            self._thread.start()

    def stop(self, timeout=None) -> bool:
        if timeout is not None and timeout < 0:
            raise ValueError("timeout must be >= 0")
        if self._thread is None:
            return True
        self._event.set()
        self._thread.join(timeout)
        return not self._thread.is_alive()

    @property
    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    @property
    def result(self):
        return self._result

    @property
    def exception(self):
        return self._exception

    @property
    def stop_event(self):
        return self._event

    def raise_if_failed(self) -> None:
        if self._exception is not None:
            raise self._exception
```

## Full test suite (tests/test_solution.py)

```python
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


def test_target_must_be_callable():
    with pytest.raises(TypeError):
        Worker("not callable")


def test_start_twice_raises_and_stop_before_start_is_true():
    w = Worker(lambda ev: None)
    assert w.stop() is True
    assert w.stop_event is None
    w.start()
    with pytest.raises(RuntimeError):
        w.start()
    assert w.stop(1) is True


def test_stop_times_out_when_target_ignores_the_event():
    release = threading.Event()
    w = Worker(lambda ev: release.wait(5))
    w.start()
    assert w.stop(0.05) is False
    assert w.is_running is True
    release.set()
    assert w.stop(1) is True
    assert w.is_running is False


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


def test_raise_if_failed_is_a_no_op_on_success():
    w = Worker(lambda ev: 3)
    w.start()
    w.stop(1)
    w.raise_if_failed()
    assert w.result == 3


def test_stop_is_idempotent_and_event_is_shared():
    seen = []
    w = Worker(lambda ev: seen.append(ev) or ev.wait(5))
    w.start()
    assert w.stop(1) is True
    assert w.stop(1) is True
    assert w.stop() is True
    assert seen[0] is w.stop_event
    assert w.stop_event.is_set()


def test_thread_is_daemon_and_named():
    w = Worker(lambda ev: threading.current_thread().daemon, name="worker-x")
    w.start()
    w.stop(1)
    assert w.result is True
    w2 = Worker(lambda ev: threading.current_thread().name, name="worker-x")
    w2.start()
    w2.stop(1)
    assert w2.result == "worker-x"


def test_negative_timeout_raises_value_error():
    w = Worker(lambda ev: None)
    w.start()
    with pytest.raises(ValueError):
        w.stop(-1)
    assert w.stop(1) is True


def test_is_running_reflects_thread_state():
    gate = threading.Event()
    w = Worker(lambda ev: gate.wait(5))
    assert w.is_running is False
    w.start()
    assert w.is_running is True
    gate.set()
    assert w.stop(1) is True
    assert w.is_running is False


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


def test_result_none_until_the_target_returns():
    gate = threading.Event()
    w = Worker(lambda ev: gate.wait(5) and "late")
    w.start()
    assert w.result is None
    gate.set()
    assert w.stop(1) is True
    assert w.result == "late"


def test_zero_timeout_is_allowed():
    gate = threading.Event()
    w = Worker(lambda ev: gate.wait(5))
    w.start()
    assert w.stop(0) is False
    gate.set()
    assert w.stop(1) is True
```
