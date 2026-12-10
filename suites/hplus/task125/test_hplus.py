from src.solution import TrafficLight

import pytest


def test_rule06_next_returns_a_str():
    """Rule 6: next(steps: int = 1) -> str"""
    t = TrafficLight()
    assert isinstance(t.next(), str)
    assert isinstance(t.next(2), str)
    assert isinstance(t.next(0), str)


def test_rule08_bool_steps_raise_value_error():
    """Rule 8: or a bool [...] raises ValueError"""
    t = TrafficLight()
    with pytest.raises(ValueError):
        t.next(False)
    with pytest.raises(ValueError):
        t.next(True)


def test_rule09_negative_steps_raise_value_error():
    """Rule 9: or a negative value raises ValueError"""
    t = TrafficLight()
    for steps in (-2, -3, -10):
        with pytest.raises(ValueError):
            t.next(steps)
