import pytest

from src.solution import estimate_complexity


def test_rule03_empty_lines_are_not_counted():
    """Rule 3: non-blank"""
    src = "def g(a):\n\n b = a + 1\n\n\n return b"
    assert estimate_complexity(src)["lines"] == 3


def test_rule04_lines_of_whitespace_only_are_not_counted():
    """Rule 4: (lines that are non-empty after stripping whitespace)"""
    src = "def g(a):\n    \n b = a + 1\n \t \n return b"
    assert estimate_complexity(src)["lines"] == 3


def test_rule06_each_elif_adds_one_branch():
    """Rule 6: (this covers both if and elif, since elif parses as a nested If)"""
    src = (
        "def grade(n):\n"
        " r = 'd'\n"
        " if n >= 90:\n"
        "  r = 'a'\n"
        " elif n >= 80:\n"
        "  r = 'b'\n"
        " elif n >= 70:\n"
        "  r = 'c'\n"
        " return r"
    )
    assert estimate_complexity(src)["branches"] == 3


def test_rule10_bare_else_adds_no_branch():
    """Rule 10: a bare else clause [...] do NOT add to the count"""
    src = "def sign(x):\n if x < 0:\n  s = -1\n else:\n  s = 1\n return s"
    assert estimate_complexity(src)["branches"] == 1
    src = (
        "def kind(x):\n"
        " if x < 0:\n"
        "  k = 'neg'\n"
        " elif x == 0:\n"
        "  k = 'zero'\n"
        " else:\n"
        "  k = 'pos'\n"
        " return k"
    )
    assert estimate_complexity(src)["branches"] == 2


def test_rule13_empty_source_raises_value_error():
    """Rule 13: Raises ValueError if the source is empty"""
    with pytest.raises(ValueError):
        estimate_complexity("")
