import threading

import pytest

from src.solution import LeaseLock


class FakeClock:
    def __init__(self, now=0.0):
        self.now = now

    def __call__(self):
        return self.now


def run_threads(count, target):
    barrier = threading.Barrier(count)
    results = [None] * count

    def worker(index):
        barrier.wait(timeout=5)
        results[index] = target(index)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(count)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=10)
    assert all(not t.is_alive() for t in threads)
    return results


def test_release_frees_the_lease_for_others():
    clock = FakeClock(0)
    lease = LeaseLock(clock, 10)
    assert lease.acquire("a") is True
    assert lease.release("b") is False
    assert lease.holder() == "a"
    assert lease.release("a") is True
    assert lease.holder() is None
    assert lease.release("a") is False
    assert lease.acquire("b") is True


def test_invalid_owner_raises():
    lease = LeaseLock(FakeClock(), 10)
    for method in (lease.acquire, lease.renew, lease.release):
        with pytest.raises(TypeError):
            method(42)
        with pytest.raises(ValueError):
            method("")
    assert lease.holder() is None


def test_renew_by_non_holder_or_after_expiry_fails():
    clock = FakeClock(0)
    lease = LeaseLock(clock, 10)
    assert lease.renew("a") is False
    assert lease.acquire("a") is True
    assert lease.renew("b") is False
    clock.now = 10
    assert lease.renew("a") is False
    assert lease.holder() is None


def test_takeover_after_ttl_without_release():
    clock = FakeClock(0)
    lease = LeaseLock(clock, 10)
    assert lease.acquire("old") is True
    clock.now = 10
    results = run_threads(8, lambda i: lease.acquire(f"new-{i}"))
    assert results.count(True) == 1
    assert lease.holder() == f"new-{results.index(True)}"
    assert lease.renew("old") is False


def test_renew_extends_beyond_the_original_expiry():
    clock = FakeClock(0)
    lease = LeaseLock(clock, 10)
    assert lease.acquire("a") is True
    clock.now = 9
    assert lease.renew("a") is True
    clock.now = 10
    assert lease.holder() == "a"
    clock.now = 18.5
    assert lease.holder() == "a"
    clock.now = 19
    assert lease.holder() is None


def test_holder_cannot_reacquire_while_valid():
    clock = FakeClock(0)
    lease = LeaseLock(clock, 10)
    assert lease.acquire("a") is True
    assert lease.acquire("a") is False
    clock.now = 3
    assert lease.acquire("a") is False
    assert lease.holder() == "a"


def test_float_clock_and_ttl():
    clock = FakeClock(0.25)
    lease = LeaseLock(clock, 0.5)
    assert lease.acquire("a") is True
    clock.now = 0.7
    assert lease.holder() == "a"
    clock.now = 0.75
    assert lease.holder() is None
    assert lease.acquire("b") is True
    clock.now = 1.0
    assert lease.renew("b") is True
    clock.now = 1.49
    assert lease.holder() == "b"
