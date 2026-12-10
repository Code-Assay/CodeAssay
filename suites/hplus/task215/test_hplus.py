from textwrap import dedent

from src.solution import check_tests


def test_rule06_def_inside_a_block_of_the_module_or_class_body_is_not_inspected():
    """Rule 6: placed directly in the module body or directly in the body of a class statement"""
    src = dedent(
        """
        import sys

        if sys.version_info >= (3, 99):
            def test_future_only():
                pass

        class TestSuite:
            if sys.platform == "nowhere":
                def check_value(self):
                    assert self

        def test_plain():
            pass
        """
    )
    assert check_tests(src) == ["line 13: test test_plain is empty"]


def test_rule11_pytest_raises_in_a_with_statement_is_an_assertion():
    """Rule 11: or a call written exactly as pytest.raises(...) [...] used in a with statement"""
    src = dedent(
        """
        import pytest

        def test_division():
            with pytest.raises(ZeroDivisionError):
                1 / 0

        def verify_lookup():
            with pytest.raises(KeyError) as info:
                {}["missing"]
            return info
        """
    )
    assert check_tests(src) == ["line 8: function verify_lookup does not start with test_"]


def test_rule12_pytest_raises_called_directly_is_an_assertion():
    """Rule 12: or called directly"""
    src = dedent(
        """
        import pytest

        def test_parse():
            pytest.raises(ValueError, int, "abc")

        def expect_failure(func):
            return pytest.raises(TypeError, func)
        """
    )
    assert check_tests(src) == ["line 7: function expect_failure does not start with test_"]


def test_rule13_assertion_in_nested_blocks_counts():
    """Rule 13: including nested blocks"""
    src = dedent(
        """
        def test_while(items):
            while items:
                with open(items.pop()) as handle:
                    assert handle

        def test_else_branch(flag):
            if flag:
                value = 1
            else:
                assert not flag

        def audit(rows):
            for row in rows:
                try:
                    row.check()
                finally:
                    assert row
        """
    )
    assert check_tests(src) == ["line 13: function audit does not start with test_"]


def test_rule15_bare_raises_call_is_not_an_assertion():
    """Rule 15: a bare raises(...) [...] does not count"""
    src = dedent(
        """
        from pytest import raises

        def test_direct():
            raises(KeyError, dict().pop, "k")

        def helper_check():
            with raises(ValueError):
                int("x")
        """
    )
    assert check_tests(src) == ["line 4: test test_direct has no assertion"]


def test_rule16_self_assert_equal_call_is_not_an_assertion():
    """Rule 16: or a self.assertEqual(...) call does not count"""
    src = dedent(
        """
        import unittest

        class TotalsCase(unittest.TestCase):
            def test_total(self):
                self.assertEqual(sum([1, 2]), 3)

            def verify(self, value):
                self.assertEqual(value, 3)
        """
    )
    assert check_tests(src) == ["line 5: test test_total has no assertion"]


def test_rule18_string_expression_after_the_first_statement_is_not_a_docstring():
    """Rule 18: a string expression as the first statement"""
    src = dedent(
        """
        def test_late_string():
            pass
            "not a docstring"

        def test_two_strings():
            "docstring"
            "second string"
        """
    )
    assert check_tests(src) == [
        "line 2: test test_late_string has no assertion",
        "line 6: test test_two_strings has no assertion",
    ]
