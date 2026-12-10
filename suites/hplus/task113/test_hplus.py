import pytest
from src.solution import from_roman


def test_rule02_empty_input_raises_value_error():
    """Rule 2: Raises ValueError for empty input"""
    with pytest.raises(ValueError):
        from_roman("")
