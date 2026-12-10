import pytest
from src.solution import tokenize


def test_rule07_other_character_raises_value_error():
    """Rule 7: Raises ValueError for any other character"""
    for expr in ("7 & 2", "x + 1", "3 = 3"):
        with pytest.raises(ValueError):
            tokenize(expr)
