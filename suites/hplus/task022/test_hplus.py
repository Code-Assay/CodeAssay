import pytest
from src.solution import two_sum


def test_rule05_largest_first_index_for_the_second_index():
    """Rule 5: among indices that could pair with that j, use the largest such i"""
    # valid pairs: (0, 2) and (1, 2)
    assert two_sum([1, 1, 5], 6) == (1, 2)
    # valid pairs: (0, 4), (2, 4) and (3, 4)
    assert two_sum([4, 9, 4, 4, 7], 11) == (3, 4)


def test_rule06_no_pair_raises_value_error():
    """Rule 6: Raises ValueError if no pair sums to target."""
    with pytest.raises(ValueError):
        two_sum([5, 6, 7], 100)
    with pytest.raises(ValueError):
        two_sum([2, 9], 12)
    with pytest.raises(ValueError):
        two_sum([], 3)
