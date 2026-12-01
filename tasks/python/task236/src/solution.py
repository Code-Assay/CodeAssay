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
