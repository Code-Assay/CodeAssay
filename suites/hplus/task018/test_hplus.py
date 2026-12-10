from src.solution import binary_search


def test_rule03_worked_example():
    """Rule 3: Example: binary_search([1,3,5,7], 5) -> 2"""
    assert binary_search([1, 3, 5, 7], 5) == 2
