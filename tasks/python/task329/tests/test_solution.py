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


def test_pytest_raises_counts_as_assertion():
    src = """
    import pytest
    def test_r():
        with pytest.raises(ValueError):
            int("x")
        with raises(KeyError), open("f") as fh:
            pass
    """
    assert d(src)["per_test"] == {"test_r": 2}


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        assertion_density("def test_a(:\n    pass")


def test_nested_assertions_counted_but_nested_defs_excluded():
    src = """
    def test_n():
        for i in range(3):
            if i:
                assert i
        def helper():
            assert False
        class Inner:
            def m(self):
                assert True
        try:
            pass
        except ValueError:
            assert 0
    """
    assert d(src)["per_test"] == {"test_n": 2}


def test_no_tests_gives_empty_report():
    assert d("def helper():\n    assert True\n") == {"per_test": {}, "mean": 0.0, "weak": []}


def test_min_asserts_validation():
    with pytest.raises(ValueError):
        d("def test_a(): pass", min_asserts=-1)
    with pytest.raises(ValueError):
        d("def test_a(): pass", min_asserts=True)
    with pytest.raises(TypeError):
        assertion_density(None)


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


def test_weak_threshold_boundaries():
    src = "def test_a():\n    assert 1\ndef test_b():\n    assert 1\n    assert 2\n"
    assert d(src, min_asserts=2)["weak"] == ["test_a"]
    assert d(src, min_asserts=1)["weak"] == []
    assert d(src, min_asserts=0)["weak"] == []


def test_non_test_functions_and_async_tests():
    src = """
    async def test_async():
        assert 1
    def helper_test():
        assert 1
    """
    assert d(src)["per_test"] == {"test_async": 1}


def test_other_with_statements_do_not_count():
    src = "def test_w():\n    with open('f') as fh:\n        pass\n"
    assert d(src)["per_test"] == {"test_w": 0}


def test_source_order_is_preserved():
    src = "def test_z():\n    assert 1\ndef test_a():\n    assert 1\n"
    assert list(d(src)["per_test"]) == ["test_z", "test_a"]


def test_other_with_items_and_pytest_helpers_are_not_assertions():
    source = (
        "import pytest\n"
        "lock = object()\n"
        "def test_a():\n"
        "    with lock:\n"
        "        pass\n"
        "    with pytest.warns(UserWarning):\n"
        "        pass\n"
        "    with pytest.raises(ValueError):\n"
        "        pass\n"
    )
    assert assertion_density(source)["per_test"] == {"test_a": 1}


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
