from src.solution import merge_intervals


def test_rule03_result_is_sorted_by_start_for_unsorted_input():
    """Rule 3: sorted by start"""
    result = merge_intervals([[20, 25], [1, 2], [7, 9]])
    assert [interval[0] for interval in result] == [1, 7, 20]
    result = merge_intervals([[30, 31], [10, 12], [2, 3], [11, 15]])
    assert [interval[0] for interval in result] == [2, 10, 30]


def test_rule06_unsorted_input_is_merged():
    """Rule 6: The input may be in any order"""
    assert merge_intervals([[5, 8], [1, 6]]) == [[1, 8]]
    assert merge_intervals([[6, 9], [2, 4], [3, 7]]) == [[2, 9]]
