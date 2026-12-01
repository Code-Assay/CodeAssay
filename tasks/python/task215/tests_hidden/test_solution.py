from textwrap import dedent

import pytest

from src.solution import check_tests


def test_example_from_description():
    src = (
        "import pytest\n\ndef check_add():\n    assert 1 + 1 == 2\n\n"
        "def test_sub():\n    x = 2 - 1\n\ndef test_todo():\n    pass\n\n"
        "def _helper():\n    assert True\n"
    )
    assert check_tests(src) == [
        "line 3: function check_add does not start with test_",
        "line 6: test test_sub has no assertion",
        "line 9: test test_todo is empty",
    ]


def test_empty_module_and_clean_module():
    assert check_tests("") == []
    clean = "def test_a():\n    assert True\n\ndef helper():\n    return 1\n"
    assert check_tests(clean) == []


def test_empty_forms():
    src = dedent(
        """
        def test_doc():
            "todo"

        def test_pass():
            pass

        def test_both():
            "todo"
            pass
            pass

        def test_doc_then_code():
            "doc"
            x = 1
        """
    )
    assert check_tests(src) == [
        "line 2: test test_doc is empty",
        "line 5: test test_pass is empty",
        "line 8: test test_both is empty",
        "line 13: test test_doc_then_code has no assertion",
    ]


def test_nested_functions_not_inspected_but_their_assertions_count():
    src = dedent(
        """
        def test_outer():
            def inner():
                assert True
            inner()

        def helper():
            def check():
                assert 1
            return check

        def test_no():
            def inner():
                return 1
            inner()
        """
    )
    assert check_tests(src) == [
        "line 7: function helper does not start with test_",
        "line 12: test test_no has no assertion",
    ]


def test_indentation_error_raises_syntax_error():
    with pytest.raises(SyntaxError):
        check_tests("def test_a():\nassert True\n")


def test_messages_sorted_by_line_across_classes_and_module():
    src = dedent(
        """
        class TestB:
            async def test_z(self):
                pass

        def test_a():
            x = 1

        class TestC:
            class Inner:
                def test_deep(self):
                    y = 2
        """
    )
    assert check_tests(src) == [
        "line 3: test test_z is empty",
        "line 6: test test_a has no assertion",
        "line 11: test test_deep has no assertion",
    ]


def test_one_message_per_function_and_test_prefix_exact():
    src = dedent(
        """
        def testsomething():
            assert True

        def test_():
            pass
        """
    )
    assert check_tests(src) == [
        "line 2: function testsomething does not start with test_",
        "line 5: test test_ is empty",
    ]


def test_pytest_raises_in_defaults_or_decorators_is_not_an_assertion():
    src = dedent(
        """
        import pytest

        def test_default(ctx=pytest.raises(ValueError)):
            x = 1

        @pytest.mark.parametrize("ctx", [pytest.raises(ValueError)])
        def test_decorated(ctx):
            y = 2

        def helper(ctx=pytest.raises(ValueError)):
            return ctx
        """
    )
    assert check_tests(src) == [
        "line 4: test test_default has no assertion",
        "line 8: test test_decorated has no assertion",
    ]
