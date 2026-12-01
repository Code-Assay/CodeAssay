from textwrap import dedent

import pytest

from src.solution import coverage_gaps


def _gap(name, total, covered, ratio, missing):
    return {"name": name, "total": total, "covered": covered, "ratio": ratio, "missing": missing}


def test_uncovered_function_and_fully_covered_function():
    src = "def f():\n    a = 1\n    return a\n\ndef g():\n    return 2\n"
    assert coverage_gaps(src, {6}) == [_gap("f", 2, 0, 0.0, [2, 3])]
    assert coverage_gaps(src, {2, 3, 6}) == []


def test_threshold_boundaries_at_below_and_above():
    src = "def f():\n    a = 1\n    return a\n"
    assert coverage_gaps(src, {2}, 0.5) == []
    assert coverage_gaps(src, {2}, 0.501) == [_gap("f", 2, 1, 0.5, [3])]
    assert coverage_gaps(src, {2}, 0.499) == []


def test_threshold_outside_range_raises_value_error():
    src = "def f():\n    return 1\n"
    with pytest.raises(ValueError):
        coverage_gaps(src, set(), 1.1)
    with pytest.raises(ValueError):
        coverage_gaps(src, set(), -0.1)
    assert coverage_gaps(src, set(), 0) == []
    assert coverage_gaps(src, set(), 1) == [_gap("f", 1, 0, 0.0, [2])]


def test_nested_function_lines_belong_to_nested_function_only():
    src = dedent(
        """
        def outer():
            def inner():
                a = 1
                return a
            return inner
        """
    )
    assert coverage_gaps(src, {3, 6}) == [_gap("outer.inner", 2, 0, 0.0, [4, 5])]
    assert coverage_gaps(src, {4, 5}) == [_gap("outer", 2, 0, 0.0, [3, 6])]


def test_sorted_by_ratio_then_name():
    src = dedent(
        """
        def zeta():
            a = 1
            return a

        def alpha():
            a = 1
            return a

        def beta():
            a = 1
            b = 2
            c = 3
            return a
        """
    )
    result = coverage_gaps(src, {3, 7, 11, 12, 13}, 1.0)
    assert [g["name"] for g in result] == ["alpha", "zeta", "beta"]
    assert [g["ratio"] for g in result] == [0.5, 0.5, 0.75]


def test_methods_async_and_docstring_only_function():
    src = dedent(
        """
        class C:
            def m(self):
                '''only a docstring'''

            async def run(self):
                await self.m()
                return 1
        """
    )
    assert coverage_gaps(src, set(), 1.0) == [_gap("C.run", 2, 0, 0.0, [7, 8])]
    assert coverage_gaps(src, {7}, 1.0) == [_gap("C.run", 2, 1, 0.5, [8])]
