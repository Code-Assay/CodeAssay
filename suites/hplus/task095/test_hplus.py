import pytest

from src.solution import percentile


def test_rule03_empty_data_raises_value_error():
    """Rule 3: Raises ValueError for empty data"""
    for p in (0, 75, 100):
        with pytest.raises(ValueError):
            percentile([], p)
