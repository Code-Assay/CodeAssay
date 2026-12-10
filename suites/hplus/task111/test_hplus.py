import pytest
from src.solution import chunked


def test_rule04_size_below_one_raises_value_error():
    """Rule 4: Raises ValueError if size<1"""
    with pytest.raises(ValueError):
        list(chunked(["a", "b"], 0))
    with pytest.raises(ValueError):
        list(chunked(["a", "b", "c"], -1))
    with pytest.raises(ValueError):
        list(chunked((7, 8, 9, 10), -3))
