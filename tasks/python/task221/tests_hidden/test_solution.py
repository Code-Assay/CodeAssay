from textwrap import dedent

import pytest

from src.solution import coverage_gaps


def _gap(name, total, covered, ratio, missing):
    return {"name": name, "total": total, "covered": covered, "ratio": ratio, "missing": missing}


def test_example_from_description():
    src = 'def f(x):\n    """doc"""\n    if x:\n        return 1\n    return 2\n\ndef g():\n    return 0\n'
    assert coverage_gaps(src, {3, 5, 8}) == [_gap("f", 3, 2, 0.667, [4])]


def test_empty_module_and_empty_executed_set():
    assert coverage_gaps("", set()) == []
    assert coverage_gaps("x = 1\n", set()) == []
    assert coverage_gaps("def f():\n    return 1\n", set()) == [_gap("f", 1, 0, 0.0, [2])]


def test_docstring_excluded_and_block_lines_counted_correctly():
    src = dedent(
        """
        def f(x):
            '''doc
            more'''
            if x == 1:
                y = 1
            elif x == 2:
                y = 2
            else:
                y = 3
            for i in x:
                pass
            else:
                y = 4
            return y
        """
    )
    # executable: 5 (if), 6, 7 (elif), 8, 10, 11 (for), 12, 14, 15
    assert coverage_gaps(src, set(), 1.0) == [_gap("f", 9, 0, 0.0, [5, 6, 7, 8, 10, 11, 12, 14, 15])]


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        coverage_gaps("def f(:\n    return 1\n", set())


def test_default_threshold_is_point_eight():
    four_of_five = "def f():\n    a = 1\n    b = 2\n    c = 3\n    d = 4\n    return a\n"
    assert coverage_gaps(four_of_five, {2, 3, 4, 5}) == []
    three_of_four = "def f():\n    a = 1\n    b = 2\n    c = 3\n    return a\n"
    assert coverage_gaps(three_of_four, {2, 3, 4}) == [_gap("f", 4, 3, 0.75, [5])]


def test_multiline_statements_comments_and_try_parts():
    src = dedent(
        """
        def f(x):
            # a comment
            y = (x +
                 1)

            try:
                z = y
            except ValueError:
                z = 0
            finally:
                pass
            return z
        """
    )
    # executable: 4 (y=), 7 (try), 8, 10, 12, 13
    assert coverage_gaps(src, {4, 7, 8}, 1.0) == [_gap("f", 6, 3, 0.5, [10, 12, 13])]


def test_ratio_rounded_to_three_decimals_and_missing_sorted():
    src = "def f():\n    a = 1\n    b = 2\n    c = 3\n    return a\n"
    assert coverage_gaps(src, {2}, 1.0) == [_gap("f", 4, 1, 0.25, [3, 4, 5])]
    three = "def f():\n    a = 1\n    b = 2\n    return a\n"
    assert coverage_gaps(three, {4}, 1.0) == [_gap("f", 3, 1, 0.333, [2, 3])]
    assert coverage_gaps(three, {4, 2}, 1.0) == [_gap("f", 3, 2, 0.667, [3])]
    assert coverage_gaps(three, {5, 4, 99}, 1.0) == [_gap("f", 3, 1, 0.333, [2, 3])]
