# task409: Time-Weighted Average

## Description

Implement time_weighted_average(samples: list[tuple[float, float]], start: float, end: float) -> float and integrate(samples: list[tuple[float, float]], start: float, end: float) -> float. samples is a list of (timestamp, value) pairs describing a step function: each value holds from its timestamp until the next sample's timestamp, and the last value holds forever. Timestamps must be strictly increasing (ValueError otherwise; a non-list samples or a pair whose entries are not int or float raises TypeError, bool excluded). Timestamps, start, and end must be finite; NaN or infinity raises ValueError. integrate returns the integral of the step function over [start, end]; the value at start is that of the last sample at or before start, and ValueError is raised when no sample is at or before start, or when end <= start. time_weighted_average returns integrate(samples, start, end) / (end - start). Both return float. Example: with samples [(0, 1.0), (10, 3.0), (20, 2.0)], integrate(samples, 0, 30) == 10 + 30 + 20 == 60.0, time_weighted_average(samples, 0, 30) == 2.0, and time_weighted_average(samples, 5, 15) == (5 * 1.0 + 5 * 3.0) / 10 == 2.0.

## Reference solution (src/solution.py)

```python
import math


def _number(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _check(samples, start, end) -> None:
    if not isinstance(samples, list):
        raise TypeError("samples must be a list")
    for pair in samples:
        if not isinstance(pair, tuple) or len(pair) != 2 or not all(_number(x) for x in pair):
            raise TypeError("each sample must be a (timestamp, value) pair of numbers")
    if not _number(start) or not _number(end):
        raise TypeError("start and end must be numbers")
    if any(not math.isfinite(ts) for ts, _ in samples) or not math.isfinite(start) or not math.isfinite(end):
        raise ValueError("timestamps, start and end must be finite")
    for i in range(1, len(samples)):
        if samples[i][0] <= samples[i - 1][0]:
            raise ValueError("timestamps must be strictly increasing")
    if end <= start:
        raise ValueError("end must be greater than start")
    if not samples or samples[0][0] > start:
        raise ValueError("no sample at or before start")


def integrate(samples: list, start: float, end: float) -> float:
    _check(samples, start, end)
    total = 0.0
    current = None
    for index, (ts, value) in enumerate(samples):
        if ts <= start:
            current = value
            continue
        segment_start = max(start, samples[index - 1][0])
        segment_end = min(end, ts)
        if segment_end > segment_start:
            total += (segment_end - segment_start) * current
        current = value
        if ts >= end:
            return float(total)
    last_ts = samples[-1][0]
    total += (end - max(start, last_ts)) * current
    return float(total)


def time_weighted_average(samples: list, start: float, end: float) -> float:
    return integrate(samples, start, end) / (end - start)
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import integrate, time_weighted_average

SAMPLES = [(0, 1.0), (10, 3.0), (20, 2.0)]


def test_worked_examples():
    assert integrate(SAMPLES, 0, 30) == 60.0
    assert time_weighted_average(SAMPLES, 0, 30) == 2.0
    assert time_weighted_average(SAMPLES, 5, 15) == 2.0


def test_window_inside_one_step():
    assert integrate(SAMPLES, 12, 18) == 18.0
    assert time_weighted_average(SAMPLES, 12, 18) == 3.0
    assert time_weighted_average(SAMPLES, 25, 100) == 2.0


def test_window_starting_exactly_at_a_sample():
    assert time_weighted_average(SAMPLES, 10, 20) == 3.0
    assert time_weighted_average(SAMPLES, 20, 21) == 2.0
    assert integrate(SAMPLES, 10, 30) == 50.0


def test_window_ending_exactly_at_a_sample():
    assert integrate(SAMPLES, 0, 10) == 10.0
    assert integrate(SAMPLES, 0, 20) == 40.0


def test_single_sample_and_return_type():
    result = time_weighted_average([(0, 4)], 3, 7)
    assert result == 4.0 and isinstance(result, float)
    assert isinstance(integrate([(0, 4)], 0, 1), float)


def test_errors_on_window_and_coverage():
    with pytest.raises(ValueError):
        integrate(SAMPLES, 5, 5)
    with pytest.raises(ValueError):
        integrate(SAMPLES, 6, 5)
    with pytest.raises(ValueError):
        integrate(SAMPLES, -1, 5)
    with pytest.raises(ValueError):
        integrate([], 0, 5)


def test_unsorted_or_duplicate_timestamps():
    with pytest.raises(ValueError):
        integrate([(0, 1), (10, 2), (10, 3)], 0, 20)
    with pytest.raises(ValueError):
        integrate([(5, 1), (0, 2)], 0, 20)


def test_type_errors():
    for bad in ("x", [(0, "1")], [(True, 1)], [(0, 1, 2)], [[0, 1]]):
        with pytest.raises(TypeError):
            integrate(bad, 0, 1)
    with pytest.raises(TypeError):
        integrate(SAMPLES, "0", 1)


def test_negative_values_and_fractional_times():
    samples = [(0.0, -2.0), (0.5, 4.0)]
    assert integrate(samples, 0, 1) == pytest.approx(-1.0 + 2.0)
    assert time_weighted_average(samples, 0.25, 0.75) == pytest.approx(1.0)


def test_many_steps_hand_computed():
    samples = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]
    assert integrate(samples, 0.5, 3.5) == pytest.approx(0.5 * 1 + 2 + 3 + 0.5 * 4)
    assert time_weighted_average(samples, 0, 5) == 3.0


def test_two_unsorted_samples_are_rejected_even_when_start_matches_the_first():
    with pytest.raises(ValueError):
        integrate([(5, 1), (0, 2)], 5, 10)


def test_non_finite_timestamps_and_window_are_rejected():
    nan, inf = float("nan"), float("inf")
    with pytest.raises(ValueError):
        integrate([(nan, 1.0), (1, 2.0)], 0, 10)
    with pytest.raises(ValueError):
        integrate([(0, 1.0), (nan, 2.0), (5, 3.0)], 0, 10)
    with pytest.raises(ValueError):
        integrate([(0, 1.0)], nan, 10)
    with pytest.raises(ValueError):
        time_weighted_average([(0, 1.0)], 0, inf)
```
