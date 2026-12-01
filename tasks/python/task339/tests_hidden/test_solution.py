import pytest

from src.solution import assert_close, assert_equal


def message(fn, *args, **kwargs):
    with pytest.raises(AssertionError) as info:
        fn(*args, **kwargs)
    return str(info.value)


def test_worked_examples():
    text = message(assert_equal, "a\nb", "a\nc")
    lines = text.split("\n")
    assert "-c" in lines and "+b" in lines
    text = message(assert_equal, {"k": 1}, {"k": 2, "z": 3})
    lines = text.split("\n")
    assert "missing keys: ['z']" in lines and "extra keys: []" in lines and "changed: k: 2 -> 1" in lines


def test_message_prefix_and_repr_lines():
    lines = message(assert_equal, 1, 2, "numbers differ").split("\n")
    assert lines[0] == "numbers differ"
    assert lines[1] == "expected: 2" and lines[2] == "actual: 1"
    assert len(lines) == 3


def test_lists_report_first_difference_only_when_lengths_match():
    lines = message(assert_equal, [1, 2, 3], [1, 9, 3]).split("\n")
    assert lines[-1] == "first difference at index 1"
    lines = message(assert_equal, [1, 2], [1, 2, 3]).split("\n")
    assert len(lines) == 2


def test_dict_keys_sorted_by_str_and_no_changed_line_when_equal():
    lines = message(assert_equal, {2: "a", "b": 1}, {1: "x", "b": 1}).split("\n")
    assert lines[2] == "missing keys: [1]"
    assert lines[3] == "extra keys: [2]"
    assert len(lines) == 4


def test_mixed_types_give_only_the_two_repr_lines():
    lines = message(assert_equal, "1", 1).split("\n")
    assert lines == ["expected: 1", "actual: '1'"]


def test_empty_message_is_not_an_empty_first_line():
    lines = message(assert_equal, 1, 2, "").split("\n")
    assert lines[0] == "expected: 2"


def test_string_diff_uses_three_context_lines_and_mixed_types_get_no_detail():
    expected = "a\nb\nc\nd\ne\nf\nX"
    actual = "a\nb\nc\nd\ne\nf\nY"
    with pytest.raises(AssertionError) as info:
        assert_equal(actual, expected)
    message = str(info.value)
    assert " d\n" in message and " c\n" not in message
    with pytest.raises(AssertionError) as info:
        assert_equal({}, "x")
    assert "missing keys" not in str(info.value)
    with pytest.raises(AssertionError) as info:
        assert_equal([1], "a")
    assert "first difference" not in str(info.value)
