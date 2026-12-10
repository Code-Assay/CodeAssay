import pytest

from src.solution import majority_element


def test_rule01_result_is_an_int():
    """Rule 1: majority_element(nums: list[int]) -> int"""
    assert isinstance(majority_element([6, 4, 6]), int)
    assert isinstance(majority_element([8]), int)


def test_rule04_empty_list_raises_value_error():
    """Rule 4: raises ValueError if nums is empty"""
    with pytest.raises(ValueError):
        majority_element([])
