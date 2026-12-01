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
