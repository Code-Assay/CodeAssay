import pytest

from src.solution import apply_diff, line_diff


def test_rule04_common_subsequence_is_longest():
    """Rule 4: line_diff computes a longest common subsequence of the two line lists"""
    # both old lines are common, so the diff has three entries and removes nothing
    diff = line_diff(["a", "b"], ["c", "a", "b"])
    assert len(diff) == 3
    assert [e for e in diff if e.startswith("+ ")] == ["+ c"]
    assert not [e for e in diff if e.startswith("- ")]
    diff = line_diff(["r", "s", "t"], ["q", "r", "x", "s", "t"])
    assert len(diff) == 5
    assert [e for e in diff if e.startswith("+ ")] == ["+ q", "+ x"]
    assert not [e for e in diff if e.startswith("- ")]


def test_rule09_deletions_come_before_insertions_at_one_point():
    """Rule 9: where a deletion and an insertion fall at the same point every '- ' line comes before the '+ ' lines"""
    assert line_diff(["p", "q"], ["r", "s", "t"]) == ["- p", "- q", "+ r", "+ s", "+ t"]
    diff = line_diff(["m", "n"], ["m", "z"])
    assert diff[1:] == ["- n", "+ z"]
    diff = line_diff(["h", "i", "j"], ["h", "w", "j"])
    assert diff[1:3] == ["- i", "+ w"]


def test_rule12_tie_emits_the_old_line_first():
    """Rule 12: otherwise the next old line is emitted as '- ' when skipping it keeps a common subsequence at least as long as skipping the next new line would, and the next new line is emitted as '+ ' only when skipping it is strictly better"""
    # every single line is a longest common subsequence here; the rule keeps "n"
    diff = line_diff(["k", "m", "n"], ["n", "m", "k"])
    assert [e for e in diff if e.startswith("- ")] == ["- k", "- m"]
    assert [e for e in diff if e.startswith("+ ")] == ["+ m", "+ k"]
    # "u" and "v" are both longest common subsequences; the rule keeps "v"
    diff = line_diff(["u", "v"], ["v", "w", "u"])
    assert [e for e in diff if e.startswith("- ")] == ["- u"]
    assert [e for e in diff if e.startswith("+ ")] == ["+ w", "+ u"]


def test_rule15_common_line_entry_that_differs_from_old_line():
    """Rule 15: raises ValueError when a ' ' [...] entry does not match the next old line"""
    # the diff of a list with itself holds one entry for a common line per line
    with pytest.raises(ValueError):
        apply_diff(["other"], line_diff(["same"], ["same"]))
    with pytest.raises(ValueError):
        apply_diff(["one", "two"], line_diff(["one", "three"], ["one", "three"]))


def test_rule16_deletion_entry_that_differs_from_old_line():
    """Rule 16: or '- ' entry does not match the next old line"""
    with pytest.raises(ValueError):
        apply_diff(["a"], ["- b"])
    with pytest.raises(ValueError):
        apply_diff(["p", "q"], ["- p", "- x"])


def test_rule17_entry_with_unknown_prefix():
    """Rule 17: when an entry has an unknown prefix"""
    with pytest.raises(ValueError):
        apply_diff([], ["* a"])
    with pytest.raises(ValueError):
        apply_diff(["a"], ["- a", "> b"])


def test_rule18_old_lines_left_over():
    """Rule 18: or when old lines remain unconsumed"""
    with pytest.raises(ValueError):
        apply_diff(["a", "b", "c"], ["- a"])
    with pytest.raises(ValueError):
        apply_diff(["x"], [])
    with pytest.raises(ValueError):
        apply_diff(["p", "q"], ["+ z", "- p"])
