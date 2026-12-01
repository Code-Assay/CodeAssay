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


def test_already_sorted_and_reversed():
    assert lis([1, 2, 3, 4]) == [1, 2, 3, 4]
    assert lis([4, 3, 2, 1]) == [1]
    assert lis_length([4, 3, 2, 1]) == 1


def test_returned_subsequence_is_valid_and_strictly_increasing():
    rng = random.Random(2)
    for _ in range(50):
        v = [rng.randint(0, 30) for _ in range(40)]
        s = lis(v)
        assert len(s) == lis_length(v) == brute_lis_length(v)
        assert all(a < b for a, b in zip(s, s[1:]))
        it = iter(v)
        assert all(any(x == item for x in it) for item in s)


def test_bool_values_raise_type_error():
    with pytest.raises(TypeError):
        lis([1, True, 2])
    with pytest.raises(TypeError):
        longest_non_decreasing([True])


def test_incomparable_values_raise_type_error():
    with pytest.raises(TypeError):
        lis_length([1, "a"])


def test_large_input_is_fast():
    rng = random.Random(9)
    v = [rng.random() for _ in range(20_000)]
    start = time.perf_counter()
    length = lis_length(v)
    seq = lis(v)
    assert time.perf_counter() - start < 2.0
    assert len(seq) == length
    assert all(a < b for a, b in zip(seq, seq[1:]))
