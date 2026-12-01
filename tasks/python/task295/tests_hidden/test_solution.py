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


def test_empty_and_single():
    assert lis([]) == []
    assert lis_length([]) == 0
    assert longest_non_decreasing([]) == 0
    assert lis([7]) == [7]


def test_duplicates_count_only_once_in_strict_mode():
    assert lis([3, 3, 3]) == [3]
    assert lis_length([1, 2, 2, 3]) == 3
    assert longest_non_decreasing([1, 2, 2, 3]) == 4


def test_reconstruction_ends_at_latest_element_of_last_pile():
    assert lis([1, 5, 2, 6, 3]) == [1, 2, 3]
    assert lis([0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15]) == [0, 2, 6, 9, 11, 15]


def test_negative_and_float_values():
    assert lis([-3, -1, -2, 0.5, 0.4]) == [-3, -2, 0.4]
    assert lis_length([-3, -1, -2, 0.5, 0.4]) == 3


def test_strings_are_comparable_values():
    assert lis(["b", "a", "c", "b", "d"]) == ["a", "b", "d"]
