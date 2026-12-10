import pytest

from src.solution import vigenere_decrypt, vigenere_encrypt


def test_rule01_both_functions_return_a_str():
    """Rule 1: `vigenere_encrypt(plaintext: str, key: str) -> str` and `vigenere_decrypt(ciphertext: str, key: str) -> str`"""
    assert isinstance(vigenere_encrypt("Meet me", "oak"), str)
    assert isinstance(vigenere_decrypt("Meet me", "oak"), str)
    assert isinstance(vigenere_encrypt("", "oak"), str)


def test_rule08_digits_are_copied_unchanged():
    """Rule 8: Any character that is not an ASCII letter ([...] digits [...] is copied to the output unchanged"""
    assert vigenere_encrypt("x7y", "C") == "z7a"
    assert vigenere_decrypt("z7a", "C") == "x7y"
    assert vigenere_encrypt("2024", "pine") == "2024"


def test_rule15_key_that_is_not_a_str_raises_type_error():
    """Rule 15: raise TypeError [...] or if `key` is not a str"""
    with pytest.raises(TypeError):
        vigenere_encrypt("HELLO", ["K", "E", "Y"])
    with pytest.raises(TypeError):
        vigenere_decrypt("hello", ("b",))


def test_rule17_key_with_a_character_that_is_not_an_ascii_letter_raises_value_error():
    """Rule 17: raise ValueError if `key` [...] contains any non-ASCII-letter character"""
    for key in ("le.mon", "k_y", "clé"):
        with pytest.raises(ValueError):
            vigenere_encrypt("HELLO", key)
    with pytest.raises(ValueError):
        vigenere_decrypt("HELLO", "ab?")
