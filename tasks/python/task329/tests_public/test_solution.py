import textwrap

import pytest

from src.solution import assertion_density


def d(src, **kw):
    return assertion_density(textwrap.dedent(src), **kw)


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


def test_min_asserts_validation():
    with pytest.raises(ValueError):
        d("def test_a(): pass", min_asserts=-1)
    with pytest.raises(ValueError):
        d("def test_a(): pass", min_asserts=True)
    with pytest.raises(TypeError):
        assertion_density(None)


def test_weak_threshold_boundaries():
    src = "def test_a():\n    assert 1\ndef test_b():\n    assert 1\n    assert 2\n"
    assert d(src, min_asserts=2)["weak"] == ["test_a"]
    assert d(src, min_asserts=1)["weak"] == []
    assert d(src, min_asserts=0)["weak"] == []


def test_other_with_statements_do_not_count():
    src = "def test_w():\n    with open('f') as fh:\n        pass\n"
    assert d(src)["per_test"] == {"test_w": 0}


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
