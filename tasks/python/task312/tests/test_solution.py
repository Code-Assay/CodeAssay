import pytest

from src.solution import format_table


def test_worked_examples():
    assert format_table([["a", 1], ["bbb", 22]], ["k", "v"]) == "k    v\n---  --\na     1\nbbb  22"
    assert format_table([[1.5, None]], max_width=3) == "1.5"


def test_numbers_right_aligned_and_strings_left():
    assert format_table([["x", 5], ["yy", 123]]) == "x     5\nyy  123"


def test_unequal_rows_and_header_mismatch_raise():
    with pytest.raises(ValueError):
        format_table([[1, 2], [3]])
    with pytest.raises(ValueError):
        format_table([[1, 2]], ["only"])


def test_none_and_bool_rendering():
    assert format_table([[None, True], ["a", False]]) == "   True\na  False"


def test_empty_inputs():
    assert format_table([]) == ""
    assert format_table([], ["a", "bb"]) == "a  bb\n-  --"


def test_max_width_validation_and_truncation():
    with pytest.raises(ValueError):
        format_table([["a"]], max_width=1)
    with pytest.raises(ValueError):
        format_table([["a"]], max_width=True)
    assert format_table([["abcdef"]], max_width=4) == "abc…"
    assert format_table([["abcd"]], max_width=4) == "abcd"


def test_float_uses_repr_and_int_alignment():
    assert format_table([[1.0], [2.25], [10]]) == " 1.0\n2.25\n  10"


def test_header_widens_column_and_is_left_aligned():
    assert format_table([[7]], ["number"]) == "number\n------\n     7"


def test_trailing_spaces_removed():
    out = format_table([["a", "b"], ["ccc", None]])
    assert out == "a    b\nccc"
    assert all(not line.endswith(" ") for line in out.split("\n"))


def test_truncation_applies_to_headers_too():
    assert format_table([[1]], ["longheader"], max_width=5) == "long…\n-----\n    1"


def test_non_list_row_raises_value_error():
    with pytest.raises(ValueError):
        format_table([(1, 2)])


def test_mixed_column_types_align_per_cell():
    assert format_table([[1, "a"], ["x", 2]]) == "1  a\nx  2"


def test_max_width_two_non_int_max_width_and_empty_column():
    assert format_table([["abc"]], max_width=2) == "a…"
    with pytest.raises(ValueError):
        format_table([["abc"]], max_width=2.5)
    assert format_table([[None, 1], [None, 22]]) == "   1\n  22"


def test_non_list_first_row_raises_value_error():
    with pytest.raises(ValueError):
        format_table([1])
    with pytest.raises(ValueError):
        format_table(["ab", ["a", "b"]])
