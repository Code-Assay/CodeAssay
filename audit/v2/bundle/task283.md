# task283: Ranking with Tie Methods

## Description

Implement rank(values: list[float], method: str = 'average', descending: bool = False) -> list[float] that returns the rank of every value in input order. Ranks start at 1 for the smallest value, or for the largest value when descending is True. Ties are resolved by method: 'average' gives each tied value the mean of the positions the tied group occupies (a float); 'min' gives the lowest position of the group; 'max' gives the highest; 'dense' gives tied values the same rank and the next distinct value the next integer, so no positions are skipped; 'ordinal' gives every value a distinct integer rank, breaking ties by input order (earlier input gets the lower rank). The returned numbers are floats for 'average' and ints for the other methods. An empty list returns []. A NaN value raises ValueError; a value that is not an int or float (bool included) raises TypeError; an unknown method raises ValueError. Example: rank([10, 20, 20, 30]) == [1.0, 2.5, 2.5, 4.0]; rank([10, 20, 20, 30], 'dense') == [1, 2, 2, 3]; rank([10, 20, 20, 30], 'min', descending=True) == [4, 2, 2, 1]; rank([10, 20, 20, 30], 'ordinal') == [1, 2, 3, 4].

## Reference solution (src/solution.py)

```python
import math

METHODS = ("average", "min", "max", "dense", "ordinal")


def rank(values: list, method: str = "average", descending: bool = False) -> list:
    if method not in METHODS:
        raise ValueError(f"unknown method: {method!r}")
    for v in values:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError("values must be int or float")
        if isinstance(v, float) and math.isnan(v):
            raise ValueError("NaN is not rankable")
    n = len(values)
    order = sorted(range(n), key=lambda i: (-values[i] if descending else values[i], i))
    ranks: list = [0] * n
    position = 0
    dense = 0
    while position < n:
        end = position
        while end + 1 < n and values[order[end + 1]] == values[order[position]]:
            end += 1
        dense += 1
        for offset, idx in enumerate(order[position:end + 1]):
            if method == "average":
                ranks[idx] = (position + 1 + end + 1) / 2
            elif method == "min":
                ranks[idx] = position + 1
            elif method == "max":
                ranks[idx] = end + 1
            elif method == "dense":
                ranks[idx] = dense
            else:
                ranks[idx] = position + 1 + offset
        position = end + 1
    return ranks
```

## Full test suite (tests/test_solution.py)

```python
import math

import pytest

from src.solution import rank

V = [10, 20, 20, 30]


def test_worked_examples():
    assert rank(V) == [1.0, 2.5, 2.5, 4.0]
    assert rank(V, "dense") == [1, 2, 2, 3]
    assert rank(V, "min", descending=True) == [4, 2, 2, 1]
    assert rank(V, "ordinal") == [1, 2, 3, 4]


def test_no_ties_all_methods_agree():
    for method in ("average", "min", "max", "dense", "ordinal"):
        assert [int(r) for r in rank([3, 1, 2], method)] == [3, 1, 2]


def test_unknown_method_raises_value_error():
    with pytest.raises(ValueError):
        rank(V, "median")


def test_max_method_and_average_returns_floats():
    assert rank(V, "max") == [1, 3, 3, 4]
    assert all(isinstance(r, float) for r in rank(V))
    assert all(isinstance(r, int) for r in rank(V, "min"))


def test_empty_and_single_value():
    assert rank([]) == []
    assert rank([7.5]) == [1.0]
    assert rank([7.5], "dense") == [1]


def test_nan_raises_value_error():
    with pytest.raises(ValueError):
        rank([1.0, math.nan])


def test_all_values_tied():
    assert rank([5, 5, 5]) == [2.0, 2.0, 2.0]
    assert rank([5, 5, 5], "min") == [1, 1, 1]
    assert rank([5, 5, 5], "max") == [3, 3, 3]
    assert rank([5, 5, 5], "dense") == [1, 1, 1]
    assert rank([5, 5, 5], "ordinal") == [1, 2, 3]


def test_bool_and_str_values_raise_type_error():
    with pytest.raises(TypeError):
        rank([1, True])
    with pytest.raises(TypeError):
        rank(["1", 2])


def test_descending_with_ordinal_breaks_ties_by_input_order():
    assert rank([20, 30, 20], "ordinal", descending=True) == [2, 1, 3]
    assert rank([20, 30, 20], "average", descending=True) == [2.5, 1.0, 2.5]


def test_dense_skips_no_positions_with_multiple_groups():
    assert rank([1, 1, 2, 2, 2, 3], "dense") == [1, 1, 2, 2, 2, 3]
    assert rank([1, 1, 2, 2, 2, 3], "min") == [1, 1, 3, 3, 3, 6]
    assert rank([1, 1, 2, 2, 2, 3], "max") == [2, 2, 5, 5, 5, 6]


def test_mixed_int_and_float_compare_numerically():
    assert rank([1, 1.0, 2]) == [1.5, 1.5, 3.0]


def test_negative_and_large_values():
    assert rank([-5, 1e9, -5, 0], "min") == [1, 4, 1, 3]
```
