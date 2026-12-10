import concurrent.futures
import threading

import pytest

from src.solution import CancellationToken, OperationCancelled, TokenPool


def _own_token_cancelled_by_done_callback(fail):
    pool = TokenPool(1)
    gate = threading.Event()
    called = threading.Event()
    token = CancellationToken()

    def job(t):
        gate.wait(timeout=10)
        if fail:
            raise KeyError("job failed")
        return "finished"

    def callback(future):
        pool.cancel_all()
        called.set()

    try:
        future = pool.submit(job, token)
        future.add_done_callback(callback)
        gate.set()
        called.wait(timeout=10)
        return token.is_cancelled
    finally:
        gate.set()
        pool.shutdown(wait=False)


def test_rule01_operation_cancelled_is_a_runtime_error():
    """Rule 1: class OperationCancelled(RuntimeError)"""
    assert issubclass(OperationCancelled, RuntimeError)


def test_rule03_cancel_returns_none():
    """Rule 3: cancel() -> None"""
    assert CancellationToken().cancel() is None


def test_rule05_cancel_can_be_called_again():
    """Rule 5: and may be called any number of times"""
    token = CancellationToken()
    for _ in range(4):
        token.cancel()
        assert token.is_cancelled


def test_rule08_check_returns_none_while_not_cancelled():
    """Rule 8: check() -> None returns None while not cancelled"""
    token = CancellationToken()
    assert token.check() is None
    assert token.check() is None
    assert CancellationToken().check() is None


def test_rule14_submit_rejects_fn_that_is_not_callable():
    """Rule 14: raises TypeError when fn is not callable"""
    pool = TokenPool(1)
    try:
        for bad in (None, "print", 3.5, [len]):
            with pytest.raises(TypeError):
                pool.submit(bad, CancellationToken())
    finally:
        pool.shutdown(wait=False)


def test_rule15_submit_rejects_token_of_another_type():
    """Rule 15: or token is not a CancellationToken"""
    pool = TokenPool(1)
    try:
        for bad in (None, 7, object(), threading.Event()):
            with pytest.raises(TypeError):
                pool.submit(lambda t: 1, bad)
    finally:
        pool.shutdown(wait=False)


def test_rule17_submit_returns_a_future():
    """Rule 17: and otherwise queues the job and returns a Future"""
    pool = TokenPool(2)
    try:
        first = pool.submit(lambda t: "x", CancellationToken())
        second = pool.submit(lambda t: None, CancellationToken())
        assert isinstance(first, concurrent.futures.Future)
        assert isinstance(second, concurrent.futures.Future)
    finally:
        pool.shutdown(wait=False)


def test_rule18_jobs_start_in_submission_order():
    """Rule 18: Jobs start in submission order as workers become free"""
    pool = TokenPool(1)
    gate = threading.Event()
    running = threading.Event()
    order = []

    def first(t):
        running.set()
        gate.wait(timeout=10)
        order.append("first")

    try:
        futures = [pool.submit(first, CancellationToken())]
        running.wait(timeout=10)
        for name in ("pear", "apple", "plum", "fig"):
            futures.append(pool.submit(lambda t, name=name: order.append(name), CancellationToken()))
        gate.set()
        for future in futures:
            future.result(timeout=10)
    finally:
        gate.set()
        pool.shutdown(wait=False)
    assert order == ["first", "pear", "apple", "plum", "fig"]


def test_rule24_cancel_all_returns_none():
    """Rule 24: cancel_all() -> None"""
    pool = TokenPool(1)
    gate = threading.Event()
    try:
        assert pool.cancel_all() is None
        pool.submit(lambda t: gate.wait(timeout=10), CancellationToken())
        assert pool.cancel_all() is None
    finally:
        gate.set()
        pool.shutdown(wait=False)


def test_rule28_done_callback_that_calls_cancel_all_keeps_its_own_token():
    """Rule 28: a job counts as finished before its future is completed, so a done callback that calls cancel_all does not cancel its own token"""
    assert not _own_token_cancelled_by_done_callback(fail=False)
    assert not _own_token_cancelled_by_done_callback(fail=True)


def test_rule30_shutdown_returns_none():
    """Rule 30: shutdown(wait: bool = True) -> None"""
    assert TokenPool(1).shutdown() is None
    assert TokenPool(2).shutdown(wait=False) is None
