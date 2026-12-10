import pytest

from src.solution import matrix_multiply


def test_rule02_incompatible_dimensions_raise_value_error():
    """Rule 2: Raises ValueError if dimensions are incompatible"""
    with pytest.raises(ValueError):
        matrix_multiply([[1, 2], [3, 4]], [[1, 2], [3, 4], [5, 6]])
    with pytest.raises(ValueError):
        matrix_multiply([[1, 2, 3], [4, 5, 6]], [[1, 2, 3], [4, 5, 6]])
    with pytest.raises(ValueError):
        matrix_multiply([[5]], [[1], [2]])
