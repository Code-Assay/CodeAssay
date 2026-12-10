from src.solution import find_replace


def test_rule03_longer_key_wins_over_a_shorter_key_at_the_same_place():
    """Rule 3: longer keys take priority over shorter overlapping keys"""
    assert find_replace("abcd", {"ab": "1", "abc": "2"}) == "2d"
    assert find_replace("catalog cat", {"cat": "dog", "catalog": "index"}) == "index dog"
    assert find_replace("x-ray", {"x": "A", "x-": "B", "x-ray": "C"}) == "C"
