import pytest

from src.solution import luhn_valid, luhn_check_digit


def test_rule08_check_digit_stays_within_0_to_9():
    """Rule 8: (an int 0..9)"""
    for payload in ("24", "137", "0"):
        assert 0 <= luhn_check_digit(payload) <= 9


def test_rule09_argument_that_is_not_a_str_raises_type_error():
    """Rule 9: raise TypeError if the argument is not a str"""
    with pytest.raises(TypeError):
        luhn_valid(["1", "8"])
    with pytest.raises(TypeError):
        luhn_check_digit(("4", "2"))


def test_rule10_empty_string_raises_value_error():
    """Rule 10: raise ValueError if it is empty"""
    with pytest.raises(ValueError):
        luhn_valid("")
    with pytest.raises(ValueError):
        luhn_check_digit("")


def test_rule11_other_characters_raise_value_error():
    """Rule 11: or contains any non-digit character"""
    for text in ("12a4", "4.2", "77x"):
        with pytest.raises(ValueError):
            luhn_valid(text)
    with pytest.raises(ValueError):
        luhn_check_digit("1b3")
