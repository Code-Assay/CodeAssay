import bisect
import math


class EmpiricalDistribution:
    """Empirical CDF and interpolated quantiles over a fixed sample."""

    def __init__(self, samples: list) -> None:
        if not isinstance(samples, list) or not samples:
            raise ValueError("samples must be a non-empty list")
        for s in samples:
            if isinstance(s, bool) or not isinstance(s, (int, float)):
                raise TypeError("samples must be int or float")
            if isinstance(s, float) and math.isnan(s):
                raise ValueError("NaN sample")
        self._sorted = sorted(samples)
        self.n = len(samples)

    def cdf(self, x) -> float:
        return bisect.bisect_right(self._sorted, x) / self.n

    def sf(self, x) -> float:
        return 1 - self.cdf(x)

    def quantile(self, q) -> float:
        if isinstance(q, bool) or not isinstance(q, (int, float)) or not 0 <= q <= 1:
            raise ValueError("q must be in [0, 1]")
        p = (self.n - 1) * q
        lo = math.floor(p)
        if lo >= self.n - 1:
            return float(self._sorted[-1])
        frac = p - lo
        if frac == 0:
            return float(self._sorted[lo])
        return self._sorted[lo] + frac * (self._sorted[lo + 1] - self._sorted[lo])

    def iqr(self) -> float:
        return self.quantile(0.75) - self.quantile(0.25)

    def ecdf_points(self) -> list:
        points = []
        for i, value in enumerate(self._sorted):
            if i + 1 == self.n or self._sorted[i + 1] != value:
                points.append((value, (i + 1) / self.n))
        return points

    @property
    def min(self):
        return self._sorted[0]

    @property
    def max(self):
        return self._sorted[-1]

    @property
    def mean(self) -> float:
        return sum(self._sorted) / self.n
