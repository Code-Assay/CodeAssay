import pytest

from src.solution import number_to_words


def test_rule03_non_int_raises_type_error():
    """Rule 3: Raise TypeError if n is not an int"""
    for bad in (0.0, 12.0, "12", None):
        with pytest.raises(TypeError):
            number_to_words(bad)


def test_rule12_billion_is_the_word_for_ten_to_the_ninth():
    """Rule 12: Use the short scale with the words [...] billion"""
    assert number_to_words(1000000000) == "one billion"
    assert number_to_words(40000000000) == "forty billion"
    assert number_to_words(3000000005) == "three billion five"


def test_rule17_whole_ten_is_not_hyphenated():
    """Rule 17: that is not a whole ten"""
    assert number_to_words(30) == "thirty"
    assert number_to_words(90) == "ninety"
    assert number_to_words(250) == "two hundred fifty"
    assert number_to_words(60000) == "sixty thousand"
