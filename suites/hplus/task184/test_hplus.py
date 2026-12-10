import pytest

from src.solution import Peekable


def test_rule02_argument_that_is_not_iterable_raises_type_error():
    """Rule 2: raises TypeError if the argument is not iterable (i.e. iter() on it fails)"""
    with pytest.raises(TypeError):
        Peekable(3.5)
    with pytest.raises(TypeError):
        Peekable(object())


def test_rule03_iter_returns_the_object_itself():
    """Rule 3: __iter__ (which returns self, so it is its own iterator)"""
    p = Peekable("xyz")
    assert iter(p) is p
    assert next(p) == "x"
    assert p.__iter__() is p


def test_rule08_peek_without_argument_raises_stop_iteration_at_the_end():
    """Rule 8: peek() raises StopIteration if there are no more items"""
    p = Peekable(())
    with pytest.raises(StopIteration):
        p.peek()
    q = Peekable("ab")
    assert next(q) == "a"
    assert next(q) == "b"
    with pytest.raises(StopIteration):
        q.peek()


def test_rule10_has_next_is_true_while_an_item_is_left():
    """Rule 10: returns True if at least one more item is available"""
    p = Peekable(["x", "y"])
    assert p.has_next() is True
    assert next(p) == "x"
    assert p.has_next() is True
    assert Peekable((0, 5)).has_next() is True


def test_rule12_has_next_does_not_consume_an_item():
    """Rule 12: without consuming anything"""
    p = Peekable(["a", "b", "c"])
    p.has_next()
    p.has_next()
    assert next(p) == "a"
    p.has_next()
    assert list(p) == ["b", "c"]
