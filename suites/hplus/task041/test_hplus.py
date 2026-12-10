from src.solution import longest_palindrome


def test_rule03_empty_input_returns_empty_string():
    """Rule 3: Returns empty string for empty input."""
    assert longest_palindrome("") == ""
