import sys
import threading

import pytest

from src.solution import CountDownLatch


def test_rule01_concurrent_count_down_calls_are_all_counted():
    """Rule 1: thread-safe class"""
    n_threads, per_thread, rest = 8, 20_000, 5
    latch = CountDownLatch(n_threads * per_thread + rest)
    barrier = threading.Barrier(n_threads)

    def worker():
        barrier.wait(timeout=60)
        for _ in range(per_thread):
            latch.count_down()

    threads = [threading.Thread(target=worker, daemon=True) for _ in range(n_threads)]
    old_interval = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=120)
    finally:
        sys.setswitchinterval(old_interval)
    assert all(not t.is_alive() for t in threads)
    assert latch.get_count() == rest


def test_rule02_negative_count_raises_value_error():
    """Rule 2: __init__ raises ValueError if count < 0"""
    for count in (-2, -40):
        with pytest.raises(ValueError):
            CountDownLatch(count)


def test_rule07_await_returns_false_when_the_timeout_elapses_first():
    """Rule 7: or returns False if timeout seconds elapse first"""
    latch = CountDownLatch(3)
    latch.count_down()
    assert latch.await_latch(timeout=0.05) is False
    assert latch.await_latch(timeout=0.02) is False


def test_rule08_await_without_timeout_keeps_waiting():
    """Rule 8: (timeout=None waits forever)"""
    latch = CountDownLatch(1)
    returned = []
    waiters = [
        threading.Thread(target=lambda: returned.append(latch.await_latch()), daemon=True),
        threading.Thread(target=lambda: returned.append(latch.await_latch(timeout=None)), daemon=True),
    ]
    for t in waiters:
        t.start()
    try:
        # A fixed wait: a call that waits forever has not returned after it.
        for t in waiters:
            t.join(timeout=0.25)
        assert all(t.is_alive() for t in waiters)
        assert returned == []
    finally:
        latch.count_down()
        for t in waiters:
            t.join(timeout=10)


def test_rule10_every_waiting_thread_is_released_at_zero():
    """Rule 10: When the count transitions to 0 every currently-waiting thread must be released"""
    parties = 5
    latch = CountDownLatch(2)
    done = threading.Semaphore(0)

    def waiter():
        latch.await_latch(timeout=120)
        done.release()

    threads = [threading.Thread(target=waiter, daemon=True) for _ in range(parties)]
    for t in threads:
        t.start()
    latch.count_down()
    # A fixed wait that lets the threads reach await_latch; the count is still 1, so none can end.
    threads[0].join(timeout=0.3)
    latch.count_down()
    released = 0
    # The timeout only ends the test when a thread is never released.
    while released < parties and done.acquire(timeout=10):
        released += 1
    assert released == parties


def test_rule12_worked_example():
    """Rule 12: Example: latch = CountDownLatch(2); a worker calls latch.count_down() twice; a thread blocked in latch.await_latch() unblocks and returns True only after the second call; latch.await_latch(timeout=0.1) returns False while get_count() is still 1"""
    latch = CountDownLatch(2)
    returned = []
    blocked = threading.Thread(target=lambda: returned.append(latch.await_latch()), daemon=True)
    blocked.start()
    try:
        latch.count_down()
        assert latch.await_latch(timeout=0.1) is False
        assert latch.get_count() == 1
        assert blocked.is_alive()
        assert returned == []
    finally:
        latch.count_down()
        blocked.join(timeout=10)
    assert not blocked.is_alive()
    assert returned == [True]
