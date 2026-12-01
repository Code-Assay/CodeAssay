import pytest

from src.solution import format_table


def test_numbers_right_aligned_and_strings_left():
    assert format_table([["x", 5], ["yy", 123]]) == "x     5\nyy  123"


def test_none_and_bool_rendering():
    assert format_table([[None, True], ["a", False]]) == "   True\na  False"


def test_max_width_validation_and_truncation():
    with pytest.raises(ValueError):
        format_table([["a"]], max_width=1)
    with pytest.raises(ValueError):
        format_table([["a"]], max_width=True)
    assert format_table([["abcdef"]], max_width=4) == "abc…"
    assert format_table([["abcd"]], max_width=4) == "abcd"


def test_header_widens_column_and_is_left_aligned():
    assert format_table([[7]], ["number"]) == "number\n------\n     7"


def test_truncation_applies_to_headers_too():
    assert format_table([[1]], ["longheader"], max_width=5) == "long…\n-----\n    1"


def test_mixed_column_types_align_per_cell():
    assert format_table([[1, "a"], ["x", 2]]) == "1  a\nx  2"


def test_non_list_first_row_raises_value_error():
    with pytest.raises(ValueError):
        format_table([1])
    with pytest.raises(ValueError):
        format_table(["ab", ["a", "b"]])
