from src.solution import is_balanced


def test_rule02_square_and_curly_brackets_count_as_brackets():
    """Rule 2: all brackets ()[]{}"""
    assert is_balanced("[[]") is False
    assert is_balanced("{}}") is False
    assert is_balanced("[}") is False


def test_rule03_pairs_of_different_kinds_must_not_cross():
    """Rule 3: properly nested"""
    assert is_balanced("{(})") is False
    assert is_balanced("[{]}") is False
    assert is_balanced("({[)]})") is False
