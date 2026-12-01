import pytest

from src.solution import same_sound, soundex


def test_worked_examples():
    assert soundex("Robert") == "R163"
    assert soundex("Rupert") == "R163"
    assert soundex("Rubin") == "R150"
    assert soundex("Ashcraft") == "A261"
    assert soundex("Tymczak") == "T522"
    assert soundex("Pfister") == "P236"
    assert soundex("Honeyman") == "H555"


def test_lowercase_and_padding():
    assert soundex("lee") == "L000"
    assert soundex("a") == "A000"


def test_no_letters_raises_value_error():
    with pytest.raises(ValueError):
        soundex("123")
    with pytest.raises(ValueError):
        soundex("")


def test_first_letter_digit_collapses_with_following_same_digit():
    assert soundex("Pfister") == "P236"
    assert soundex("Bbaker") == "B260"


def test_vowel_between_same_digits_keeps_both():
    assert soundex("Tymczak") == "T522"
    assert soundex("Sasa") == "S200"
    assert soundex("Lalala") == "L440"


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        soundex(None)


def test_h_and_w_do_not_separate_same_digits():
    assert soundex("Ashcraft") == "A261"
    assert soundex("Ashcroft") == "A261"


def test_non_ascii_and_punctuation_ignored():
    assert soundex("O'Brien") == "O165"
    assert soundex("Müller") == "M460"
    assert soundex("de la Cruz") == "D426"


def test_truncated_to_four_characters():
    assert len(soundex("Washington")) == 4
    assert soundex("Washington") == "W252"


def test_same_sound():
    assert same_sound("Robert", "Rupert") is True
    assert same_sound("Robert", "Rubin") is False


def test_same_sound_propagates_errors():
    with pytest.raises(ValueError):
        same_sound("Robert", "!!!")
