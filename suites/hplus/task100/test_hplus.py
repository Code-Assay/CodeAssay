from src.solution import freq_dist


def test_rule04_worked_example():
    '''Rule 4: Example: freq_dist(["a", "b", "a"]) -> {"a": 0.6667, "b": 0.3333}'''
    assert freq_dist(["a", "b", "a"]) == {"a": 0.6667, "b": 0.3333}
