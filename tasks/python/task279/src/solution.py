import math


class RunningStats:
    """Welford accumulator: count, mean, and sum of squared deviations only."""

    def __init__(self) -> None:
        self._n = 0
        self._mean = 0.0
        self._m2 = 0.0
        self._min = None
        self._max = None

    def add(self, x: float) -> None:
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise TypeError("x must be an int or a float")
        self._n += 1
        delta = x - self._mean
        self._mean += delta / self._n
        self._m2 += delta * (x - self._mean)
        self._min = x if self._min is None else min(self._min, x)
        self._max = x if self._max is None else max(self._max, x)

    @property
    def count(self) -> int:
        return self._n

    @property
    def mean(self) -> float:
        if self._n == 0:
            raise ValueError("mean of an empty accumulator")
        return self._mean

    @property
    def variance(self) -> float:
        return self._m2 / self._n if self._n >= 2 else 0.0

    @property
    def sample_variance(self) -> float | None:
        return self._m2 / (self._n - 1) if self._n >= 2 else None

    @property
    def std(self) -> float:
        return math.sqrt(self.variance)

    @property
    def min(self) -> float:
        if self._n == 0:
            raise ValueError("min of an empty accumulator")
        return self._min

    @property
    def max(self) -> float:
        if self._n == 0:
            raise ValueError("max of an empty accumulator")
        return self._max

    def merge(self, other: "RunningStats") -> "RunningStats":
        if not isinstance(other, RunningStats):
            raise TypeError("other must be a RunningStats")
        merged = RunningStats()
        merged._n = self._n + other._n
        if merged._n == 0:
            return merged
        delta = other._mean - self._mean
        merged._mean = self._mean + delta * other._n / merged._n
        merged._m2 = self._m2 + other._m2 + delta * delta * self._n * other._n / merged._n
        lows = [s._min for s in (self, other) if s._n]
        highs = [s._max for s in (self, other) if s._n]
        merged._min, merged._max = min(lows), max(highs)
        return merged
