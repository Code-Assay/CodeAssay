import queue
import threading
from concurrent.futures import Future
from typing import Any, Callable


class OperationCancelled(RuntimeError):
    pass


class CancellationToken:
    def __init__(self) -> None:
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    @property
    def is_cancelled(self) -> bool:
        return self._cancelled

    def check(self) -> None:
        if self._cancelled:
            raise OperationCancelled("operation cancelled")


_STOP = object()


class TokenPool:
    def __init__(self, workers: int) -> None:
        if isinstance(workers, bool) or not isinstance(workers, int) or workers <= 0:
            raise ValueError("workers must be a positive int")
        self._queue: queue.SimpleQueue = queue.SimpleQueue()
        self._lock = threading.Lock()
        self._active: dict[Future, CancellationToken] = {}
        self._shutdown = False
        self._threads = [threading.Thread(target=self._run, daemon=True) for _ in range(workers)]
        for thread in self._threads:
            thread.start()

    def _run(self) -> None:
        while True:
            item = self._queue.get()
            if item is _STOP:
                return
            fn, token, future = item
            if not future.set_running_or_notify_cancel():
                with self._lock:
                    self._active.pop(future, None)
                continue
            if token.is_cancelled:
                with self._lock:
                    self._active.pop(future, None)
                future.set_exception(OperationCancelled("cancelled before start"))
                continue
            try:
                result = fn(token)
            except BaseException as exc:
                with self._lock:
                    self._active.pop(future, None)
                future.set_exception(exc)
            else:
                with self._lock:
                    self._active.pop(future, None)
                future.set_result(result)

    def submit(self, fn: Callable[[CancellationToken], Any], token: CancellationToken) -> Future:
        if not callable(fn):
            raise TypeError("fn must be callable")
        if not isinstance(token, CancellationToken):
            raise TypeError("token must be a CancellationToken")
        with self._lock:
            if self._shutdown:
                raise RuntimeError("pool is shut down")
            future: Future = Future()
            self._active[future] = token
            self._queue.put((fn, token, future))
        return future

    def cancel_all(self) -> None:
        with self._lock:
            tokens = list(self._active.values())
        for token in tokens:
            token.cancel()

    def shutdown(self, wait: bool = True) -> None:
        with self._lock:
            if self._shutdown:
                return
            self._shutdown = True
        for _ in self._threads:
            self._queue.put(_STOP)
        if wait:
            for thread in self._threads:
                thread.join()
