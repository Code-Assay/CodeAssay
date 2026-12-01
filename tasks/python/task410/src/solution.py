import math
from collections import deque


class RollingStats:
    def __init__(self, window: int):
        if isinstance(window, bool) or not isinstance(window, int) or window < 1:
            raise ValueError("window must be an int >= 1")
        self.window = window
        self._values = deque()
        self._min = deque()  # (index, value) increasing values
        self._max = deque()  # (index, value) decreasing values
        self._sum = 0.0
        self._sum_sq = 0.0
        self._pushed = 0

    def push(self, x) -> None:
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise TypeError("x must be a number")
        if not math.isfinite(x):
            raise ValueError("x must be finite")
        index = self._pushed
        self._pushed += 1
        self._values.append(x)
        self._sum += x
        self._sum_sq += x * x
        if len(self._values) > self.window:
            old = self._values.popleft()
            self._sum -= old
            self._sum_sq -= old * old
        oldest = index - self.window
        while self._min and self._min[-1][1] >= x:
            self._min.pop()
        self._min.append((index, x))
        while self._max and self._max[-1][1] <= x:
            self._max.pop()
        self._max.append((index, x))
        while self._min[0][0] <= oldest:
            self._min.popleft()
        while self._max[0][0] <= oldest:
            self._max.popleft()

    def _require(self) -> None:
        if not self._values:
            raise ValueError("no values held")

    @property
    def count(self) -> int:
        return len(self._values)

    @property
    def mean(self) -> float:
        self._require()
        return self._sum / len(self._values)

    @property
    def min(self):
        self._require()
        return self._min[0][1]

    @property
    def max(self):
        self._require()
        return self._max[0][1]

    @property
    def std(self) -> float:
        self._require()
        n = len(self._values)
        mean = self._sum / n
        variance = self._sum_sq / n - mean * mean
        return math.sqrt(max(variance, 0.0))

    def values(self) -> list:
        return list(self._values)
