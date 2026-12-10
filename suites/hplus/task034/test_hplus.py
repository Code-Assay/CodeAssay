import pytest
from src.solution import min_coins


def test_rule02_number_of_coins_is_an_int():
    """Rule 2: (int)"""
    for coins, amount in (([2, 5], 9), ([4], 12), ([1, 3, 4], 6)):
        assert isinstance(min_coins(coins, amount), int)


def test_rule07_negative_amount_raises_value_error():
    """Rule 7: or if amount<0"""
    with pytest.raises(ValueError):
        min_coins([3, 4], -7)
    with pytest.raises(ValueError):
        min_coins([2], -2)
