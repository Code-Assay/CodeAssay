import threading


class NonceRegistry:
    """Bounded replay-protection registry keyed by nonce."""

    def __init__(self, window_seconds: int) -> None:
        if isinstance(window_seconds, bool) or not isinstance(window_seconds, int) or window_seconds <= 0:
            raise ValueError("window_seconds must be an int > 0")
        self._window = window_seconds
        self._seen: dict = {}
        self._lock = threading.Lock()

    @staticmethod
    def _check_int(value, name: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an int")

    def check_and_store(self, nonce, timestamp: int, now: int) -> bool:
        self._check_int(timestamp, "timestamp")
        self._check_int(now, "now")
        if not isinstance(nonce, str) or not nonce:
            return False
        if abs(now - timestamp) > self._window:
            return False
        with self._lock:
            if nonce in self._seen:
                return False
            self._seen[nonce] = timestamp
            return True

    def purge(self, now: int) -> int:
        self._check_int(now, "now")
        cutoff = now - self._window
        with self._lock:
            stale = [n for n, ts in self._seen.items() if ts < cutoff]
            for n in stale:
                del self._seen[n]
            return len(stale)

    def seen(self, nonce) -> bool:
        with self._lock:
            return nonce in self._seen

    @property
    def size(self) -> int:
        with self._lock:
            return len(self._seen)
