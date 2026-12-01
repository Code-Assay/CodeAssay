# task295: Longest Increasing Subsequence

## Description

Implement lis_length(values: list) -> int, lis(values: list) -> list, and longest_non_decreasing(values: list) -> int. lis returns one longest strictly increasing subsequence of values, as a list of the values in order; lis_length returns its length; longest_non_decreasing returns the length of the longest subsequence whose neighbors satisfy <=. All three use patience sorting with bisect (O(n log n)); a test runs 20,000 elements within 2 seconds. When several strictly increasing subsequences have the maximum length, lis returns the one obtained by the standard reconstruction that records, for each element, the index of the tail of the pile to its left at the time the element was placed, and then walks back from the last pile's final element; this is the subsequence ending at the latest-placed element of the last pile. An empty list returns 0 and []. Values must be mutually comparable; a TypeError from a comparison propagates. Values that are bool are rejected with TypeError. Example: lis([10, 9, 2, 5, 3, 7, 101, 18]) == [2, 3, 7, 18], lis_length of that list is 4, and longest_non_decreasing([2, 2, 2, 1]) == 3.

## Reference solution (src/solution.py)

```python
import bisect


def _check(values) -> None:
    for v in values:
        if isinstance(v, bool):
            raise TypeError("bool values are not allowed")


def _piles(values, strict: bool):
    """Return (tails_index, predecessor) for patience sorting."""
    tails = []          # value at the top of each pile
    tails_idx = []      # index in values of that top element
    prev = [-1] * len(values)
    for i, v in enumerate(values):
        pos = bisect.bisect_left(tails, v) if strict else bisect.bisect_right(tails, v)
        if pos == len(tails):
            tails.append(v)
            tails_idx.append(i)
        else:
            tails[pos] = v
            tails_idx[pos] = i
        prev[i] = tails_idx[pos - 1] if pos > 0 else -1
    return tails_idx, prev


def lis(values: list) -> list:
    _check(values)
    if not values:
        return []
    tails_idx, prev = _piles(values, strict=True)
    out = []
    i = tails_idx[-1]
    while i != -1:
        out.append(values[i])
        i = prev[i]
    out.reverse()
    return out


def lis_length(values: list) -> int:
    _check(values)
    return len(_piles(values, strict=True)[0])


def longest_non_decreasing(values: list) -> int:
    _check(values)
    return len(_piles(values, strict=False)[0])
```

## Full test suite (tests/test_solution.py)

```python
import random
import time

import pytest

from src.solution import lis, lis_length, longest_non_decreasing


def brute_lis_length(values):
    best = [1] * len(values)
    for i in range(len(values)):
        for j in range(i):
            if values[j] < values[i]:
                best[i] = max(best[i], best[j] + 1)
    return max(best, default=0)


def test_worked_example():
    v = [10, 9, 2, 5, 3, 7, 101, 18]
    assert lis(v) == [2, 3, 7, 18]
    assert lis_length(v) == 4
    assert longest_non_decreasing([2, 2, 2, 1]) == 3


def test_already_sorted_and_reversed():
    assert lis([1, 2, 3, 4]) == [1, 2, 3, 4]
    assert lis([4, 3, 2, 1]) == [1]
    assert lis_length([4, 3, 2, 1]) == 1


def test_empty_and_single():
    assert lis([]) == []
    assert lis_length([]) == 0
    assert longest_non_decreasing([]) == 0
    assert lis([7]) == [7]


def test_returned_subsequence_is_valid_and_strictly_increasing():
    rng = random.Random(2)
    for _ in range(50):
        v = [rng.randint(0, 30) for _ in range(40)]
        s = lis(v)
        assert len(s) == lis_length(v) == brute_lis_length(v)
        assert all(a < b for a, b in zip(s, s[1:]))
        it = iter(v)
        assert all(any(x == item for x in it) for item in s)


def test_duplicates_count_only_once_in_strict_mode():
    assert lis([3, 3, 3]) == [3]
    assert lis_length([1, 2, 2, 3]) == 3
    assert longest_non_decreasing([1, 2, 2, 3]) == 4


def test_bool_values_raise_type_error():
    with pytest.raises(TypeError):
        lis([1, True, 2])
    with pytest.raises(TypeError):
        longest_non_decreasing([True])


def test_reconstruction_ends_at_latest_element_of_last_pile():
    assert lis([1, 5, 2, 6, 3]) == [1, 2, 3]
    assert lis([0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15]) == [0, 2, 6, 9, 11, 15]


def test_incomparable_values_raise_type_error():
    with pytest.raises(TypeError):
        lis_length([1, "a"])


def test_negative_and_float_values():
    assert lis([-3, -1, -2, 0.5, 0.4]) == [-3, -2, 0.4]
    assert lis_length([-3, -1, -2, 0.5, 0.4]) == 3


def test_large_input_is_fast():
    rng = random.Random(9)
    v = [rng.random() for _ in range(20_000)]
    start = time.perf_counter()
    length = lis_length(v)
    seq = lis(v)
    assert time.perf_counter() - start < 2.0
    assert len(seq) == length
    assert all(a < b for a, b in zip(seq, seq[1:]))


def test_strings_are_comparable_values():
    assert lis(["b", "a", "c", "b", "d"]) == ["a", "b", "d"]
```
