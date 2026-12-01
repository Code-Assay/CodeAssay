# task236: Login Attempt Lockout

## Description

In src/solution.py implement `class LoginGuard` using only the Python standard library. `LoginGuard(max_failures: int, window_seconds: float, lockout_seconds: float, clock=None)` raises ValueError if max_failures < 1, window_seconds <= 0, or lockout_seconds <= 0. All times are floats in seconds passed explicitly as `now`; the guard never reads the wall clock. Every method accepts `now: float | None = None`; when now is None the guard calls clock() to obtain it, and if clock is also None it raises ValueError. Methods: `record_failure(user: str, now=None) -> None`, `record_success(user: str, now=None) -> None`, `is_locked(user: str, now=None) -> bool`, and `retry_after(user: str, now=None) -> float`. A user is locked from the moment of the failure that triggered the lock until lock_until = that failure time + lockout_seconds; is_locked returns True exactly when now < lock_until, and retry_after returns lock_until - now when locked and 0.0 otherwise. record_failure with a user that is currently locked is ignored (it does not extend the lock and is not remembered). Otherwise the failure time is appended to the user's history, every history entry with time < now - window_seconds is dropped (an entry exactly window_seconds old is kept), and if the history then holds at least max_failures entries the user becomes locked at now and the history is cleared. record_success clears the user's failure history and any active lock. A user with no history is not locked and has retry_after 0.0. Example: g = LoginGuard(3, 60.0, 300.0); g.record_failure("bob", 0.0); g.record_failure("bob", 10.0); g.is_locked("bob", 10.0) is False; g.record_failure("bob", 20.0) locks bob until 320.0, so g.is_locked("bob", 319.9) is True, g.is_locked("bob", 320.0) is False, and g.retry_after("bob", 100.0) is 220.0.

## Reference solution (src/solution.py)

```python
"""Sliding-window login failure lockout with explicit timestamps."""


class LoginGuard:
    def __init__(self, max_failures: int, window_seconds: float, lockout_seconds: float, clock=None):
        if max_failures < 1:
            raise ValueError("max_failures must be >= 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be > 0")
        if lockout_seconds <= 0:
            raise ValueError("lockout_seconds must be > 0")
        self.max_failures = max_failures
        self.window_seconds = float(window_seconds)
        self.lockout_seconds = float(lockout_seconds)
        self.clock = clock
        self._failures = {}
        self._lock_until = {}

    def _now(self, now):
        if now is not None:
            return float(now)
        if self.clock is None:
            raise ValueError("now is required when no clock is configured")
        return float(self.clock())

    def is_locked(self, user: str, now=None) -> bool:
        now = self._now(now)
        return now < self._lock_until.get(user, float("-inf"))

    def retry_after(self, user: str, now=None) -> float:
        now = self._now(now)
        until = self._lock_until.get(user)
        if until is None or now >= until:
            return 0.0
        return until - now

    def record_failure(self, user: str, now=None) -> None:
        now = self._now(now)
        if self.is_locked(user, now):
            return
        history = self._failures.setdefault(user, [])
        history.append(now)
        cutoff = now - self.window_seconds
        history[:] = [t for t in history if t >= cutoff]
        if len(history) >= self.max_failures:
            self._lock_until[user] = now + self.lockout_seconds
            self._failures.pop(user, None)

    def record_success(self, user: str, now=None) -> None:
        self._now(now)
        self._failures.pop(user, None)
        self._lock_until.pop(user, None)
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import LoginGuard


def fail_times(guard, user, times):
    for t in times:
        guard.record_failure(user, t)


def test_example_from_description():
    g = LoginGuard(3, 60.0, 300.0)
    g.record_failure("bob", 0.0)
    g.record_failure("bob", 10.0)
    assert g.is_locked("bob", 10.0) is False
    g.record_failure("bob", 20.0)
    assert g.is_locked("bob", 319.9) is True
    assert g.is_locked("bob", 320.0) is False
    assert g.retry_after("bob", 100.0) == 220.0


def test_below_threshold_is_not_locked():
    g = LoginGuard(3, 60.0, 300.0)
    fail_times(g, "amy", [1.0, 2.0])
    assert g.is_locked("amy", 2.0) is False
    assert g.retry_after("amy", 2.0) == 0.0
    g.record_failure("amy", 3.0)
    assert g.is_locked("amy", 3.0) is True


def test_window_boundary_inclusive():
    g = LoginGuard(3, 10.0, 100.0)
    fail_times(g, "u", [0.0, 5.0, 10.0])
    assert g.is_locked("u", 10.0) is True
    h = LoginGuard(3, 10.0, 100.0)
    fail_times(h, "u", [0.0, 5.0, 10.1])
    assert h.is_locked("u", 10.1) is False
    h.record_failure("u", 12.0)
    assert h.is_locked("u", 12.0) is True


def test_non_positive_parameters_raise():
    with pytest.raises(ValueError):
        LoginGuard(0, 60.0, 300.0)
    with pytest.raises(ValueError):
        LoginGuard(3, 0.0, 300.0)
    with pytest.raises(ValueError):
        LoginGuard(3, 60.0, 0.0)
    with pytest.raises(ValueError):
        LoginGuard(3, -1.0, 300.0)
    assert LoginGuard(1, 0.5, 0.5).is_locked("x", 0.0) is False


def test_lockout_boundaries_and_retry_after():
    g = LoginGuard(2, 60.0, 30.0)
    fail_times(g, "u", [100.0, 110.0])
    assert g.is_locked("u", 139.9) is True
    assert g.retry_after("u", 139.9) == pytest.approx(0.1)
    assert g.is_locked("u", 140.0) is False
    assert g.retry_after("u", 140.0) == 0.0
    assert g.is_locked("u", 140.1) is False
    assert g.retry_after("u", 110.0) == 30.0


def test_missing_now_without_clock_raises():
    g = LoginGuard(3, 60.0, 300.0)
    with pytest.raises(ValueError):
        g.is_locked("u")
    with pytest.raises(ValueError):
        g.record_failure("u")


def test_failures_during_lockout_do_not_extend_it():
    g = LoginGuard(2, 60.0, 30.0)
    fail_times(g, "u", [0.0, 1.0])
    g.record_failure("u", 20.0)
    g.record_failure("u", 29.0)
    assert g.retry_after("u", 29.0) == pytest.approx(2.0)
    assert g.is_locked("u", 31.0) is False
    g.record_failure("u", 31.0)
    assert g.is_locked("u", 31.0) is False
    g.record_failure("u", 32.0)
    assert g.is_locked("u", 32.0) is True


def test_success_clears_history_and_lock():
    g = LoginGuard(3, 60.0, 300.0)
    fail_times(g, "u", [0.0, 1.0])
    g.record_success("u", 2.0)
    fail_times(g, "u", [3.0, 4.0])
    assert g.is_locked("u", 4.0) is False
    g.record_failure("u", 5.0)
    assert g.is_locked("u", 5.0) is True
    g.record_success("u", 6.0)
    assert g.is_locked("u", 6.0) is False
    assert g.retry_after("u", 6.0) == 0.0


def test_injected_clock_is_used_when_now_is_none():
    times = iter([0.0, 1.0, 2.0, 2.0, 2.5])
    g = LoginGuard(3, 60.0, 10.0, clock=lambda: next(times))
    g.record_failure("u")
    g.record_failure("u")
    g.record_failure("u")
    assert g.is_locked("u") is True
    assert g.retry_after("u") == pytest.approx(9.5)


def test_users_are_independent_and_unknown_user_is_free():
    g = LoginGuard(1, 60.0, 300.0)
    g.record_failure("a", 0.0)
    assert g.is_locked("a", 0.0) is True
    assert g.is_locked("b", 0.0) is False
    assert g.retry_after("b", 0.0) == 0.0
    assert g.retry_after("nobody", 1e9) == 0.0


def test_old_failures_fall_out_of_window():
    g = LoginGuard(3, 10.0, 100.0)
    fail_times(g, "u", [0.0, 1.0, 50.0, 51.0])
    assert g.is_locked("u", 51.0) is False
    g.record_failure("u", 52.0)
    assert g.is_locked("u", 52.0) is True
```
