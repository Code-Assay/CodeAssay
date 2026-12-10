from src.solution import rotate


def test_rule04_k_larger_than_the_length():
    """Rule 4: or larger than len(lst)"""
    assert rotate([10, 20, 30], 4) == [30, 10, 20]
    assert rotate(["a", "b", "c", "d"], 6) == ["c", "d", "a", "b"]
    assert rotate([1, 2, 3, 4, 5], 13) == [3, 4, 5, 1, 2]
