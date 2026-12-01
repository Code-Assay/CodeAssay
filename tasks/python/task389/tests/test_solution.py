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
