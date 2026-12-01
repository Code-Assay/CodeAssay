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
