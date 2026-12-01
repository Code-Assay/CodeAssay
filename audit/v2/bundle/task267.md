# task267: Lock File with Stale Detection

## Description

FileLock(path: str, stale_seconds: float, clock: Callable[[], float] = time.time, pid_alive: Callable[[int], bool] | None = None) is an exclusive lock backed by a lock file at path. stale_seconds <= 0 raises ValueError in the constructor. The lock file is created with os.open using O_CREAT | O_EXCL | O_WRONLY, so creation fails when the file exists, and it holds two lines: the owner's os.getpid() as a decimal integer, a newline, the value of clock() at creation as a float repr, and a newline. acquire(timeout: float = 0, poll: float = 0.01) -> bool returns True at once when this instance already holds the lock. Otherwise it records deadline = clock() + timeout and loops: it tries to create the file and returns True when that succeeds; when the file exists and no stale removal has yet happened in this call, it reads the file and treats it as stale when the content is not exactly the two lines above (a missing final newline, a third line, or unparsable fields all count as stale), when clock() minus the recorded time is greater than stale_seconds (exactly stale_seconds is not stale), or when pid_alive(pid) returns False; a stale file is removed (a file that vanished meanwhile is ignored) and the loop tries creation again at once; at most one stale removal happens per acquire call. When the file exists and is not stale, acquire returns False if clock() >= deadline, and otherwise sleeps poll seconds with time.sleep and loops. The default pid_alive calls os.kill(pid, 0) and returns False on ProcessLookupError and True otherwise, including on PermissionError. release() -> None raises RuntimeError when this instance does not hold the lock; otherwise it removes the file only when it still holds exactly the two lines this instance wrote (a missing file, or a file rewritten by a later holder after a stale takeover, is left alone) and marks the lock as not held. The lock is advisory: once a holder has held the file longer than stale_seconds another instance may take it over, and both instances then report locked True until the older one releases. locked is a bool attribute that is True while this instance holds the lock. __enter__ calls acquire() with the default arguments, raises TimeoutError when it returns False, and returns the instance; __exit__ calls release(). Example: a = FileLock(p, 30.0); a.acquire() returns True, a.locked is True and the file at p exists; b = FileLock(p, 30.0); b.acquire() returns False; a.release() removes the file, a.locked is False, and b.acquire() now returns True.

## Reference solution (src/solution.py)

```python
import contextlib
import os
import time


def _default_pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


class FileLock:
    def __init__(self, path, stale_seconds, clock=time.time, pid_alive=None):
        if stale_seconds <= 0:
            raise ValueError("stale_seconds must be positive")
        self.path = path
        self.stale_seconds = stale_seconds
        self.clock = clock
        self.pid_alive = pid_alive if pid_alive is not None else _default_pid_alive
        self.locked = False
        self._content = None

    def _try_create(self) -> bool:
        try:
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            return False
        self._content = f"{os.getpid()}\n{self.clock()!r}\n"
        with os.fdopen(fd, "w") as fh:
            fh.write(self._content)
        return True

    def _is_stale(self) -> bool:
        try:
            with open(self.path) as fh:
                pid_text, time_text, rest = fh.read().split("\n", 2)
            if rest != "":
                return True
            pid, stamp = int(pid_text), float(time_text)
        except (OSError, ValueError):
            return True
        return self.clock() - stamp > self.stale_seconds or not self.pid_alive(pid)

    def acquire(self, timeout: float = 0, poll: float = 0.01) -> bool:
        if self.locked:
            return True
        deadline = self.clock() + timeout
        cleared = False
        while True:
            if self._try_create():
                self.locked = True
                return True
            if not cleared and self._is_stale():
                cleared = True
                with contextlib.suppress(FileNotFoundError):
                    os.remove(self.path)
                continue
            if self.clock() >= deadline:
                return False
            time.sleep(poll)

    def release(self) -> None:
        if not self.locked:
            raise RuntimeError("lock is not held by this instance")
        with contextlib.suppress(FileNotFoundError):
            with open(self.path) as fh:
                current = fh.read()
            if current == self._content:
                os.remove(self.path)
        self.locked = False

    def __enter__(self):
        if not self.acquire():
            raise TimeoutError(self.path)
        return self

    def __exit__(self, exc_type, exc, tb):
        self.release()
        return False
```

## Full test suite (tests/test_solution.py)

```python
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


def test_context_manager_acquires_and_releases(tmp_path):
    p = str(tmp_path / "x.lock")
    with FileLock(p, 30.0) as lock:
        assert lock.locked is True
        assert os.path.exists(p)
    assert lock.locked is False
    assert not os.path.exists(p)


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


def test_release_unowned_raises(tmp_path):
    p = str(tmp_path / "x.lock")
    a = FileLock(p, 30.0)
    with pytest.raises(RuntimeError):
        a.release()
    assert not os.path.exists(p)


def test_stale_seconds_not_positive_raises(tmp_path):
    p = str(tmp_path / "x.lock")
    with pytest.raises(ValueError):
        FileLock(p, 0)
    with pytest.raises(ValueError):
        FileLock(p, -1.5)


def test_age_exactly_stale_seconds_is_not_stale(tmp_path):
    p = str(tmp_path / "x.lock")
    clock = Clock(10.0)
    a = FileLock(p, 5.0, clock=clock)
    assert a.acquire() is True
    clock.value = 15.0
    assert FileLock(p, 5.0, clock=clock).acquire() is False
    clock.value = 15.001
    assert FileLock(p, 5.0, clock=clock).acquire() is True


def test_dead_pid_is_stale(tmp_path):
    p = str(tmp_path / "x.lock")
    clock = Clock(0.0)
    a = FileLock(p, 1000.0, clock=clock)
    assert a.acquire() is True
    b = FileLock(p, 1000.0, clock=clock, pid_alive=lambda pid: False)
    assert b.acquire() is True
    c = FileLock(p, 1000.0, clock=clock, pid_alive=lambda pid: True)
    assert c.acquire() is False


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


def test_context_manager_raises_timeout_error_when_held(tmp_path):
    p = str(tmp_path / "x.lock")
    holder = FileLock(p, 1000.0)
    assert holder.acquire() is True
    with pytest.raises(TimeoutError):
        with FileLock(p, 1000.0):
            pass
    assert os.path.exists(p)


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


def test_stale_seconds_of_one_is_valid_and_exit_does_not_swallow_exceptions(tmp_path):
    lock = FileLock(str(tmp_path / "a.lock"), stale_seconds=1, clock=lambda: 10.0)
    with pytest.raises(RuntimeError):
        with lock:
            raise RuntimeError("inside")
    assert lock.locked is False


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
```
