import math
from typing import Any, Callable


def _number(value: Any, name: str, minimum: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    if value < minimum:
        raise ValueError(f"{name} must be >= {minimum}")
    return float(value)


def _attempt(attempt: int) -> int:
    if isinstance(attempt, bool) or not isinstance(attempt, int):
        raise TypeError("attempt must be int")
    if attempt < 1:
        raise ValueError("attempt must be >= 1")
    return attempt


class FixedBackoff:
    def __init__(self, seconds: float) -> None:
        self.seconds = _number(seconds, "seconds", 0)

    def delay(self, attempt: int) -> float:
        _attempt(attempt)
        return self.seconds


class LinearBackoff:
    def __init__(self, base: float, step: float) -> None:
        self.base = _number(base, "base", 0)
        self.step = _number(step, "step", 0)

    def delay(self, attempt: int) -> float:
        return self.base + self.step * (_attempt(attempt) - 1)


class ExponentialBackoff:
    def __init__(self, base: float, factor: float, cap: float) -> None:
        self.base = _number(base, "base", 0)
        self.factor = _number(factor, "factor", 1)
        self.cap = _number(cap, "cap", 0)

    def delay(self, attempt: int) -> float:
        exponent = _attempt(attempt) - 1
        try:
            value = self.base * self.factor ** exponent
        except OverflowError:
            value = 0.0 if self.base == 0 else float("inf")
        return float(min(self.cap, value))


class RetryPolicy:
    def __init__(
        self,
        max_attempts: int,
        backoff: Any,
        retry_on: tuple[type, ...] = (Exception,),
        give_up_on: tuple[type, ...] = (),
    ) -> None:
        if isinstance(max_attempts, bool) or not isinstance(max_attempts, int):
            raise TypeError("max_attempts must be int")
        if max_attempts < 1:
            raise ValueError("max_attempts must be >= 1")
        if not callable(getattr(backoff, "delay", None)):
            raise TypeError("backoff must provide a callable delay")
        self.max_attempts = max_attempts
        self.backoff = backoff
        self.retry_on = tuple(retry_on)
        self.give_up_on = tuple(give_up_on)

    def should_retry(self, attempt: int, exc: BaseException) -> bool:
        if attempt >= self.max_attempts:
            return False
        if isinstance(exc, self.give_up_on):
            return False
        return isinstance(exc, self.retry_on)

    def execute(self, fn: Callable[[], Any], sleep: Callable[[float], None]) -> Any:
        if not callable(fn) or not callable(sleep):
            raise TypeError("fn and sleep must be callable")
        attempt = 1
        while True:
            try:
                return fn()
            except BaseException as exc:
                if not self.should_retry(attempt, exc):
                    raise
                sleep(self.backoff.delay(attempt))
                attempt += 1
