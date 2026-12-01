import random

import pytest

from src.solution import apply_diff, diff_stats, line_diff


def test_identical_and_disjoint_inputs():
    assert line_diff(["x", "y"], ["x", "y"]) == ["  x", "  y"]
    assert line_diff(["x"], ["y"]) == ["- x", "+ y"]


def test_deletions_precede_insertions_at_same_point():
    assert line_diff(["a", "b", "c"], ["a", "x", "y", "c"]) == ["  a", "- b", "+ x", "+ y", "  c"]


def test_apply_diff_rejects_mismatch_unknown_prefix_and_leftover():
    with pytest.raises(ValueError):
        apply_diff(["a"], ["  b"])
    with pytest.raises(ValueError):
        apply_diff(["a"], ["? a"])
    with pytest.raises(ValueError):
        apply_diff(["a", "b"], ["  a"])


def test_common_subsequence_length_is_maximal():
    def lcs_len(a, b):
        table = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
        for i in range(len(a)):
            for j in range(len(b)):
                table[i + 1][j + 1] = table[i][j] + 1 if a[i] == b[j] else max(table[i][j + 1], table[i + 1][j])
        return table[len(a)][len(b)]

    rng = random.Random(4)
    for _ in range(50):
        old = [rng.choice("ab") for _ in range(rng.randint(0, 10))]
        new = [rng.choice("ab") for _ in range(rng.randint(0, 10))]
        assert diff_stats(old, new)[0] == lcs_len(old, new)


def test_duplicate_lines_are_matched_positionally():
    assert line_diff(["x", "x"], ["x"]) == ["  x", "- x"]
    assert line_diff(["x"], ["x", "x"]) == ["  x", "+ x"]


def test_malformed_short_entry_raises_value_error():
    with pytest.raises(ValueError):
        apply_diff([], ["+"])


def test_tie_between_two_single_line_subsequences_deletes_first():
    assert line_diff(["a", "b"], ["b", "a"]) == ["- a", "  b", "+ a"]
    assert apply_diff(["a", "b"], ["- a", "  b", "+ a"]) == ["b", "a"]
