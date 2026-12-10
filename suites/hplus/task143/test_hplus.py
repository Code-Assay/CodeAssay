from src.solution import kth_largest


def test_rule01_result_is_an_int():
    """Rule 1: kth_largest(nums: list[int], k: int) -> int"""
    assert isinstance(kth_largest([4, 9, 7], 2), int)
    assert isinstance(kth_largest([8], 1), int)
