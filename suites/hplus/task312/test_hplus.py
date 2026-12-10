import pytest

from src.solution import format_table


def test_rule10_max_width_below_two_raises_value_error():
    """Rule 10: >= 2"""
    for bad in (1, 0, -3):
        with pytest.raises(ValueError):
            format_table([["abc", 5]], max_width=bad)


def test_rule11_bool_max_width_raises_value_error():
    """Rule 11: bool excluded, else ValueError"""
    with pytest.raises(ValueError):
        format_table([["abc"]], max_width=False)
    with pytest.raises(ValueError):
        format_table([["abc", 2.5]], max_width=True)


def test_rule16_bool_cells_are_left_aligned():
    """Rule 16: (bool excluded)"""
    assert format_table([[True, 1], [False, 2]]) == "True   1\nFalse  2"
    assert format_table([[False], ["yes/no"], [True]]) == "False\nyes/no\nTrue"
