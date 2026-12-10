import pytest
from src.solution import AtomicCounter


def test_rule02_decrement_returns_an_int():
    """Rule 2: decrement()->int"""
    c = AtomicCounter(7)
    assert isinstance(c.decrement(), int)
    assert isinstance(c.decrement(), int)


def test_rule05_negative_initial_raises_value_error():
    """Rule 5: Raises ValueError if initial < 0"""
    for initial in (-3, -250):
        with pytest.raises(ValueError):
            AtomicCounter(initial)


def test_rule06_worked_example():
    """Rule 6: Example: c=AtomicCounter(); c.increment() -> 1; c.decrement() -> 0"""
    c = AtomicCounter()
    assert c.increment() == 1
    assert c.decrement() == 0
