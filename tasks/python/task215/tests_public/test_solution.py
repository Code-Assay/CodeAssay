from textwrap import dedent

import pytest

from src.solution import check_tests


def test_method_in_class_without_assertion():
    src = dedent(
        """
        class TestMath:
            def test_add(self):
                x = 1 + 1

            def test_ok(self):
                assert 1 == 1
        """
    )
    assert check_tests(src) == ["line 3: test test_add has no assertion"]


def test_pytest_raises_counts_as_assertion():
    src = dedent(
        """
        import pytest

        def test_with():
            with pytest.raises(ValueError):
                int("x")

        def test_call():
            pytest.raises(ValueError, int, "x")

        def checker():
            with pytest.raises(KeyError):
                {}["k"]
        """
    )
    assert check_tests(src) == ["line 11: function checker does not start with test_"]


def test_underscore_functions_ignored():
    src = dedent(
        """
        def _check():
            assert True

        def _test_x():
            pass

        class T:
            def _m(self):
                assert 1
        """
    )
    assert check_tests(src) == []


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        check_tests("def test_a(:\n    assert True\n")


def test_assertion_inside_nested_block_counts():
    src = dedent(
        """
        def test_loop(xs):
            for x in xs:
                if x:
                    assert x

        def test_try():
            try:
                pass
            except ValueError:
                assert False

        def plain():
            for x in range(3):
                x += 1
        """
    )
    assert check_tests(src) == []


def test_bare_raises_and_unittest_style_do_not_count():
    src = dedent(
        """
        from pytest import raises

        def test_bare():
            with raises(ValueError):
                int("x")

        class T:
            def test_unit(self):
                self.assertEqual(1, 1)

            def check(self):
                self.assertTrue(True)
        """
    )
    assert check_tests(src) == [
        "line 4: test test_bare has no assertion",
        "line 9: test test_unit has no assertion",
    ]


def test_functions_after_a_private_helper_are_still_checked():
    src = "def _helper():\n    assert True\n\ndef check_thing():\n    assert 1 == 1\n"
    assert check_tests(src) == ["line 4: function check_thing does not start with test_"]
