from src.solution import classify_status


def test_rule07_worked_example():
    '''Rule 7: Example: classify_status(404) -> "client_error"'''
    assert classify_status(404) == "client_error"
