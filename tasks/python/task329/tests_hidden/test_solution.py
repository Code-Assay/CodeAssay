import textwrap

import pytest

from src.solution import assertion_density


def d(src, **kw):
    return assertion_density(textwrap.dedent(src), **kw)


def test_worked_example():
    src = """
    def test_a():
        assert 1
        assert 2
    def test_b():
        x = 1
    """
    assert d(src) == {"per_test": {"test_a": 2, "test_b": 0}, "mean": 1.0, "weak": ["test_b"]}


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        assertion_density("def test_a(:\n    pass")


def test_no_tests_gives_empty_report():
    assert d("def helper():\n    assert True\n") == {"per_test": {}, "mean": 0.0, "weak": []}


def test_class_methods_are_qualified_and_mean_rounded():
    src = """
    class TestX:
        def test_one(self):
            assert 1
        def test_two(self):
            assert 1
            assert 2
    def test_three():
        assert 1
    """
    result = d(src)
    assert result["per_test"] == {"TestX.test_one": 1, "TestX.test_two": 2, "test_three": 1}
    assert result["mean"] == 1.33


def test_non_test_functions_and_async_tests():
    src = """
    async def test_async():
        assert 1
    def helper_test():
        assert 1
    """
    assert d(src)["per_test"] == {"test_async": 1}


def test_source_order_is_preserved():
    src = "def test_z():\n    assert 1\ndef test_a():\n    assert 1\n"
    assert list(d(src)["per_test"]) == ["test_z", "test_a"]


def test_class_attributes_do_not_break_method_discovery_and_default_threshold_is_one():
    source = (
        "class TestX:\n"
        "    limit = 3\n"
        "    def test_one(self):\n"
        "        assert True\n"
        "    def helper(self):\n"
        "        assert False\n"
        "def test_none():\n"
        "    pass\n"
    )
    result = assertion_density(source)
    assert result["per_test"] == {"TestX.test_one": 1, "test_none": 0}
    assert result["weak"] == ["test_none"]
