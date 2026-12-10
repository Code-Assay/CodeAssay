import pytest
from src.solution import has_cycle


def test_rule01_cycle_that_index_0_does_not_reach_is_not_counted():
    """Rule 1: Starting from index 0"""
    # 0 -> end; node 1 points to itself
    assert has_cycle([-1, 1]) is False
    # 0 -> 3 -> end; nodes 1 and 2 point to each other
    assert has_cycle([3, 2, 1, -1]) is False


def test_rule06_value_equal_to_or_above_the_length_raises():
    """Rule 6: or >= len(sequence) (an out-of-bounds index)"""
    with pytest.raises(ValueError):
        has_cycle([1, 2, 3])
    with pytest.raises(ValueError):
        has_cycle([1])
    with pytest.raises(ValueError):
        has_cycle([4, -1, -1])


def test_rule07_bad_value_off_the_chain_raises():
    """Rule 7: any value"""
    # 0 -> end; index 1 holds a value >= len(sequence)
    with pytest.raises(ValueError):
        has_cycle([-1, 5])
    # 0 -> 2 -> end; index 1 holds a value < -1
    with pytest.raises(ValueError):
        has_cycle([2, -3, -1])
