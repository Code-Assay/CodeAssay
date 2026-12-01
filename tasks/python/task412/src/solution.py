import bisect
import math


def _number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


class Interpolator:
    def __init__(self, points: list, extrapolate: bool = False):
        if not isinstance(points, list) or len(points) < 2:
            raise TypeError("points must be a list of at least two (x, y) pairs")
        for pair in points:
            if not isinstance(pair, tuple) or len(pair) != 2 or not all(_number(v) for v in pair):
                raise TypeError("each point must be an (x, y) pair of numbers")
        ordered = sorted(points, key=lambda p: p[0])
        self._xs = [float(p[0]) for p in ordered]
        self._ys = [float(p[1]) for p in ordered]
        if any(not math.isfinite(v) for v in self._xs + self._ys):
            raise ValueError("coordinates must be finite")
        for i in range(1, len(self._xs)):
            if self._xs[i] == self._xs[i - 1]:
                raise ValueError("x values must be distinct as floats")
        self.extrapolate = extrapolate

    @property
    def x_min(self) -> float:
        return self._xs[0]

    @property
    def x_max(self) -> float:
        return self._xs[-1]

    @staticmethod
    def _evaluate(keys: list, values: list, at: float, extrapolate: bool) -> float:
        if at < keys[0] or at > keys[-1]:
            if not extrapolate:
                raise ValueError(f"{at} is outside the table range")
            i = 1 if at < keys[0] else len(keys) - 1
        else:
            i = bisect.bisect_left(keys, at)
            if i < len(keys) and keys[i] == at:
                return values[i]
        x0, x1 = keys[i - 1], keys[i]
        y0, y1 = values[i - 1], values[i]
        return y0 + (y1 - y0) * (at - x0) / (x1 - x0)

    def __call__(self, x) -> float:
        if not _number(x):
            raise TypeError("x must be a number")
        if not math.isfinite(x):
            raise ValueError("x must be finite")
        return self._evaluate(self._xs, self._ys, float(x), self.extrapolate)

    def inverse(self, y) -> float:
        if not _number(y):
            raise TypeError("y must be a number")
        if not math.isfinite(y):
            raise ValueError("y must be finite")
        increasing = all(self._ys[i] < self._ys[i + 1] for i in range(len(self._ys) - 1))
        decreasing = all(self._ys[i] > self._ys[i + 1] for i in range(len(self._ys) - 1))
        if not (increasing or decreasing):
            raise ValueError("inverse needs strictly monotonic y values")
        keys, values = self._ys, self._xs
        if decreasing:
            keys, values = keys[::-1], values[::-1]
        return self._evaluate(keys, values, float(y), self.extrapolate)
