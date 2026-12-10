import threading

import pytest

from src.solution import LeaseLock


def test_rule07_owner_that_is_not_a_str_raises_type_error():
    """Rule 7: Every method except holder takes an owner name and raises TypeError when owner is not a str"""
    lease = LeaseLock(lambda: 0.0, 5)
    for bad in (None, 7.5, b"a", ["a"]):
        with pytest.raises(TypeError):
            lease.acquire(bad)
        with pytest.raises(TypeError):
            lease.renew(bad)
        with pytest.raises(TypeError):
            lease.release(bad)


def test_rule08_empty_owner_raises_value_error():
    """Rule 8: and ValueError when it is the empty string"""
    free = LeaseLock(lambda: 3.0, 2.5)
    held = LeaseLock(lambda: 3.0, 2.5)
    assert held.acquire("node-1") is True
    for lease in (free, held):
        with pytest.raises(ValueError):
            lease.acquire("")
        with pytest.raises(ValueError):
            lease.renew("")
        with pytest.raises(ValueError):
            lease.release("")


def test_rule15_holder_of_a_valid_lease_cannot_acquire_again():
    """Rule 15: even when owner is the current holder"""
    now = [100.0]
    lease = LeaseLock(lambda: now[0], 30)
    assert lease.acquire("node-1") is True
    assert lease.acquire("node-1") is False
    now[0] = 129.5
    assert lease.acquire("node-1") is False


def test_rule24_two_threads_that_acquire_at_the_same_moment():
    """Rule 24: Every method runs its whole check and update under one internal lock, so when many threads call acquire at the same moment exactly one of them succeeds"""
    now = [0.0]
    gate = [False]
    calls = [0]
    guard = threading.Condition()

    def clock():
        # Once the gate is on, a call of the clock answers when a later call of
        # the clock has arrived, or when the wait runs out. Two threads that are
        # inside acquire at the same moment therefore stay there together.
        if gate[0]:
            with guard:
                calls[0] += 1
                mine = calls[0]
                guard.notify_all()
                guard.wait_for(lambda: calls[0] > mine, timeout=0.5)
        return now[0]

    lease = LeaseLock(clock, 10)
    assert lease.acquire("old") is True
    now[0] = 25.0
    gate[0] = True
    results = [None, None]

    def worker(index):
        results[index] = lease.acquire(f"new-{index}")

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=30)
    assert all(not t.is_alive() for t in threads)
    assert results.count(True) == 1
