from src.solution import permutations


def test_rule03_duplicate_elements_give_duplicate_tuples():
    """Rule 3: Permutations are taken by position, not by value, so duplicate elements produce duplicate tuples"""
    assert permutations([1, 2, 1]) == [(1, 1, 2), (1, 1, 2), (1, 2, 1), (1, 2, 1), (2, 1, 1), (2, 1, 1)]
    assert permutations(["a", "a"]) == [("a", "a"), ("a", "a")]
    assert permutations([0, 0, 0, 0]) == [(0, 0, 0, 0)] * 24


def test_rule06_worked_example():
    """Rule 6: Example: permutations([1,2,3]) -> [(1,2,3),(1,3,2),(2,1,3),(2,3,1),(3,1,2),(3,2,1)]"""
    assert permutations([1, 2, 3]) == [(1, 2, 3), (1, 3, 2), (2, 1, 3), (2, 3, 1), (3, 1, 2), (3, 2, 1)]
