from src.solution import to_roman


def test_rule03_worked_example():
    '''Rule 3: Example: to_roman(1994) -> "MCMXCIV"'''
    assert to_roman(1994) == "MCMXCIV"
