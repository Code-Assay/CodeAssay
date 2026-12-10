import pytest
from src.solution import rle_decode, rle_encode


def test_rule01_separate_runs_of_the_same_character_are_encoded_apart():
    """Rule 1: rle_encode(s) encodes consecutive runs of characters"""
    assert rle_encode("aabaa") == "2a1b2a"
    assert rle_encode("xyxxy") == "1x1y2x1y"


def test_rule05_newline_is_allowed_in_the_input_of_encode():
    """Rule 5: including newlines"""
    assert rle_encode("x\n\ny") == "1x2\n1y"
    assert rle_encode("\n") == "1\n"


def test_rule08_zero_count_raises_value_error():
    """Rule 8: Malformed input raises ValueError: [...] (the count, which must be non-zero)"""
    with pytest.raises(ValueError):
        rle_decode("0x")
    with pytest.raises(ValueError):
        rle_decode("2a0b3c")
