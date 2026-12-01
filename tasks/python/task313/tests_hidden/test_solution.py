import pytest

from src.solution import words_to_int


def test_worked_examples():
    assert words_to_int("two thousand and twenty-four") == 2024
    assert words_to_int("minus three hundred million five") == -300000005
    assert words_to_int("one hundred thousand") == 100000
    assert words_to_int("Zero") == 0


def test_unknown_word_and_empty_raise_value_error():
    with pytest.raises(ValueError):
        words_to_int("fourty two")
    with pytest.raises(ValueError):
        words_to_int("")
    with pytest.raises(ValueError):
        words_to_int("and")


def test_full_range_maximum():
    text = "nine hundred ninety nine billion nine hundred ninety nine million nine hundred ninety nine thousand nine hundred ninety nine"
    assert words_to_int(text) == 999999999999


def test_negative_forms_and_case():
    assert words_to_int("Negative Twelve") == -12
    assert words_to_int("MINUS one thousand") == -1000
    with pytest.raises(ValueError):
        words_to_int("minus")


def test_and_is_ignored_and_hyphens_split():
    assert words_to_int("one hundred and one") == 101
    assert words_to_int("three-hundred-and-twenty-one") == 321


def test_million_without_lower_groups_and_with_trailing_group():
    assert words_to_int("two million") == 2000000
    assert words_to_int("two million five") == 2000005
    assert words_to_int("two million five hundred") == 2000500
