import pytest
from src.solution import b64_decode


def test_rule03_decode_of_invalid_text_raises_value_error():
    """Rule 3: b64_decode raises ValueError on invalid input"""
    with pytest.raises(ValueError):
        b64_decode("ab*d")
    with pytest.raises(ValueError):
        b64_decode("abcde")
