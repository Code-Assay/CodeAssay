"""Per-key sliding window rate limiter driven by an injected clock."""

import collections
import threading


class SlidingWindowLimiter:
    def __init__(self, limit, window_seconds, clock):
        if limit < 1:
            raise ValueError("limit must be >= 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be > 0")
        self.limit = limit
        self.window_seconds = float(window_seconds)
        self.clock = clock
        self._lock = threading.Lock()
        self._stamps = collections.defaultdict(collections.deque)

    def _prune(self, key, now):
        cutoff = now - self.window_seconds
        dq = collections.deque(t for t in self._stamps[key] if t > cutoff)
        self._stamps[key] = dq
        return dq

    def allow(self, key):
        with self._lock:
            now = float(self.clock())
            dq = self._prune(key, now)
            if len(dq) < self.limit:
                dq.append(now)
                return True
            return False

    def remaining(self, key):
        with self._lock:
            now = float(self.clock())
            return self.limit - len(self._prune(key, now))

    def retry_after(self, key):
        with self._lock:
            now = float(self.clock())
            dq = self._prune(key, now)
            if len(dq) < self.limit:
                return 0.0
            return min(dq) + self.window_seconds - now
