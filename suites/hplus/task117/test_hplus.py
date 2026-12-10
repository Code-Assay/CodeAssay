import pytest
from src.solution import int_to_base


def test_rule03_negative_n_raises_value_error():
    """Rule 3: Raises ValueError if n<0"""
    for n, base in ((-7, 2), (-255, 16), (-1, 36)):
        with pytest.raises(ValueError):
            int_to_base(n, base)
