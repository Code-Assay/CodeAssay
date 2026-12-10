from src.solution import guess_mime


def test_rule04_worked_example():
    """Rule 4: Example: guess_mime("index.HTML") -> "text/html\""""
    assert guess_mime("index.HTML") == "text/html"
