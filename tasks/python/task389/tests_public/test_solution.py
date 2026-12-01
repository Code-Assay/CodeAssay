import threading
import time

import pytest

from src.solution import CancellationToken, OperationCancelled, TokenPool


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


def test_submit_rejects_bad_arguments():
    pool = TokenPool(1)
    with pytest.raises(TypeError):
        pool.submit(42, CancellationToken())
    with pytest.raises(TypeError):
        pool.submit(lambda t: None, "token")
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


def test_exception_from_fn_is_set_on_future():
    pool = TokenPool(1)

    def failing(t):
        raise ValueError("bad job")

    future = pool.submit(failing, CancellationToken())
    with pytest.raises(ValueError, match="bad job"):
        future.result(timeout=2)
    pool.shutdown()


def test_shutdown_with_wait_finishes_queued_jobs():
    pool = TokenPool(1)
    futures = [pool.submit(lambda t, i=i: i * i, CancellationToken()) for i in range(5)]
    pool.shutdown(wait=True)
    assert [f.result(timeout=0) for f in futures] == [0, 1, 4, 9, 16]


def test_fn_receives_the_submitted_token():
    pool = TokenPool(1)
    token = CancellationToken()
    future = pool.submit(lambda t: t, token)
    assert future.result(timeout=2) is token
    pool.shutdown()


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


def test_done_callback_calling_cancel_all_leaves_its_own_token_alone():
    pool = TokenPool(1)
    token = CancellationToken()
    future = pool.submit(lambda t: "done", token)
    future.add_done_callback(lambda f: pool.cancel_all())
    assert future.result(timeout=2) == "done"
    pool.shutdown()
    assert token.is_cancelled is False


def test_worker_keeps_serving_after_a_cancelled_future():
    pool = TokenPool(1)
    gate = threading.Event()
    first = pool.submit(lambda t: gate.wait(2), CancellationToken())
    second = pool.submit(lambda t: "never", CancellationToken())
    assert second.cancel() is True
    third = pool.submit(lambda t: "after", CancellationToken())
    gate.set()
    assert first.result(timeout=2) is True
    assert third.result(timeout=2) == "after"
    pool.shutdown()
