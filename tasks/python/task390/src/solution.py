import math
from typing import Any, Awaitable, Callable


def _number_at_least(value: Any, minimum: float, strict: bool, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if value < minimum or (strict and value == minimum):
        raise ValueError(f"{name} is out of range")
    return value


class AsyncRateLimiter:
    def __init__(
        self,
        rate: float,
        per: float,
        clock: Callable[[], float],
        sleep: Callable[[float], Awaitable[None]],
    ) -> None:
        self._rate = _number_at_least(rate, 1, False, "rate")
        self._per = _number_at_least(per, 0, True, "per")
        if not callable(clock) or not callable(sleep):
            raise TypeError("clock and sleep must be callable")
        self._clock = clock
        self._sleep = sleep
        self._tokens = float(self._rate)
        self._last = clock()

    def _refill(self) -> None:
        now = self._clock()
        elapsed = max(0.0, now - self._last)
        self._tokens = min(float(self._rate), self._tokens + elapsed * self._rate / self._per)
        self._last = now

    def try_acquire(self) -> bool:
        self._refill()
        if self._tokens >= 1:
            self._tokens -= 1
            return True
        return False

    async def acquire(self) -> None:
        while True:
            if self.try_acquire():
                return
            wait = (1 - self._tokens) * self._per / self._rate
            await self._sleep(wait)
