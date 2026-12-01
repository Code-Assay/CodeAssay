import bisect
import math


def _check(start, end) -> None:
    for v in (start, end):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError("interval bounds must be numbers")
        if isinstance(v, float) and not math.isfinite(v):
            raise ValueError("interval bounds must be finite")
    if start > end:
        raise ValueError("start must not exceed end")


def _pair(item) -> tuple:
    if not isinstance(item, (tuple, list)) or len(item) != 2:
        raise TypeError("each interval must be a (start, end) pair")
    return item[0], item[1]


class IntervalIndex:
    """Closed intervals indexed for stabbing and overlap queries."""

    def __init__(self, intervals: list) -> None:
        self._intervals: list = []
        for item in intervals:
            start, end = _pair(item)
            _check(start, end)
            self._intervals.append((start, end))
        self._rebuild()

    def _rebuild(self) -> None:
        order = sorted(range(len(self._intervals)), key=lambda i: (self._intervals[i][0], i))
        self._starts = [self._intervals[i][0] for i in order]
        self._order = order
        self._prefix_max = []
        running = float("-inf")
        for i in order:
            running = max(running, self._intervals[i][1])
            self._prefix_max.append(running)

    def add(self, start, end) -> int:
        _check(start, end)
        self._intervals.append((start, end))
        self._rebuild()
        return len(self._intervals) - 1

    def _candidates(self, hi):
        """Indices (in sorted order) of intervals with start <= hi, scanned from
        the right and stopped once the prefix maximum of ends drops below lo."""
        return bisect.bisect_right(self._starts, hi)

    def overlapping(self, lo, hi) -> list:
        if lo > hi:
            raise ValueError("lo must not exceed hi")
        found = []
        pos = self._candidates(hi) - 1
        while pos >= 0 and self._prefix_max[pos] >= lo:
            i = self._order[pos]
            if self._intervals[i][1] >= lo:
                found.append(i)
            pos -= 1
        return sorted(found)

    def stab(self, point) -> list:
        return self.overlapping(point, point)

    def covered_length(self) -> float:
        total = 0.0
        current_start = current_end = None
        for pos in range(len(self._order)):
            start, end = self._intervals[self._order[pos]]
            if current_end is None or start > current_end:
                if current_end is not None:
                    total += current_end - current_start
                current_start, current_end = start, end
            else:
                current_end = max(current_end, end)
        if current_end is not None:
            total += current_end - current_start
        return float(total)
