import pytest

from src.solution import depth_profile, split_outside


def test_plain_split_and_stripping():
    assert split_outside(" a , b ,c ") == ["a", "b", "c"]


def test_empty_text_and_empty_parts():
    assert split_outside("") == [""]
    assert split_outside(",") == ["", ""]
    assert split_outside("a,,b") == ["a", "", "b"]


def test_invalid_arguments_raise():
    with pytest.raises(ValueError):
        split_outside("a", sep="")
    with pytest.raises(ValueError):
        split_outside("a", sep="(")
    with pytest.raises(ValueError):
        split_outside("a", brackets="(")
    with pytest.raises(ValueError):
        split_outside("a", brackets="''", quotes="'")


def test_unterminated_quote_raises():
    with pytest.raises(ValueError):
        split_outside("'abc")


def test_depth_profile_ignores_quotes_and_counts_every_character():
    assert depth_profile("'(a)'") == [0, 1, 1, 0, 0]
    with pytest.raises(ValueError):
        depth_profile("'(a'")
    assert depth_profile("{[()]}") == [1, 2, 3, 2, 1, 0]
    assert depth_profile("") == []


def test_separator_adjacent_to_brackets():
    assert split_outside("(a),(b)") == ["(a)", "(b)"]
