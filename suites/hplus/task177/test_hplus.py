import threading

import pytest

from src.solution import ResourcePool


def test_rule05_acquire_without_timeout_keeps_waiting_while_no_permit_is_free():
    """Rule 5: timeout=None waits forever"""
    pool_a = ResourcePool(1)
    pool_b = ResourcePool(1)
    assert pool_a.acquire() is True
    assert pool_b.acquire() is True
    returned_a = threading.Event()
    returned_b = threading.Event()

    def default_timeout():
        pool_a.acquire()
        returned_a.set()

    def explicit_none():
        pool_b.acquire(timeout=None)
        returned_b.set()

    threads = [
        threading.Thread(target=default_timeout, daemon=True),
        threading.Thread(target=explicit_none, daemon=True),
    ]
    for t in threads:
        t.start()
    # Fixed short wait: a call that waits forever cannot return during it.
    returned_a.wait(0.3)
    returned_early = (returned_a.is_set(), returned_b.is_set())
    pool_a.release()
    pool_b.release()
    for t in threads:
        t.join(30)
    assert returned_early == (False, False)


def test_rule06_timeout_zero_returns_false_without_waiting_for_a_permit():
    """Rule 6: timeout=0 tries once without blocking"""
    for capacity in (1, 3):
        pool = ResourcePool(capacity)
        for _ in range(capacity):
            assert pool.acquire() is True
        result = []
        t = threading.Thread(target=lambda: result.append(pool.acquire(timeout=0)), daemon=True)
        t.start()
        # The timeout of the join only ends the test for a call that blocks.
        t.join(10)
        got = list(result)
        if t.is_alive():
            pool.release()
            t.join(10)
        assert got == [False]


def test_rule08_release_with_no_permit_checked_out_raises_value_error():
    """Rule 8: and must raise ValueError if called when no permits are currently checked out (i.e. it would push availability above capacity)"""
    fresh = ResourcePool(1)
    with pytest.raises(ValueError):
        fresh.release()

    pool = ResourcePool(4)
    pool.acquire()
    pool.acquire()
    pool.acquire()
    pool.release()
    pool.release()
    pool.release()
    with pytest.raises(ValueError):
        pool.release()


def test_rule11_slot_raises_timeout_error_when_no_permit_becomes_free():
    """Rule 11: (raising TimeoutError if it cannot within timeout)"""
    pool = ResourcePool(1)
    assert pool.acquire() is True
    with pytest.raises(TimeoutError):
        with pool.slot(timeout=0.05):
            pass

    pool = ResourcePool(2)
    assert pool.acquire() is True
    assert pool.acquire() is True
    with pytest.raises(TimeoutError):
        with pool.slot(timeout=0.02):
            pass


def test_rule13_threads_that_acquire_at_the_same_moment_do_not_exceed_capacity():
    """Rule 13: At every instant the number of threads that have acquired but not yet released must never exceed capacity"""
    for capacity, n_threads in ((2, 8), (1, 6), (3, 9)):
        pool = ResourcePool(capacity)
        barrier = threading.Barrier(n_threads)
        granted = []

        def worker(pool=pool, barrier=barrier, granted=granted):
            barrier.wait(30)
            granted.append(pool.acquire(timeout=0.2))

        threads = [threading.Thread(target=worker, daemon=True) for _ in range(n_threads)]
        for t in threads:
            t.start()
        wait = 30
        for t in threads:
            t.join(wait)
            if t.is_alive():
                wait = 0
        # No thread releases, so every True is a permit that is still held.
        assert granted.count(True) <= capacity


def test_rule14_worked_example():
    """Rule 14: Example: pool = ResourcePool(2); two threads each call acquire() and succeed, driving available() to 0; a third acquire(timeout=0.1) returns False; after one holder calls release(), available() is 1 and the next acquire() succeeds; calling release() once more than acquired raises ValueError."""
    pool = ResourcePool(2)
    first_two = []
    holders = [threading.Thread(target=lambda: first_two.append(pool.acquire()), daemon=True) for _ in range(2)]
    for t in holders:
        t.start()
    for t in holders:
        t.join(30)
    assert first_two == [True, True]
    assert pool.available() == 0
    assert pool.acquire(timeout=0.1) is False
    pool.release()
    assert pool.available() == 1
    following = []
    t = threading.Thread(target=lambda: following.append(pool.acquire()), daemon=True)
    t.start()
    t.join(30)
    assert following == [True]
    pool.release()
    pool.release()
    with pytest.raises(ValueError):
        pool.release()
