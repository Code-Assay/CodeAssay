from src.solution import LRUCache


def test_rule01_get_returns_an_int():
    """Rule 1: get(key)->int"""
    c = LRUCache(3)
    c.put(4, 40)
    c.put(5, 0)
    assert isinstance(c.get(4), int)
    assert isinstance(c.get(5), int)


def test_rule06_worked_example():
    """Rule 6: Example: c=LRUCache(2); c.put(1,1); c.put(2,2); c.get(1) -> 1"""
    c = LRUCache(2)
    c.put(1, 1)
    c.put(2, 2)
    assert c.get(1) == 1
