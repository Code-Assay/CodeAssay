# task412: Simple Linear Interpolation Table

## Description

Implement class Interpolator(points: list[tuple[float, float]], extrapolate: bool = False). points must hold at least two (x, y) pairs of int or float (bool excluded; TypeError for a wrong shape or type); the pairs are sorted by x on construction and a repeated x raises ValueError. Coordinates are stored as float, so two x values that are equal after conversion to float (like 2**53 and 2**53 + 1) also count as repeated. Coordinates and the arguments of __call__ and inverse must be finite; NaN or infinity raises ValueError. __call__(x: float) -> float returns y at x by linear interpolation on the segment containing x; a knot returns its own y exactly. When x lies outside [x_min, x_max]: with extrapolate False, ValueError; with extrapolate True, the first or last segment is extended. inverse(y: float) -> float returns the x at which the table takes the value y, using the same linear rule with the roles of x and y swapped; it requires the y values to be strictly monotonic (increasing or decreasing) over the whole table and raises ValueError otherwise, and it applies the same extrapolate rule for y outside the y range. The properties x_min and x_max give the end knots. A non-number argument to __call__ or inverse raises TypeError. Example: f = Interpolator([(0, 0), (10, 100), (20, 0)]); f(5) == 50.0, f(10) == 100.0, f(15) == 50.0, f(25) raises ValueError, Interpolator([(0, 0), (10, 100), (20, 0)], extrapolate=True)(25) == -50.0, and Interpolator([(0, 0), (10, 100)]).inverse(25) == 2.5.

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import Interpolator


def test_worked_examples():
    f = Interpolator([(0, 0), (10, 100), (20, 0)])
    assert f(5) == 50.0 and f(10) == 100.0 and f(15) == 50.0
    with pytest.raises(ValueError):
        f(25)
    assert Interpolator([(0, 0), (10, 100), (20, 0)], extrapolate=True)(25) == -50.0
    assert Interpolator([(0, 0), (10, 100)]).inverse(25) == 2.5


def test_knots_exact_and_unsorted_input():
    f = Interpolator([(20, 5), (0, 1), (10, 3)])
    assert f(0) == 1.0 and f(10) == 3.0 and f(20) == 5.0
    assert f.x_min == 0.0 and f.x_max == 20.0
    assert isinstance(f(0), float)


def test_construction_errors():
    with pytest.raises(ValueError):
        Interpolator([(0, 0), (0, 1)])
    with pytest.raises(ValueError):
        Interpolator([(0, 0), (5, 1), (0, 2)])
    for bad in ([(0, 0)], [], [(0, 0), (1, "1")], [(0, 0), [1, 1]], [(0, 0), (True, 1)], "ab"):
        with pytest.raises(TypeError):
            Interpolator(bad)


def test_argument_type_errors():
    f = Interpolator([(0, 0), (1, 1)])
    for bad in ("1", None, True):
        with pytest.raises(TypeError):
            f(bad)
        with pytest.raises(TypeError):
            f.inverse(bad)


def test_extrapolation_on_both_ends():
    f = Interpolator([(0, 0), (1, 2), (3, 2)], extrapolate=True)
    assert f(-1) == -2.0
    assert f(10) == 2.0
    g = Interpolator([(0, 0), (1, 2), (3, 2)])
    with pytest.raises(ValueError):
        g(-0.001)
    with pytest.raises(ValueError):
        g(3.001)


def test_inverse_increasing_and_decreasing():
    inc = Interpolator([(0, 0), (2, 10), (4, 12)])
    assert inc.inverse(5) == 1.0
    assert inc.inverse(11) == 3.0
    assert inc.inverse(12) == 4.0
    dec = Interpolator([(0, 10), (1, 5), (3, 1)])
    assert dec.inverse(7.5) == 0.5
    assert dec.inverse(3) == 2.0
    assert dec.inverse(10) == 0.0


def test_inverse_requires_strict_monotonic_y():
    for points in ([(0, 0), (1, 1), (2, 0)], [(0, 1), (1, 1)], [(0, 3), (1, 1), (2, 1)]):
        with pytest.raises(ValueError):
            Interpolator(points).inverse(0.5)


def test_inverse_range_and_extrapolation():
    f = Interpolator([(0, 0), (10, 100)])
    with pytest.raises(ValueError):
        f.inverse(101)
    with pytest.raises(ValueError):
        f.inverse(-1)
    g = Interpolator([(0, 0), (10, 100)], extrapolate=True)
    assert g.inverse(150) == 15.0
    assert g.inverse(-50) == -5.0
    h = Interpolator([(0, 100), (10, 0)], extrapolate=True)
    assert h.inverse(110) == -1.0


def test_fractional_and_negative_coordinates():
    f = Interpolator([(-1.5, -3), (0.5, 1), (2.5, 0)])
    assert f(-0.5) == pytest.approx(-1.0)
    assert f(1.5) == pytest.approx(0.5)
    assert f(0.5) == 1.0


def test_two_point_table_is_a_line():
    f = Interpolator([(1, 2), (3, 8)])
    for x in (1, 1.5, 2, 2.75, 3):
        assert f(x) == pytest.approx(2 + 3 * (x - 1))
        assert f.inverse(f(x)) == pytest.approx(x)


def test_duplicate_detection_compares_x_values_only():
    with pytest.raises(ValueError):
        Interpolator([(1, 5), (1, 6)])
    f = Interpolator([(0, 3), (3, 4)])
    assert f(1.5) == 3.5


def test_inverse_rejects_flat_segments_inside_the_range():
    with pytest.raises(ValueError):
        Interpolator([(0, 0), (1, 1), (2, 1)]).inverse(0.5)
    with pytest.raises(ValueError):
        Interpolator([(0, 1), (1, 1), (2, 0)]).inverse(0.5)


def test_x_values_that_collapse_as_floats_are_rejected():
    with pytest.raises(ValueError):
        Interpolator([(2 ** 53, 0), (2 ** 53 + 1, 10)])
    f = Interpolator([(2 ** 53, 0), (2 ** 53 + 2, 10)])
    assert f(2 ** 53 + 2) == 10.0


def test_non_finite_coordinates_and_arguments_are_rejected():
    nan, inf = float("nan"), float("inf")
    for points in ([(0, 0), (nan, 1)], [(0, 0), (1, inf)]):
        with pytest.raises(ValueError):
            Interpolator(points)
    f = Interpolator([(0, 0), (10, 100)], extrapolate=True)
    for bad in (nan, inf, -inf):
        with pytest.raises(ValueError):
            f(bad)
        with pytest.raises(ValueError):
            f.inverse(bad)
```
