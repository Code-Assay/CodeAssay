import random

import pytest

from src.solution import apply_diff, diff_stats, line_diff


def test_worked_example():
    diff = line_diff(["a", "b", "c"], ["a", "c", "d"])
    assert diff == ["  a", "- b", "  c", "+ d"]
    assert diff_stats(["a", "b", "c"], ["a", "c", "d"]) == (2, 1, 1)
    assert apply_diff(["a", "b", "c"], diff) == ["a", "c", "d"]


def test_non_list_or_non_str_raise_type_error():
    with pytest.raises(TypeError):
        line_diff("abc", ["a"])
    with pytest.raises(TypeError):
        line_diff(["a"], [1])


def test_empty_inputs():
    assert line_diff([], []) == []
    assert line_diff([], ["n"]) == ["+ n"]
    assert line_diff(["o"], []) == ["- o"]
    assert apply_diff([], ["+ n"]) == ["n"]


def test_apply_diff_round_trip_on_random_inputs():
    rng = random.Random(3)
    for _ in range(100):
        old = [rng.choice("abcd") for _ in range(rng.randint(0, 12))]
        new = [rng.choice("abcd") for _ in range(rng.randint(0, 12))]
        diff = line_diff(old, new)
        assert apply_diff(old, diff) == new
        unchanged, removed, added = diff_stats(old, new)
        assert unchanged + removed == len(old) and unchanged + added == len(new)


def test_tie_break_prefers_earliest_old_lines():
    assert line_diff(["a", "b", "a"], ["a"]) == ["  a", "- b", "- a"]
    assert line_diff(["b", "a", "b"], ["b"]) == ["  b", "- a", "- b"]


def test_lines_may_contain_leading_spaces_and_be_empty():
    diff = line_diff(["  indented", ""], ["  indented", "", "tail"])
    assert diff == ["    indented", "  ", "+ tail"]
    assert apply_diff(["  indented", ""], diff) == ["  indented", "", "tail"]


def test_apply_diff_rejects_context_entry_past_end_of_old():
    with pytest.raises(ValueError):
        apply_diff(["a"], ["  a", "- b"])
    with pytest.raises(ValueError):
        apply_diff([], ["  a"])


def test_apply_diff_requires_a_list_of_str():
    with pytest.raises(TypeError):
        apply_diff(["a"], "  a")
    with pytest.raises(TypeError):
        apply_diff(["a"], ["  a", 3])
