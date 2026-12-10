import pytest

from src.solution import parse_duration


def test_rule08_digits_outside_ascii_raise_value_error():
    """Rule 8: written in ASCII digits"""
    # ARABIC-INDIC DIGIT ONE, two ARABIC-INDIC digits, FULLWIDTH DIGIT TWO, ASCII 1 with ARABIC-INDIC FIVE
    for text in ("١h", "٣٠m", "２d", "1٥s"):
        with pytest.raises(ValueError):
            parse_duration(text)


def test_rule09_units_in_any_order():
    """Rule 9: so units may appear in any order"""
    assert parse_duration("5s2m") == 125
    assert parse_duration("1d1w") == 691200
    assert parse_duration("10s1h1d") == 90010


def test_rule12_decimal_point_raises_value_error():
    """Rule 12: decimal points"""
    for text in ("2.5m", "1.0h", "10.25s", "1h0.5m"):
        with pytest.raises(ValueError):
            parse_duration(text)


def test_rule14_uppercase_unit_raises_value_error():
    """Rule 14: and units are case-sensitive (uppercase like 'H' is invalid)"""
    for text in ("3D", "10S", "2W", "1h30M"):
        with pytest.raises(ValueError):
            parse_duration(text)


def test_rule15_empty_string_raises_value_error():
    """Rule 15: Raise ValueError for any input that does not fully match this grammar, including the empty string"""
    with pytest.raises(ValueError):
        parse_duration("")


def test_rule17_unit_without_number_raises_value_error():
    """Rule 17: a unit with no number"""
    for text in ("m", "w", "1hm", "d2h"):
        with pytest.raises(ValueError):
            parse_duration(text)


def test_rule19_stray_character_raises_value_error():
    """Rule 19: or any stray/whitespace character"""
    for text in ("1h!", "1h,30m", "#5m", "1h_30m", "2d;"):
        with pytest.raises(ValueError):
            parse_duration(text)
