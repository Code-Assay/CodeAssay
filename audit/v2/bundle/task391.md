# task391: Leader Election with Lease

## Description

Implement class LeaseLock(clock: Callable[[], float], ttl: float), a lease that threads compete for. The constructor raises TypeError when clock is not callable and ValueError unless ttl is a finite int or float (a bool, NaN, or infinity does not count) greater than 0. Every method except holder takes an owner name and raises TypeError when owner is not a str and ValueError when it is the empty string. A lease is valid while a holder is recorded and clock() is less than the lease expiry time; at clock() equal to or greater than the expiry time the lease counts as expired, exactly as if it had never been taken, and this holds for every method. acquire(owner: str) -> bool succeeds, returning True, only when no valid lease exists; it then records owner as the holder with expiry clock() + ttl. It returns False while a valid lease exists, even when owner is the current holder. renew(owner: str) -> bool returns True and sets the expiry to clock() + ttl only when owner holds a valid lease, and returns False otherwise. release(owner: str) -> bool clears the lease and returns True only when owner holds a valid lease, and returns False otherwise. holder() -> str | None returns the owner of the valid lease or None. Every method runs its whole check and update under one internal lock, so when many threads call acquire at the same moment exactly one of them succeeds. Example: with the clock at 0 and ttl 10, acquire('a') returns True, acquire('b') returns False, and holder() returns 'a'; with the clock at 5, renew('a') returns True; with the clock at 14, holder() still returns 'a'; with the clock at 15, holder() returns None and acquire('b') returns True without any release.

## Reference solution (src/solution.py)

```python
import math
import threading
from typing import Callable


class LeaseLock:
    def __init__(self, clock: Callable[[], float], ttl: float) -> None:
        if not callable(clock):
            raise TypeError("clock must be callable")
        if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or not math.isfinite(ttl) or ttl <= 0:
            raise ValueError("ttl must be a positive number")
        self._clock = clock
        self._ttl = ttl
        self._lock = threading.Lock()
        self._holder: str | None = None
        self._expires_at = 0.0

    @staticmethod
    def _check_owner(owner: str) -> None:
        if not isinstance(owner, str):
            raise TypeError("owner must be a str")
        if owner == "":
            raise ValueError("owner must not be empty")

    def _valid_holder(self) -> str | None:
        if self._holder is not None and self._clock() < self._expires_at:
            return self._holder
        return None

    def acquire(self, owner: str) -> bool:
        self._check_owner(owner)
        with self._lock:
            if self._valid_holder() is not None:
                return False
            self._holder = owner
            self._expires_at = self._clock() + self._ttl
            return True

    def renew(self, owner: str) -> bool:
        self._check_owner(owner)
        with self._lock:
            if self._valid_holder() != owner:
                return False
            self._expires_at = self._clock() + self._ttl
            return True

    def release(self, owner: str) -> bool:
        self._check_owner(owner)
        with self._lock:
            if self._valid_holder() != owner:
                return False
            self._holder = None
            return True

    def holder(self) -> str | None:
        with self._lock:
            return self._valid_holder()
```

## Full test suite (tests/test_solution.py)

```python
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


def test_example_from_description():
    clock = FakeClock(0)
    lease = LeaseLock(clock, 10)
    assert lease.acquire("a") is True
    assert lease.acquire("b") is False
    assert lease.holder() == "a"
    clock.now = 5
    assert lease.renew("a") is True
    clock.now = 14
    assert lease.holder() == "a"
    clock.now = 15
    assert lease.holder() is None
    assert lease.acquire("b") is True
    assert lease.holder() == "b"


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


def test_invalid_ttl_and_clock_raise():
    for bad in (0, -1, True, "10", None, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            LeaseLock(FakeClock(), bad)
    with pytest.raises(TypeError):
        LeaseLock(5, 10)
    assert LeaseLock(FakeClock(), 0.5).holder() is None


def test_invalid_owner_raises():
    lease = LeaseLock(FakeClock(), 10)
    for method in (lease.acquire, lease.renew, lease.release):
        with pytest.raises(TypeError):
            method(42)
        with pytest.raises(ValueError):
            method("")
    assert lease.holder() is None


def test_expiry_boundary_is_exact():
    clock = FakeClock(100)
    lease = LeaseLock(clock, 10)
    assert lease.acquire("a") is True
    clock.now = 109.9
    assert lease.holder() == "a"
    assert lease.acquire("b") is False
    clock.now = 110
    assert lease.holder() is None
    assert lease.renew("a") is False
    assert lease.release("a") is False
    assert lease.acquire("b") is True
    assert lease.holder() == "b"


def test_renew_by_non_holder_or_after_expiry_fails():
    clock = FakeClock(0)
    lease = LeaseLock(clock, 10)
    assert lease.renew("a") is False
    assert lease.acquire("a") is True
    assert lease.renew("b") is False
    clock.now = 10
    assert lease.renew("a") is False
    assert lease.holder() is None


def test_exactly_one_thread_wins_a_race():
    lease = LeaseLock(FakeClock(0), 60)
    results = run_threads(8, lambda i: lease.acquire(f"worker-{i}"))
    assert results.count(True) == 1
    winner = results.index(True)
    assert lease.holder() == f"worker-{winner}"


def test_takeover_after_ttl_without_release():
    clock = FakeClock(0)
    lease = LeaseLock(clock, 10)
    assert lease.acquire("old") is True
    clock.now = 10
    results = run_threads(8, lambda i: lease.acquire(f"new-{i}"))
    assert results.count(True) == 1
    assert lease.holder() == f"new-{results.index(True)}"
    assert lease.renew("old") is False


def test_release_then_holder_is_none_and_release_again_fails():
    lease = LeaseLock(FakeClock(0), 1)
    assert lease.acquire("x") is True
    assert lease.release("x") is True
    assert lease.holder() is None
    assert lease.release("x") is False
    assert lease.renew("x") is False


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


def test_repeated_renewals_keep_the_lease_alive():
    clock = FakeClock(0)
    lease = LeaseLock(clock, 5)
    assert lease.acquire("a") is True
    for step in range(1, 6):
        clock.now = step * 4
        assert lease.renew("a") is True
        assert lease.acquire("b") is False
    clock.now = 24.5
    assert lease.holder() == "a"
    clock.now = 25
    assert lease.holder() is None


def test_holder_cannot_reacquire_while_valid():
    clock = FakeClock(0)
    lease = LeaseLock(clock, 10)
    assert lease.acquire("a") is True
    assert lease.acquire("a") is False
    clock.now = 3
    assert lease.acquire("a") is False
    assert lease.holder() == "a"


def test_acquire_release_loops_give_mutual_exclusion():
    lease = LeaseLock(FakeClock(0), 1000)
    inside = [0]
    peak = [0]
    counter_lock = threading.Lock()

    def worker(index):
        name = f"t{index}"
        count = 0
        for _ in range(400):
            if lease.acquire(name):
                with counter_lock:
                    inside[0] += 1
                    peak[0] = max(peak[0], inside[0])
                count += 1
                with counter_lock:
                    inside[0] -= 1
                assert lease.release(name) is True
        return count

    results = run_threads(8, worker)
    assert peak[0] == 1
    assert sum(results) >= 1
    assert lease.holder() is None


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
```
