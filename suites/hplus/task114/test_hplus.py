import pytest

from src.solution import topo_sort


def test_rule02_cycle_raises_value_error():
    """Rule 2: Raises ValueError if a cycle is detected"""
    with pytest.raises(ValueError):
        topo_sort({"p": ["q"], "q": ["r"], "r": ["p"]})
    with pytest.raises(ValueError):
        topo_sort({"s": ["t"], "t": ["u"], "u": ["t"]})
