from src.solution import flatten


def test_rule03_items_that_are_not_lists_are_kept_as_they_are():
    """Rule 3: Non-list items pass through unchanged"""
    assert flatten([7, (8, 9), [10]]) == [7, (8, 9), 10]
    assert flatten([None, ["xy", [2.5]]]) == [None, "xy", 2.5]


def test_rule04_worked_example():
    """Rule 4: Example: flatten([1,[2,[3,4]],5]) -> [1,2,3,4,5]"""
    assert flatten([1, [2, [3, 4]], 5]) == [1, 2, 3, 4, 5]
