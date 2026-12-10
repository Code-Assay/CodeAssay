import pytest

from src.solution import closest, osa_distance


def test_rule01_osa_distance_returns_an_int():
    """Rule 1: osa_distance(a: str, b: str) -> int"""
    for a, b in (("flaw", "lawn"), ("same", "same"), ("", "xy")):
        assert isinstance(osa_distance(a, b), int)


def test_rule18_negative_max_distance_raises_value_error():
    """Rule 18: max_distance < 0 [...] raises ValueError"""
    with pytest.raises(ValueError):
        closest("stone", ["stone", "store"], -2)
    with pytest.raises(ValueError):
        closest("b", ["c"], -1)


def test_rule19_bool_max_distance_raises_value_error():
    """Rule 19: (or bool)"""
    with pytest.raises(ValueError):
        closest("stone", ["stone", "store"], False)
    with pytest.raises(ValueError):
        closest("stone", ["stone", "store"], True)
