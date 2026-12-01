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


def test_context_manager_acquires_and_releases(tmp_path):
    p = str(tmp_path / "x.lock")
    with FileLock(p, 30.0) as lock:
        assert lock.locked is True
        assert os.path.exists(p)
    assert lock.locked is False
    assert not os.path.exists(p)


def test_release_unowned_raises(tmp_path):
    p = str(tmp_path / "x.lock")
    a = FileLock(p, 30.0)
    with pytest.raises(RuntimeError):
        a.release()
    assert not os.path.exists(p)


def test_age_exactly_stale_seconds_is_not_stale(tmp_path):
    p = str(tmp_path / "x.lock")
    clock = Clock(10.0)
    a = FileLock(p, 5.0, clock=clock)
    assert a.acquire() is True
    clock.value = 15.0
    assert FileLock(p, 5.0, clock=clock).acquire() is False
    clock.value = 15.001
    assert FileLock(p, 5.0, clock=clock).acquire() is True


def test_malformed_content_is_stale(tmp_path):
    p = tmp_path / "x.lock"
    p.write_text("garbage")
    a = FileLock(str(p), 30.0)
    assert a.acquire() is True
    with open(p) as fh:
        assert fh.read().split("\n")[0] == str(os.getpid())
    p.write_text("12\nnot-a-float\n")
    b = FileLock(str(p), 30.0)
    assert b.acquire() is True


def test_context_manager_raises_timeout_error_when_held(tmp_path):
    p = str(tmp_path / "x.lock")
    holder = FileLock(p, 1000.0)
    assert holder.acquire() is True
    with pytest.raises(TimeoutError):
        with FileLock(p, 1000.0):
            pass
    assert os.path.exists(p)


def test_default_pid_probe_detects_finished_process(tmp_path):
    p = tmp_path / "x.lock"
    finished = subprocess.Popen([sys.executable, "-c", "pass"])
    finished.wait()
    p.write_text(f"{finished.pid}\n0.0\n")
    clock = Clock(1.0)
    a = FileLock(str(p), 1000.0, clock=clock)
    assert a.acquire() is True
    a.release()
    p.write_text(f"{os.getpid()}\n1.0\n")
    b = FileLock(str(p), 1000.0, clock=clock)
    assert b.acquire() is False


def test_stale_seconds_of_one_is_valid_and_exit_does_not_swallow_exceptions(tmp_path):
    lock = FileLock(str(tmp_path / "a.lock"), stale_seconds=1, clock=lambda: 10.0)
    with pytest.raises(RuntimeError):
        with lock:
            raise RuntimeError("inside")
    assert lock.locked is False


def test_strict_two_line_format_and_release_leaves_a_new_holders_file(tmp_path):
    p = str(tmp_path / "lock")
    clock = lambda: 1000.0
    for content in (f"{os.getpid()}\n1000.0", f"{os.getpid()}\n1000.0\nextra\n", f"{os.getpid()}\n1000.0\n\n"):
        with open(p, "w") as fh:
            fh.write(content)
        lock = FileLock(p, 30.0, clock=clock, pid_alive=lambda pid: True)
        assert lock.acquire() is True
        lock.release()
    old = FileLock(p, 30.0, clock=lambda: 0.0, pid_alive=lambda pid: True)
    assert old.acquire() is True
    new = FileLock(p, 30.0, clock=lambda: 100.0, pid_alive=lambda pid: True)
    assert new.acquire() is True
    assert old.locked and new.locked
    old.release()
    assert old.locked is False
    assert os.path.exists(p)
    assert new.locked is True
    new.release()
    assert not os.path.exists(p)
