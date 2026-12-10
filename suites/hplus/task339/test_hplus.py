import pytest

from src.solution import assert_close, assert_equal


def _lines(fn, *args, **kwargs):
    with pytest.raises(AssertionError) as info:
        fn(*args, **kwargs)
    return str(info.value).split("\n")


def test_rule01_equal_values_return_none():
    """Rule 1: assert_equal returns None when actual == expected"""
    assert assert_equal([1, 2], [1, 2]) is None
    assert assert_equal({"a": 1}, {"a": 1}) is None
    assert assert_equal("two\nlines", "two\nlines", "note") is None
    assert assert_equal(2, 2.0) is None


def test_rule09_diff_header_names_expected_as_from_file():
    """Rule 9: with fromfile 'expected'"""
    lines = _lines(assert_equal, "red\ngreen", "red\nblue")
    assert "--- expected" in lines


def test_rule10_diff_header_names_actual_as_to_file():
    """Rule 10: tofile 'actual'"""
    lines = _lines(assert_equal, "red\ngreen", "red\nblue")
    assert "+++ actual" in lines


def test_rule11_diff_lines_have_no_line_terminator():
    """Rule 11: lineterm ''"""
    # Both texts are one line without a newline, so no diff line can get a
    # newline from the texts themselves.
    lines = _lines(assert_equal, "left", "right")
    assert "" not in lines
    lines = _lines(assert_equal, "north wind", "south wind")
    assert "" not in lines


def test_rule14_missing_keys_are_sorted():
    """Rule 14: sorted keys only in expected"""
    lines = _lines(assert_equal, {}, {"pear": 1, "apple": 2, "fig": 3})
    assert "missing keys: ['apple', 'fig', 'pear']" in lines


def test_rule16_extra_keys_are_sorted():
    """Rule 16: sorted keys only in actual"""
    lines = _lines(assert_equal, {"pear": 1, "apple": 2, "fig": 3}, {})
    assert "extra keys: ['apple', 'fig', 'pear']" in lines


def test_rule19_changed_lines_in_sorted_key_order():
    """Rule 19: in sorted key order"""
    actual = {"x": 3, "m": 1, "c": 2}
    expected = {"m": 10, "x": 30, "c": 20}
    lines = _lines(assert_equal, actual, expected)
    first = lines.index("changed: c: 20 -> 2")
    second = lines.index("changed: m: 10 -> 1")
    third = lines.index("changed: x: 30 -> 3")
    assert first < second < third


def test_rule21_lists_of_unequal_length_get_no_index_line():
    """Rule 21: of equal length"""
    lines = _lines(assert_equal, [1, 2], [9, 2, 3])
    assert not any(line.startswith("first difference") for line in lines)
    lines = _lines(assert_equal, [5, 6, 7], [5, 0])
    assert not any(line.startswith("first difference") for line in lines)


def test_rule22_smallest_differing_index_is_reported():
    """Rule 22: for the smallest differing index"""
    lines = _lines(assert_equal, [1, 2, 3, 4], [1, 0, 3, 0])
    assert [line for line in lines if line.startswith("first difference")] == ["first difference at index 1"]
    lines = _lines(assert_equal, [7, 7, 7], [0, 7, 0])
    assert [line for line in lines if line.startswith("first difference")] == ["first difference at index 0"]


def test_rule23_dict_keys_are_sorted_by_their_str():
    """Rule 23: Keys are sorted by str(key) for the dict case"""
    lines = _lines(assert_equal, {}, {9: "a", 10: "b"})
    assert "missing keys: [10, 9]" in lines
    lines = _lines(assert_equal, {"b": 0, 3: 0}, {})
    assert "extra keys: [3, 'b']" in lines
    lines = _lines(assert_equal, {2: "x", 10: "y"}, {2: "p", 10: "q"})
    assert lines.index("changed: 10: 'q' -> 'y'") < lines.index("changed: 2: 'p' -> 'x'")


def test_rule24_close_values_return_none():
    """Rule 24: assert_close returns None when math.isclose(a, b, rel_tol=rel, abs_tol=abs)"""
    assert assert_close(2.5, 2.5) is None
    assert assert_close(7, 7.0) is None
    assert assert_close(10.0, 10.4, rel=0.05) is None
    assert assert_close(0.0, 0.004, abs=0.01) is None


def test_rule25_values_that_are_not_close_raise_assertion_error():
    """Rule 25: and otherwise raises AssertionError"""
    with pytest.raises(AssertionError):
        assert_close(2.0, 3.0)
    with pytest.raises(AssertionError):
        assert_close(10.0, 10.4, rel=0.01)
    with pytest.raises(AssertionError):
        assert_close(0.0, 0.2, abs=0.05)


def test_rule26_close_message_has_expected_line():
    """Rule 26: with the lines 'expected: ' + repr(b)"""
    assert "expected: 2.75" in _lines(assert_close, 2.0, 2.75)
    assert "expected: 9" in _lines(assert_close, 4, 9)


def test_rule27_close_message_has_actual_line():
    """Rule 27: 'actual: ' + repr(a)"""
    assert "actual: 2.0" in _lines(assert_close, 2.0, 2.75)
    assert "actual: 4" in _lines(assert_close, 4, 9)


def test_rule28_close_message_has_difference_line():
    """Rule 28: and 'difference: ' + repr(abs(a - b))"""
    assert "difference: 0.75" in _lines(assert_close, 2.0, 2.75)
    assert "difference: 5" in _lines(assert_close, 4, 9)
    assert "difference: 5" in _lines(assert_close, 9, 4)


def test_rule29_non_number_argument_raises_type_error():
    """Rule 29: a non-number argument [...] raises TypeError"""
    with pytest.raises(TypeError):
        assert_close(1.0, "1.0")
    with pytest.raises(TypeError):
        assert_close(None, 2.0)
    with pytest.raises(TypeError):
        assert_close([1.0], 1.0)


def test_rule30_bool_argument_raises_type_error():
    """Rule 30: (bool included)"""
    with pytest.raises(TypeError):
        assert_close(1.0, True)
    with pytest.raises(TypeError):
        assert_close(False, 0.0)


def test_rule31_negative_tolerance_raises_value_error():
    """Rule 31: a negative tolerance raises ValueError"""
    with pytest.raises(ValueError):
        assert_close(1.0, 1.0, rel=-0.001)
    with pytest.raises(ValueError):
        assert_close(3.0, 4.0, abs=-0.5)
    with pytest.raises(ValueError):
        assert_close(2, 2, rel=0.1, abs=-1)
