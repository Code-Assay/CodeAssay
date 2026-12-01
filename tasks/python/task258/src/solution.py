"""Circuit breaker with closed, open and half_open states driven by an injected clock."""

import threading


class CircuitOpenError(RuntimeError):
    pass


class CircuitBreaker:
    def __init__(self, failure_threshold, recovery_seconds, clock):
        if isinstance(failure_threshold, bool) or not isinstance(failure_threshold, int):
            raise TypeError("failure_threshold must be an int")
        if failure_threshold < 1:
            raise ValueError("failure_threshold must be >= 1")
        if recovery_seconds < 0:
            raise ValueError("recovery_seconds must be >= 0")
        self.failure_threshold = failure_threshold
        self.recovery_seconds = float(recovery_seconds)
        self.clock = clock
        self._lock = threading.Lock()
        self._failures = 0
        self._opened_at = None
        self._trial_running = False

    def _state_locked(self):
        if self._opened_at is None:
            return "closed"
        if self.clock() - self._opened_at >= self.recovery_seconds:
            return "half_open"
        return "open"

    @property
    def state(self):
        with self._lock:
            return self._state_locked()

    def reset(self):
        with self._lock:
            self._failures = 0
            self._opened_at = None
            self._trial_running = False

    def call(self, fn, *args, **kwargs):
        with self._lock:
            trial_busy = self._trial_running
            state = self._state_locked()
            if state == "open" or (state == "half_open" and trial_busy):
                raise CircuitOpenError("circuit is open")
            if state == "half_open":
                self._trial_running = True
        try:
            result = fn(*args, **kwargs)
        except BaseException:
            with self._lock:
                if state == "half_open":
                    self._trial_running = False
                    self._opened_at = self.clock()
                else:
                    self._failures += 1
                    if self._failures >= self.failure_threshold:
                        self._opened_at = self.clock()
            raise
        with self._lock:
            self._failures = 0
            if state == "half_open":
                self._trial_running = False
                self._opened_at = None
        return result
