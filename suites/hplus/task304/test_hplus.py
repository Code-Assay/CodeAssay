import pytest

from src.solution import same_sound, soundex


def test_rule02_same_sound_returns_a_bool():
    """Rule 2: same_sound(a: str, b: str) -> bool"""
    assert isinstance(same_sound("Jackson", "Miller"), bool)
    assert isinstance(same_sound("Smith", "Smyth"), bool)


def test_rule03_characters_that_are_not_ascii_letters_are_ignored():
    """Rule 3: Only ASCII letters are considered; every other character is ignored"""
    assert soundex("Émile") == "M400"
    assert soundex("Löl") == "L000"
    assert soundex("Ab-ba") == "A100"


def test_rule05_first_letter_is_uppercased():
    """Rule 5: uppercased"""
    assert soundex("robert") == "R163"
    assert soundex("pfister") == "P236"
    assert soundex("tymczak") == "T522"


def test_rule13_equal_digits_side_by_side_are_appended_once():
    """Rule 13: append a letter's digit unless it equals the digit most recently appended"""
    assert soundex("Jackson") == "J250"
    assert soundex("Hutton") == "H350"


def test_rule15_w_between_equal_digits_drops_the_second():
    """Rule 15: or W are treated as adjacent (the second is dropped)"""
    assert soundex("Atwdale") == "A340"
    assert soundex("Borkwgen") == "B625"


def test_rule17_y_between_equal_digits_keeps_both():
    """Rule 17: or Y are both kept"""
    assert soundex("Banyman") == "B555"
    assert soundex("Kacyk") == "K220"


def test_rule22_non_str_input_raises_type_error():
    """Rule 22: non-str input raises TypeError"""
    with pytest.raises(TypeError):
        soundex(b"Robert")
    with pytest.raises(TypeError):
        soundex(["R", "o", "b"])
    with pytest.raises(TypeError):
        soundex(163)


def test_rule23_same_sound_is_true_for_equal_codes():
    """Rule 23: same_sound returns True when both codes are equal"""
    assert same_sound("Jackson", "Jaxen") is True
    assert same_sound("Smith", "Smyth") is True
