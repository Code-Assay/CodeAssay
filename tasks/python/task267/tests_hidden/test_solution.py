import os
import subprocess
import sys

import pytest

from src.solution import FileLock


class Clock:
    def __init__(self, value=0.0, step=0.0):
        self.value = value
        self.step = step

    def __call__(self):
        current = self.value
        self.value += self.step
        return current


def test_example_from_description(tmp_path):
    p = str(tmp_path / "x.lock")
    a = FileLock(p, 30.0)
    assert a.acquire() is True
    assert a.locked is True
    assert os.path.exists(p)
    b = FileLock(p, 30.0)
    assert b.acquire() is False
    a.release()
    assert not os.path.exists(p)
    assert a.locked is False
    assert b.acquire() is True


def test_lock_file_content_and_stale_by_age(tmp_path):
    p = str(tmp_path / "x.lock")
    clock = Clock(100.0)
    a = FileLock(p, 50.0, clock=clock)
    assert a.acquire() is True
    with open(p) as fh:
        assert fh.read() == f"{os.getpid()}\n100.0\n"
    clock.value = 200.0
    b = FileLock(p, 50.0, clock=clock)
    assert b.acquire() is True
    assert b.locked is True
    assert a.locked is True
    with open(p) as fh:
        assert fh.read() == f"{os.getpid()}\n200.0\n"


def test_stale_seconds_not_positive_raises(tmp_path):
    p = str(tmp_path / "x.lock")
    with pytest.raises(ValueError):
        FileLock(p, 0)
    with pytest.raises(ValueError):
        FileLock(p, -1.5)


def test_dead_pid_is_stale(tmp_path):
    p = str(tmp_path / "x.lock")
    clock = Clock(0.0)
    a = FileLock(p, 1000.0, clock=clock)
    assert a.acquire() is True
    b = FileLock(p, 1000.0, clock=clock, pid_alive=lambda pid: False)
    assert b.acquire() is True
    c = FileLock(p, 1000.0, clock=clock, pid_alive=lambda pid: True)
    assert c.acquire() is False


def test_timeout_returns_false_when_holder_alive(tmp_path):
    p = str(tmp_path / "x.lock")
    holder = FileLock(p, 1000.0, clock=Clock(0.0))
    assert holder.acquire() is True
    clock = Clock(0.0, step=0.02)
    waiter = FileLock(p, 1000.0, clock=clock)
    assert waiter.acquire(timeout=0.05, poll=0.001) is False
    assert waiter.locked is False
    assert clock.value >= 0.05
    assert waiter.acquire(timeout=0, poll=0.001) is False


def test_release_twice_raises_and_reacquire_works(tmp_path):
    p = str(tmp_path / "x.lock")
    a = FileLock(p, 30.0)
    assert a.acquire() is True
    a.release()
    with pytest.raises(RuntimeError):
        a.release()
    assert a.acquire() is True
    assert a.acquire() is True
    assert os.path.exists(p)
    a.release()


def test_default_probe_treats_dead_pid_as_stale_and_live_pid_as_held(tmp_path):
    import os

    path = str(tmp_path / "probe.lock")
    now = 1000.0
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(f"{99999999}\n{now!r}\n")
    lock = FileLock(path, stale_seconds=3600, clock=lambda: now)
    assert lock.acquire(timeout=0) is True
    lock.release()
    for pid in (os.getpid(), 1):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(f"{pid}\n{now!r}\n")
        other = FileLock(path, stale_seconds=3600, clock=lambda: now)
        assert other.acquire(timeout=0) is False
        os.remove(path)


def test_timeout_is_honored_with_default_poll_and_lock_released_by_another_holder(tmp_path):
    import threading
    import time

    path = str(tmp_path / "b.lock")
    holder = FileLock(path, stale_seconds=3600)
    assert holder.acquire(timeout=0) is True
    waiter = FileLock(path, stale_seconds=3600)
    start = time.perf_counter()
    assert waiter.acquire(timeout=0.05) is False
    assert time.perf_counter() - start < 0.5
    threading.Timer(0.05, holder.release).start()
    assert waiter.acquire(timeout=1.0) is True
    waiter.release()
