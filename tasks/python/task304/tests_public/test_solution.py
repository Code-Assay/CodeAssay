import pytest

from src.solution import same_sound, soundex


def test_lowercase_and_padding():
    assert soundex("lee") == "L000"
    assert soundex("a") == "A000"


def test_first_letter_digit_collapses_with_following_same_digit():
    assert soundex("Pfister") == "P236"
    assert soundex("Bbaker") == "B260"


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        soundex(None)


def test_non_ascii_and_punctuation_ignored():
    assert soundex("O'Brien") == "O165"
    assert soundex("Müller") == "M460"
    assert soundex("de la Cruz") == "D426"


def test_same_sound():
    assert same_sound("Robert", "Rupert") is True
    assert same_sound("Robert", "Rubin") is False
