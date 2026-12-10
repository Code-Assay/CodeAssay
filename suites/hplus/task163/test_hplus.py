import pytest

from src.solution import base32_decode, base32_encode


def test_rule10_decode_returns_bytes():
    """Rule 10: `base32_decode(s: str) -> bytes`"""
    assert isinstance(base32_decode("MZXW6YQ="), bytes)
    assert isinstance(base32_decode("MZXW6YTBOI======"), bytes)


def test_rule12_decode_accepts_lower_and_mixed_case():
    """Rule 12: must accept both upper- and lower-case letters (case insensitive)"""
    assert base32_decode("my======") == b"f"
    assert base32_decode("mzxq====") == b"fo"
    assert base32_decode("mZxW6yQ=") == b"foob"


def test_rule13_decode_rejects_input_that_is_not_a_str():
    """Rule 13: raise TypeError if `s` is not a str"""
    with pytest.raises(TypeError):
        base32_decode(b"")
    with pytest.raises(TypeError):
        base32_decode(["M", "Z", "X", "W", "6", "=", "=", "="])
    with pytest.raises(TypeError):
        base32_decode(None)


def test_rule14_decode_rejects_length_not_multiple_of_8():
    """Rule 14: raise ValueError if the input length is not a multiple of 8"""
    for text in ("MY", "MZXW6YT", "MZXW6YTBO", "MZXW6YTBMZXQ"):
        with pytest.raises(ValueError):
            base32_decode(text)


def test_rule16_decode_rejects_padding_character_inside_the_data():
    """Rule 16: if '=' appears anywhere except as a valid trailing run"""
    for text in ("MZXW=YTB", "=ZXW6YTB", "MZ=W6===", "MZ=W6YTBMZXW6YTB"):
        with pytest.raises(ValueError):
            base32_decode(text)


def test_rule18_encode_rejects_input_that_is_not_bytes_or_bytearray():
    """Rule 18: base32_encode raises TypeError if `data` is not bytes/bytearray"""
    with pytest.raises(TypeError):
        base32_encode([102, 111, 111])
    with pytest.raises(TypeError):
        base32_encode(3)
    with pytest.raises(TypeError):
        base32_encode(None)
