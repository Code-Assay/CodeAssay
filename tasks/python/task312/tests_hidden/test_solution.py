import pytest

from src.solution import format_table


def test_worked_examples():
    assert format_table([["a", 1], ["bbb", 22]], ["k", "v"]) == "k    v\n---  --\na     1\nbbb  22"
    assert format_table([[1.5, None]], max_width=3) == "1.5"


def test_unequal_rows_and_header_mismatch_raise():
    with pytest.raises(ValueError):
        format_table([[1, 2], [3]])
    with pytest.raises(ValueError):
        format_table([[1, 2]], ["only"])


def test_empty_inputs():
    assert format_table([]) == ""
    assert format_table([], ["a", "bb"]) == "a  bb\n-  --"


def test_float_uses_repr_and_int_alignment():
    assert format_table([[1.0], [2.25], [10]]) == " 1.0\n2.25\n  10"


def test_trailing_spaces_removed():
    out = format_table([["a", "b"], ["ccc", None]])
    assert out == "a    b\nccc"
    assert all(not line.endswith(" ") for line in out.split("\n"))


def test_non_list_row_raises_value_error():
    with pytest.raises(ValueError):
        format_table([(1, 2)])


def test_max_width_two_non_int_max_width_and_empty_column():
    assert format_table([["abc"]], max_width=2) == "a…"
    with pytest.raises(ValueError):
        format_table([["abc"]], max_width=2.5)
    assert format_table([[None, 1], [None, 22]]) == "   1\n  22"
