import pytest

from src.solution import words_to_int


def test_units_tens_and_teens():
    assert words_to_int("seven") == 7
    assert words_to_int("nineteen") == 19
    assert words_to_int("ninety") == 90
    assert words_to_int("forty two") == 42


def test_hundreds_and_bare_scale_words():
    assert words_to_int("hundred") == 100
    assert words_to_int("thousand") == 1000
    assert words_to_int("nine hundred ninety nine") == 999
    assert words_to_int("billion") == 1000000000


def test_misordered_and_repeated_scales_raise():
    with pytest.raises(ValueError):
        words_to_int("one thousand two million")
    with pytest.raises(ValueError):
        words_to_int("one million two million")
    with pytest.raises(ValueError):
        words_to_int("one hundred hundred")


def test_invalid_word_sequences_raise():
    for bad in ("five three", "twenty ten", "twenty thirty", "ten hundred", "twenty hundred", "zero five", "five zero"):
        with pytest.raises(ValueError):
            words_to_int(bad)


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        words_to_int(42)


def test_whitespace_runs_and_tabs():
    assert words_to_int("  one \t hundred\n two ") == 102
