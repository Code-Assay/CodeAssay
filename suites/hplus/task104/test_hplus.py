from src.solution import Sorter, bubble_sort, insertion_sort


def descending(lst):
    return sorted(lst, reverse=True)


def by_length(lst):
    return sorted(lst, key=len)


def test_rule02_sort_uses_the_strategy_of_the_sorter():
    """Rule 2: by the current strategy"""
    assert Sorter(descending).sort([2, 9, 4]) == [9, 4, 2]
    assert Sorter(by_length).sort(["bbb", "c", "aa"]) == ["c", "aa", "bbb"]


def test_rule04_sort_returns_a_new_list_for_data_already_in_order():
    """Rule 4: (it returns a new list)"""
    for strategy in (bubble_sort, insertion_sort):
        s = Sorter(strategy)
        for data in ([], [8], [2, 5, 9]):
            assert s.sort(data) is not data


def test_rule05_set_strategy_replaces_the_strategy_used_by_sort():
    """Rule 5: set_strategy(strategy) replaces the current strategy"""
    s = Sorter(bubble_sort)
    s.set_strategy(descending)
    assert s.sort([2, 9, 4]) == [9, 4, 2]
    s.set_strategy(by_length)
    assert s.sort(["bbb", "c", "aa"]) == ["c", "aa", "bbb"]


def test_rule07_strategy_functions_return_a_new_list_for_short_input():
    """Rule 7: each of which returns a new"""
    for func in (bubble_sort, insertion_sort):
        for data in ([], [8], [2, 5, 9]):
            assert func(data) is not data
