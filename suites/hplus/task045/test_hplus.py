import pytest
from src.solution import validate_isbn13


def test_rule03_spaces_are_stripped():
    """Rule 3: strips [...] spaces first"""
    assert validate_isbn13("978 0 306 40615 7") is True
    assert validate_isbn13("978 0 13 110362 7") is True


def test_rule05_wrong_length_raises_value_error():
    """Rule 5: or wrong length"""
    with pytest.raises(ValueError):
        validate_isbn13("978030640615")
    with pytest.raises(ValueError):
        validate_isbn13("97803064061570")
