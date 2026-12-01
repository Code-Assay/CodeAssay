# task389: Thread Pool with Cancellation Tokens

## Description

Implement class OperationCancelled(RuntimeError), class CancellationToken, and class TokenPool. CancellationToken() starts not cancelled; cancel() -> None marks it cancelled and may be called any number of times; the property is_cancelled -> bool reports the flag; check() -> None returns None while not cancelled and raises OperationCancelled once cancelled. TokenPool(workers: int) raises ValueError unless workers is an int (a bool does not count) greater than 0, and starts that many worker threads at construction. submit(fn: Callable[[CancellationToken], Any], token: CancellationToken) -> concurrent.futures.Future raises TypeError when fn is not callable or token is not a CancellationToken, raises RuntimeError after shutdown has been called, and otherwise queues the job and returns a Future. Jobs start in submission order as workers become free. When a worker picks up a job whose token is already cancelled, fn is never called and the future fails with OperationCancelled. Otherwise the worker calls fn(token) and sets the return value as the future result, or sets any exception fn raises as the future exception; fn is expected to call token.check() at safe points so that cancellation stops it. cancel_all() -> None calls cancel() on the token of every job that has been submitted and has not finished, whether it is running or still queued; tokens of finished jobs are left alone, and a job counts as finished before its future is completed, so a done callback that calls cancel_all does not cancel its own token. A future cancelled through Future.cancel() before its job starts is skipped by the worker (set_running_or_notify_cancel), and fn never runs for it. shutdown(wait: bool = True) -> None stops accepting jobs, lets the workers finish every job already queued, and, when wait is True, joins the worker threads before returning; calling shutdown again does nothing. Example: with pool = TokenPool(2) and token = CancellationToken(), pool.submit(lambda t: 6 * 7, token).result() returns 42; if instead a token is cancelled before its queued job starts, that job's future raises OperationCancelled from result() and fn is never called.

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import threading
import time

import pytest

from src.solution import CancellationToken, OperationCancelled, TokenPool


def test_example_from_description():
    pool = TokenPool(2)
    token = CancellationToken()
    future = pool.submit(lambda t: 6 * 7, token)
    assert future.result(timeout=2) == 42
    called = []
    cancelled = CancellationToken()
    cancelled.cancel()
    future2 = pool.submit(lambda t: called.append(1), cancelled)
    with pytest.raises(OperationCancelled):
        future2.result(timeout=2)
    assert called == []
    pool.shutdown()


def test_token_flag_and_check():
    token = CancellationToken()
    assert token.is_cancelled is False
    assert token.check() is None
    token.cancel()
    token.cancel()
    assert token.is_cancelled is True
    with pytest.raises(OperationCancelled):
        token.check()
    assert issubclass(OperationCancelled, RuntimeError)


def test_invalid_workers_raises_value_error():
    for bad in (0, -2, True, 1.0, "3", None):
        with pytest.raises(ValueError):
            TokenPool(bad)


def test_submit_rejects_bad_arguments():
    pool = TokenPool(1)
    with pytest.raises(TypeError):
        pool.submit(42, CancellationToken())
    with pytest.raises(TypeError):
        pool.submit(lambda t: None, "token")
    pool.shutdown()


def test_running_loop_stops_within_100ms_of_cancel_all():
    pool = TokenPool(1)
    token = CancellationToken()
    started = threading.Event()
    iterations = []

    def loop(t):
        started.set()
        while True:
            t.check()
            iterations.append(1)
            time.sleep(0.001)

    future = pool.submit(loop, token)
    assert started.wait(timeout=2)
    t0 = time.perf_counter()
    pool.cancel_all()
    exc = future.exception(timeout=2)
    elapsed = time.perf_counter() - t0
    assert isinstance(exc, OperationCancelled)
    assert elapsed < 0.1
    assert token.is_cancelled is True
    pool.shutdown()


def test_pending_job_with_cancelled_token_never_runs():
    pool = TokenPool(1)
    gate = threading.Event()
    ran = []

    def blocker(t):
        gate.wait(timeout=2)
        return "first"

    first = pool.submit(blocker, CancellationToken())
    second_token = CancellationToken()
    second = pool.submit(lambda t: ran.append("second"), second_token)
    second_token.cancel()
    gate.set()
    assert first.result(timeout=2) == "first"
    with pytest.raises(OperationCancelled):
        second.result(timeout=2)
    assert ran == []
    pool.shutdown()


def test_cancel_all_covers_running_and_queued_jobs():
    pool = TokenPool(1)
    gate = threading.Event()
    ran = []

    def blocker(t):
        gate.wait(timeout=2)
        t.check()
        return "never"

    tokens = [CancellationToken() for _ in range(4)]
    futures = [pool.submit(blocker, tokens[0])]
    for token in tokens[1:]:
        futures.append(pool.submit(lambda t: ran.append(1), token))
    pool.cancel_all()
    gate.set()
    for future in futures:
        with pytest.raises(OperationCancelled):
            future.result(timeout=2)
    assert ran == []
    assert all(token.is_cancelled for token in tokens)
    pool.shutdown()


def test_exception_from_fn_is_set_on_future():
    pool = TokenPool(1)

    def failing(t):
        raise ValueError("bad job")

    future = pool.submit(failing, CancellationToken())
    with pytest.raises(ValueError, match="bad job"):
        future.result(timeout=2)
    pool.shutdown()


def test_submit_after_shutdown_raises_and_shutdown_is_idempotent():
    pool = TokenPool(2)
    pool.shutdown()
    pool.shutdown()
    with pytest.raises(RuntimeError):
        pool.submit(lambda t: 1, CancellationToken())


def test_shutdown_with_wait_finishes_queued_jobs():
    pool = TokenPool(1)
    futures = [pool.submit(lambda t, i=i: i * i, CancellationToken()) for i in range(5)]
    pool.shutdown(wait=True)
    assert [f.result(timeout=0) for f in futures] == [0, 1, 4, 9, 16]


def test_workers_run_jobs_concurrently():
    pool = TokenPool(3)
    barrier = threading.Barrier(3)

    def meet(t):
        return barrier.wait(timeout=2)

    futures = [pool.submit(meet, CancellationToken()) for _ in range(3)]
    assert sorted(f.result(timeout=2) for f in futures) == [0, 1, 2]
    pool.shutdown()


def test_fn_receives_the_submitted_token():
    pool = TokenPool(1)
    token = CancellationToken()
    future = pool.submit(lambda t: t, token)
    assert future.result(timeout=2) is token
    pool.shutdown()


def test_cancel_all_leaves_finished_tokens_alone():
    pool = TokenPool(1)
    done_token = CancellationToken()
    assert pool.submit(lambda t: "done", done_token).result(timeout=2) == "done"
    pool.shutdown()
    pool.cancel_all()
    assert done_token.is_cancelled is False


def test_shutdown_without_wait_returns_and_threads_finish_later():
    pool = TokenPool(2)
    gate = threading.Event()
    future = pool.submit(lambda t: gate.wait(timeout=2), CancellationToken())
    pool.shutdown(wait=False)
    assert future.done() is False
    gate.set()
    assert future.result(timeout=2) is True
    with pytest.raises(RuntimeError):
        pool.submit(lambda t: 1, CancellationToken())


def test_shutdown_waits_for_running_jobs_by_default():
    pool = TokenPool(1)
    done = []

    def slow(token):
        time.sleep(0.05)
        done.append(1)
        return "ok"

    future = pool.submit(slow, CancellationToken())
    pool.shutdown()
    assert done == [1]
    assert future.result(timeout=0) == "ok"


def test_done_callback_calling_cancel_all_leaves_its_own_token_alone():
    pool = TokenPool(1)
    token = CancellationToken()
    future = pool.submit(lambda t: "done", token)
    future.add_done_callback(lambda f: pool.cancel_all())
    assert future.result(timeout=2) == "done"
    pool.shutdown()
    assert token.is_cancelled is False


def test_future_cancelled_before_start_is_skipped():
    pool = TokenPool(1)
    gate = threading.Event()
    started = []
    first = pool.submit(lambda t: gate.wait(2), CancellationToken())
    second = pool.submit(lambda t: started.append(1), CancellationToken())
    assert second.cancel() is True
    gate.set()
    assert first.result(timeout=2) is True
    pool.shutdown()
    assert started == []
    assert second.cancelled()
```
