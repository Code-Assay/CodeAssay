import pytest

from src.solution import dijkstra


def test_rule01_result_is_a_dict():
    """Rule 1: dijkstra(graph: dict, start) -> dict"""
    assert isinstance(dijkstra({"p": [("q", 7)], "q": []}, "p"), dict)
    assert isinstance(dijkstra({"solo": []}, "solo"), dict)


def test_rule05_nodes_that_cannot_be_reached_are_not_in_the_result():
    """Rule 5: unreachable nodes are omitted"""
    graph = {"s": [("t", 3)], "t": [], "u": [("s", 1)], "v": [("u", 2), ("t", 1)]}
    result = dijkstra(graph, "s")
    assert "u" not in result
    assert "v" not in result
    result = dijkstra({1: [], 2: [], 3: [(1, 4)]}, 1)
    assert 2 not in result
    assert 3 not in result


def test_rule06_start_that_is_no_key_raises_value_error():
    """Rule 6: raises ValueError if start is not a key in graph"""
    with pytest.raises(ValueError):
        dijkstra({"p": [("q", 2)], "q": []}, "r")
    with pytest.raises(ValueError):
        dijkstra({}, "p")
    with pytest.raises(ValueError):
        dijkstra({"p": [("q", 2)]}, "q")
