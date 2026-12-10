from src.solution import MinStack


def test_rule03_worked_example():
    """Rule 3: Example: s=MinStack(); s.push(3); s.push(1); s.get_min() -> 1"""
    s = MinStack()
    s.push(3)
    s.push(1)
    assert s.get_min() == 1
