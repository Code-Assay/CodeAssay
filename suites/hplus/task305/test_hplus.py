import pytest

from src.solution import justify


def test_rule06_single_word_line_has_the_word_first_and_spaces_after_it():
    """Rule 6: a line holding a single word gets that word followed by spaces"""
    assert justify(["hello", "wonderful", "day"], 9)[0] == "hello    "
    lines = justify(["abc", "defgh", "ij", "klmno"], 5)
    assert lines[0] == "abc  "
    assert lines[2] == "ij   "


def test_rule09_width_below_one_raises_value_error():
    """Rule 9: Errors raise ValueError: width < 1"""
    with pytest.raises(ValueError):
        justify(["word"], 0)
    with pytest.raises(ValueError):
        justify(["to", "be"], -3)


def test_rule10_bool_width_raises_value_error():
    """Rule 10: (bool excluded)"""
    with pytest.raises(ValueError):
        justify(["x", "y"], True)


def test_rule12_empty_word_raises_value_error():
    """Rule 12: an empty word"""
    with pytest.raises(ValueError):
        justify(["ab", "", "cd"], 8)
    with pytest.raises(ValueError):
        justify([""], 1)


def test_rule13_word_with_whitespace_raises_value_error():
    """Rule 13: or a word that contains whitespace"""
    for bad in ("two words", "tab\there", "line\nbreak", " lead", "trail "):
        with pytest.raises(ValueError):
            justify(["ok", bad], 12)


def test_rule14_word_that_is_not_a_str_raises_type_error():
    """Rule 14: a word that is not a str raises TypeError"""
    for bad in (None, b"ab"):
        with pytest.raises(TypeError):
            justify(["ok", bad], 6)
