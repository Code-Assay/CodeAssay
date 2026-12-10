from src.solution import connected_components


def test_rule02_edge_joins_its_endpoints_in_both_directions():
    """Rule 2: treats an undirected graph"""
    assert connected_components(3, [(2, 0)]) == [[0, 2], [1]]
    assert connected_components(4, [(3, 1), (2, 1)]) == [[0], [1, 2, 3]]
    assert connected_components(5, [(0, 4), (2, 4)]) == [[0, 2, 4], [1], [3]]


def test_rule06_self_loops_do_not_change_the_components():
    """Rule 6: self-loops [...] are allowed and harmless"""
    assert connected_components(4, [(2, 2), (0, 3), (3, 3)]) == [[0, 3], [1], [2]]
    assert connected_components(1, [(0, 0)]) == [[0]]


def test_rule07_duplicate_edges_do_not_change_the_components():
    """Rule 7: duplicate edges are allowed and harmless"""
    assert connected_components(4, [(0, 3), (0, 3), (3, 0), (0, 3)]) == [[0, 3], [1], [2]]
    assert connected_components(5, [(1, 4), (2, 3), (1, 4)]) == [[0], [1, 4], [2, 3]]
