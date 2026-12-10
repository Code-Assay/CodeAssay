import pytest

from src.solution import IndexedMinHeap


def test_rule02_push_of_present_key_raises_key_error():
    """Rule 2: raises KeyError when the key is already present"""
    h = IndexedMinHeap()
    h.push("job", 3)
    h.push(7, 1)
    with pytest.raises(KeyError):
        h.push("job", 9)
    with pytest.raises(KeyError):
        h.push(7, 1)


def test_rule06_equal_priorities_pop_in_push_order():
    """Rule 6: breaking ties by insertion order (the earlier pushed key first)"""
    h = IndexedMinHeap()
    for key, priority in (("pear", 3), ("apple", 3), ("fig", 1), ("kiwi", 3), ("date", 3)):
        h.push(key, priority)
    assert [h.pop()[0] for _ in range(5)] == ["fig", "pear", "apple", "kiwi", "date"]
    g = IndexedMinHeap()
    for key in (30, 20, 10):
        g.push(key, 0)
    assert [g.pop()[0] for _ in range(3)] == [30, 20, 10]


def test_rule09_decrease_key_of_absent_key_raises_key_error():
    """Rule 9: decrease_key(key, priority) which raises KeyError when the key is absent"""
    h = IndexedMinHeap()
    with pytest.raises(KeyError):
        h.decrease_key("ghost", 1)
    h.push("real", 4)
    with pytest.raises(KeyError):
        h.decrease_key("other", 2)


def test_rule10_decrease_key_to_larger_priority_raises_value_error():
    """Rule 10: ValueError when priority is not [...] smaller than the current one"""
    h = IndexedMinHeap()
    h.push("m", 10)
    h.push("n", 20)
    with pytest.raises(ValueError):
        h.decrease_key("m", 11)
    with pytest.raises(ValueError):
        h.decrease_key("n", 500)


def test_rule11_decrease_key_to_equal_priority_raises_value_error():
    """Rule 11: strictly"""
    h = IndexedMinHeap()
    h.push("m", 10)
    h.push("n", 2.5)
    with pytest.raises(ValueError):
        h.decrease_key("m", 10)
    with pytest.raises(ValueError):
        h.decrease_key("n", 2.5)


def test_rule13_update_of_absent_key_raises_key_error():
    """Rule 13: update(key, priority) [...] (KeyError when absent)"""
    h = IndexedMinHeap()
    with pytest.raises(KeyError):
        h.update("ghost", 1)
    h.push("real", 4)
    with pytest.raises(KeyError):
        h.update("other", 2)


def test_rule15_remove_of_absent_key_raises_key_error():
    """Rule 15: remove(key) [...] (KeyError when absent)"""
    h = IndexedMinHeap()
    with pytest.raises(KeyError):
        h.remove("ghost")
    h.push("real", 4)
    with pytest.raises(KeyError):
        h.remove("other")
