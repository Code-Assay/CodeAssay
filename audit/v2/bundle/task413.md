# task413: Grouped Percentiles

## Description

Implement grouped_percentiles(rows: list[dict], group: str, value: str, percentiles: list[float]) -> dict[str, dict[float, float]] and percentile(values: list[float], p: float) -> float. percentile sorts the values and returns the linear interpolation between order statistics at rank (n - 1) * p / 100, so percentile([1, 2, 3, 4], 50) == 2.5 and percentile([1, 2, 3, 4], 25) == 1.75; a rank that lands exactly on an order statistic returns that value itself, and the interpolation between two finite values must not overflow, so percentile([-1e308, 1e308], 0) == -1e308 and percentile([-1e308, 1e308], 50) == 0.0; infinite values are accepted and a NaN value raises ValueError; values must be a non-empty list of int or float (bool excluded; TypeError for a wrong type, ValueError when empty) and p must be a number in 0..100 inclusive (ValueError otherwise). grouped_percentiles groups the rows by the str found under the group key and collects the numbers found under the value key; a row missing either key raises KeyError, a group value that is not a str or a value that is not int or float (bool excluded) raises TypeError, and an empty rows list or an empty percentiles list raises ValueError. The result maps every group, in sorted order, to a dict that maps each requested percentile (as given, in the given order) to the interpolated value as float. Example: rows [{'g': 'a', 'v': 1}, {'g': 'a', 'v': 3}, {'g': 'b', 'v': 10}] with percentiles [0, 50, 100] give {'a': {0: 1.0, 50: 2.0, 100: 3.0}, 'b': {0: 10.0, 50: 10.0, 100: 10.0}}.

## Reference solution (src/solution.py)

```python
import math


def _number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def percentile(values: list, p: float) -> float:
    if not isinstance(values, list) or any(not _number(v) for v in values):
        raise TypeError("values must be a list of numbers")
    if not values:
        raise ValueError("values must not be empty")
    if any(math.isnan(v) for v in values):
        raise ValueError("values must not contain NaN")
    if not _number(p) or p < 0 or p > 100:
        raise ValueError("p must be a number in 0..100")
    data = sorted(values)
    rank = (len(data) - 1) * p / 100
    lower = math.floor(rank)
    upper = min(lower + 1, len(data) - 1)
    frac = rank - lower
    low, high = data[lower], data[upper]
    if frac == 0:
        return float(low)
    diff = high - low
    if math.isinf(diff) and math.isfinite(low) and math.isfinite(high):
        # the difference overflowed although both values are finite
        return float(low * (1 - frac) + high * frac)
    return float(low + diff * frac)


def grouped_percentiles(rows: list, group: str, value: str, percentiles: list) -> dict:
    if not isinstance(rows, list) or not isinstance(percentiles, list):
        raise TypeError("rows and percentiles must be lists")
    if not rows or not percentiles:
        raise ValueError("rows and percentiles must not be empty")
    buckets = {}
    for row in rows:
        key = row[group]
        val = row[value]
        if not isinstance(key, str):
            raise TypeError("group values must be str")
        if not _number(val):
            raise TypeError("values must be numbers")
        buckets.setdefault(key, []).append(val)
    for p in percentiles:
        if not _number(p) or p < 0 or p > 100:
            raise ValueError("percentiles must be numbers in 0..100")
    return {
        key: {p: percentile(buckets[key], p) for p in percentiles}
        for key in sorted(buckets)
    }
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import grouped_percentiles, percentile


def test_worked_examples():
    assert percentile([1, 2, 3, 4], 50) == 2.5
    assert percentile([1, 2, 3, 4], 25) == 1.75
    rows = [{"g": "a", "v": 1}, {"g": "a", "v": 3}, {"g": "b", "v": 10}]
    assert grouped_percentiles(rows, "g", "v", [0, 50, 100]) == {
        "a": {0: 1.0, 50: 2.0, 100: 3.0},
        "b": {0: 10.0, 50: 10.0, 100: 10.0},
    }


def test_percentile_endpoints_and_unsorted_input():
    values = [7, 1, 4]
    assert percentile(values, 0) == 1.0
    assert percentile(values, 100) == 7.0
    assert percentile(values, 50) == 4.0
    assert values == [7, 1, 4]
    assert isinstance(percentile([2], 50), float)


def test_percentile_interpolation_positions():
    values = [10, 20, 30, 40, 50]
    assert percentile(values, 10) == 14.0
    assert percentile(values, 90) == 46.0
    assert percentile(values, 62.5) == 35.0


def test_percentile_errors():
    with pytest.raises(ValueError):
        percentile([], 50)
    for bad in ([1, "2"], [True], "123", None):
        with pytest.raises(TypeError):
            percentile(bad, 50)
    for p in (-0.1, 100.1, "50", None, True):
        with pytest.raises(ValueError):
            percentile([1, 2], p)


def test_groups_sorted_and_percentile_order_kept():
    rows = [{"g": "z", "v": 1}, {"g": "a", "v": 2}, {"g": "m", "v": 3}]
    result = grouped_percentiles(rows, "g", "v", [100, 0])
    assert list(result) == ["a", "m", "z"]
    assert list(result["a"]) == [100, 0]


def test_group_with_many_values():
    rows = [{"k": "x", "n": n} for n in range(1, 11)] + [{"k": "y", "n": 100}]
    result = grouped_percentiles(rows, "k", "n", [25, 50, 75])
    assert result["x"] == {25: 3.25, 50: 5.5, 75: 7.75}
    assert result["y"] == {25: 100.0, 50: 100.0, 75: 100.0}


def test_missing_keys_raise_key_error():
    with pytest.raises(KeyError):
        grouped_percentiles([{"g": "a"}], "g", "v", [50])
    with pytest.raises(KeyError):
        grouped_percentiles([{"v": 1}], "g", "v", [50])


def test_type_errors_in_rows():
    with pytest.raises(TypeError):
        grouped_percentiles([{"g": 1, "v": 1}], "g", "v", [50])
    with pytest.raises(TypeError):
        grouped_percentiles([{"g": "a", "v": "1"}], "g", "v", [50])
    with pytest.raises(TypeError):
        grouped_percentiles([{"g": "a", "v": True}], "g", "v", [50])
    with pytest.raises(TypeError):
        grouped_percentiles("rows", "g", "v", [50])


def test_empty_inputs_and_bad_percentiles():
    with pytest.raises(ValueError):
        grouped_percentiles([], "g", "v", [50])
    with pytest.raises(ValueError):
        grouped_percentiles([{"g": "a", "v": 1}], "g", "v", [])
    with pytest.raises(ValueError):
        grouped_percentiles([{"g": "a", "v": 1}], "g", "v", [101])


def test_float_percentiles_and_float_values():
    rows = [{"g": "a", "v": 0.5}, {"g": "a", "v": 1.5}, {"g": "a", "v": 2.5}]
    result = grouped_percentiles(rows, "g", "v", [12.5, 50.0])
    assert result == {"a": {12.5: 0.75, 50.0: 1.5}}


def test_rows_must_be_a_list_and_percentiles_must_be_numbers():
    with pytest.raises(TypeError):
        grouped_percentiles(({"g": "a", "v": 1},), "g", "v", [50])
    with pytest.raises(ValueError):
        grouped_percentiles([{"g": "a", "v": 1}], "g", "v", ["50"])


def test_percentile_extremes_do_not_overflow_or_produce_nan():
    assert percentile([-1e308, 1e308], 0) == -1e308
    assert percentile([-1e308, 1e308], 100) == 1e308
    assert percentile([-1e308, 1e308], 50) == 0.0
    assert percentile([float("inf")], 50) == float("inf")
    assert percentile([1, float("inf")], 100) == float("inf")
    with pytest.raises(ValueError):
        percentile([1, float("nan")], 50)
```
