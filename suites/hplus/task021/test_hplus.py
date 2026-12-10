from src.solution import bfs_shortest_path


def test_rule02_path_with_fewest_edges_is_returned():
    """Rule 2: (fewest edges) [...] using breadth-first search"""
    graph = {
        "S": ["L1", "M", "R1"],
        "L1": ["S", "L2"],
        "L2": ["L1", "T"],
        "M": ["S", "T"],
        "R1": ["S", "R2"],
        "R2": ["R1", "T"],
        "T": ["L2", "M", "R2"],
    }
    assert bfs_shortest_path(graph, "S", "T") == ["S", "M", "T"]
    ring = {
        "a": ["b", "f"],
        "b": ["a", "c"],
        "c": ["b", "d"],
        "d": ["c", "e"],
        "e": ["d", "f"],
        "f": ["e", "a"],
    }
    assert bfs_shortest_path(ring, "a", "e") == ["a", "f", "e"]


def test_rule04_no_path_between_two_nodes_of_the_graph():
    """Rule 4: If no path exists, return []"""
    assert bfs_shortest_path({"m": [], "n": ["o"], "o": ["n"]}, "m", "o") == []
    graph = {"solo": [], "k1": ["k2"], "k2": ["k1", "k3"], "k3": ["k2"]}
    assert bfs_shortest_path(graph, "solo", "k3") == []


def test_rule07_end_that_is_not_a_key_gives_empty_list():
    """Rule 7: or end is not a key in graph"""
    assert bfs_shortest_path({"p": [], "q": ["r"], "r": ["q"]}, "p", "zz") == []
    assert bfs_shortest_path({"only": []}, "only", "gone") == []


def test_rule08_missing_node_as_start_and_end_gives_the_node():
    """Rule 8: (and start != end)"""
    assert bfs_shortest_path({"A": ["B"], "B": ["A"]}, "Z", "Z") == ["Z"]
    assert bfs_shortest_path({}, "solo", "solo") == ["solo"]


def test_rule09_worked_example():
    '''Rule 9: Example: bfs_shortest_path({"A":["B"],"B":["A","C"],"C":["B"]}, "A", "C") -> ["A","B","C"]'''
    assert bfs_shortest_path({"A": ["B"], "B": ["A", "C"], "C": ["B"]}, "A", "C") == ["A", "B", "C"]
