import heapq
import math


class StreamingMedian:
    """Two-heap running median with per-heap lazy deletion."""

    def __init__(self) -> None:
        self._low: list = []       # max-heap via negation; the smaller half
        self._high: list = []      # min-heap; the larger half
        self._low_size = 0         # live elements in each heap
        self._high_size = 0
        self._dead_low: dict = {}  # value -> deferred removals still inside _low
        self._dead_high: dict = {}

    @staticmethod
    def _check(x) -> None:
        if isinstance(x, bool) or not isinstance(x, (int, float)) or (isinstance(x, float) and math.isnan(x)):
            raise ValueError("value must be a non-NaN number")

    @staticmethod
    def _prune(heap: list, dead: dict, sign: int) -> None:
        while heap and dead.get(sign * heap[0], 0):
            value = sign * heapq.heappop(heap)
            dead[value] -= 1
            if dead[value] == 0:
                del dead[value]

    def _rebalance(self) -> None:
        self._prune(self._low, self._dead_low, -1)
        self._prune(self._high, self._dead_high, 1)
        if self._low_size > self._high_size + 1:
            heapq.heappush(self._high, -heapq.heappop(self._low))
            self._low_size -= 1
            self._high_size += 1
        elif self._high_size > self._low_size:
            heapq.heappush(self._low, -heapq.heappop(self._high))
            self._high_size -= 1
            self._low_size += 1
        self._prune(self._low, self._dead_low, -1)
        self._prune(self._high, self._dead_high, 1)

    def add(self, x) -> None:
        self._check(x)
        self._prune(self._low, self._dead_low, -1)
        if not self._low or x <= -self._low[0]:
            heapq.heappush(self._low, -x)
            self._low_size += 1
        else:
            heapq.heappush(self._high, x)
            self._high_size += 1
        self._rebalance()

    def remove(self, x) -> None:
        self._check(x)
        if self._low.count(-x) - self._dead_low.get(x, 0) > 0:
            self._dead_low[x] = self._dead_low.get(x, 0) + 1
            self._low_size -= 1
        elif self._high.count(x) - self._dead_high.get(x, 0) > 0:
            self._dead_high[x] = self._dead_high.get(x, 0) + 1
            self._high_size -= 1
        else:
            raise KeyError(x)
        self._rebalance()

    @property
    def count(self) -> int:
        return self._low_size + self._high_size

    @property
    def median(self):
        if self.count == 0:
            raise ValueError("empty stream")
        self._prune(self._low, self._dead_low, -1)
        self._prune(self._high, self._dead_high, 1)
        if self._low_size > self._high_size:
            return -self._low[0]
        return (-self._low[0] + self._high[0]) / 2
