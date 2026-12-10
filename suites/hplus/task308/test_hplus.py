import pytest

from src.solution import depth_profile, split_outside


def test_rule06_quoted_segment_ends_at_the_same_quote_character():
    """Rule 6: a quoted segment starts at a quote character and ends at the next unescaped occurrence of the same character"""
    assert split_outside("'it\"s, ok', x") == ["'it\"s, ok'", "x"]
    assert split_outside('"don\'t, stop", go') == ['"don\'t, stop"', "go"]


def test_rule10_empty_text_gives_one_empty_string():
    """Rule 10: and an empty text returns a list holding one empty string"""
    assert split_outside("") == [""]
    assert split_outside("", sep=";") == [""]
    assert split_outside("", sep="::", brackets="<>") == [""]


def test_rule15_empty_sep_raises_value_error():
    """Rule 15: an empty sep"""
    with pytest.raises(ValueError):
        split_outside("x, (y, z)", sep="")
    with pytest.raises(ValueError):
        split_outside("plain text", sep="")


def test_rule16_sep_that_is_a_bracket_raises_value_error():
    """Rule 16: a sep that is a bracket"""
    with pytest.raises(ValueError):
        split_outside("a b", sep="]")
    with pytest.raises(ValueError):
        split_outside("a b", sep="{")
    with pytest.raises(ValueError):
        split_outside("a b", sep="<", brackets="<>")


def test_rule17_sep_that_is_a_quote_character_raises_value_error():
    """Rule 17: or quote character"""
    with pytest.raises(ValueError):
        split_outside("a b", sep="'")
    with pytest.raises(ValueError):
        split_outside("a b", sep='"')
    with pytest.raises(ValueError):
        split_outside("a b", sep="`", quotes="`")


def test_rule18_brackets_of_odd_length_raise_value_error():
    """Rule 18: a brackets string of odd length"""
    with pytest.raises(ValueError):
        split_outside("a, b", brackets="()[")
    with pytest.raises(ValueError):
        split_outside("x", brackets="<>{")


def test_rule19_character_in_brackets_and_quotes_raises_value_error():
    """Rule 19: or a character that appears in both brackets and quotes"""
    with pytest.raises(ValueError):
        split_outside("a, b", brackets="<>", quotes=">'")
    with pytest.raises(ValueError):
        split_outside("a, b", brackets="()[]", quotes='"[')


def test_rule21_depth_profile_counts_brackets_inside_quotes():
    """Rule 21: ignoring quotes (every character counts, brackets inside quotes still count)"""
    assert depth_profile('"[x]"') == [0, 1, 1, 0, 0]
    assert depth_profile("a'(b'c)") == [0, 0, 1, 1, 1, 1, 0]
