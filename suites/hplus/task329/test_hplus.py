import pytest

from src.solution import assertion_density


def test_rule03_def_nested_in_a_function_or_a_method_is_not_a_test_function():
    """Rule 3: at module level or directly inside a class"""
    source = (
        "def build():\n"
        "    def test_inner():\n"
        "        assert True\n"
        "    return test_inner\n"
        "def test_real():\n"
        "    assert 1\n"
    )
    assert set(assertion_density(source)["per_test"]) == {"test_real"}
    source = (
        "class TestBox:\n"
        "    def test_outer(self):\n"
        "        def test_nested():\n"
        "            assert 1\n"
        "        assert 2\n"
        "def test_top():\n"
        "    def test_sub():\n"
        "        assert 3\n"
    )
    assert set(assertion_density(source)["per_test"]) == {"TestBox.test_outer", "test_top"}


def test_rule06_pytest_raises_with_items_are_counted():
    """Rule 6: plus every with-item whose context expression is a call to pytest.raises"""
    source = (
        "import pytest\n"
        "def test_one():\n"
        "    with pytest.raises(ZeroDivisionError):\n"
        "        1 / 0\n"
        "def test_two():\n"
        "    with pytest.raises(KeyError), pytest.raises(LookupError):\n"
        "        {}['k']\n"
        "def test_three():\n"
        "    with open('f') as fh, pytest.raises(OSError) as info:\n"
        "        fh.read()\n"
    )
    assert assertion_density(source)["per_test"] == {"test_one": 1, "test_two": 2, "test_three": 1}


def test_rule07_bare_raises_with_items_are_counted():
    """Rule 7: or raises"""
    source = (
        "from pytest import raises\n"
        "def test_one():\n"
        "    with raises(ValueError):\n"
        "        int('x')\n"
        "def test_two():\n"
        "    with raises(TypeError) as first, raises(Exception):\n"
        "        len(3)\n"
    )
    assert assertion_density(source)["per_test"] == {"test_one": 1, "test_two": 2}


def test_rule08_assertions_at_any_depth_are_counted():
    """Rule 8: counting statements at any depth inside the test body"""
    source = (
        "import pytest\n"
        "def test_deep(items):\n"
        "    while items:\n"
        "        item = items.pop()\n"
        "        if item:\n"
        "            assert item > 0\n"
        "        else:\n"
        "            assert item == 0\n"
        "    with open('f') as fh:\n"
        "        assert fh\n"
        "        with pytest.raises(ValueError):\n"
        "            int('x')\n"
        "    try:\n"
        "        assert items == []\n"
        "    finally:\n"
        "        assert True\n"
    )
    assert assertion_density(source)["per_test"] == {"test_deep": 6}


def test_rule09_assertions_in_a_nested_function_are_not_counted():
    """Rule 9: but not inside nested function [...] definitions"""
    source = (
        "import pytest\n"
        "def test_outer():\n"
        "    def check(value):\n"
        "        assert value\n"
        "        with pytest.raises(ValueError):\n"
        "            int(value)\n"
        "    async def later():\n"
        "        assert False\n"
        "    assert check\n"
        "    if later:\n"
        "        def third():\n"
        "            assert 0\n"
    )
    assert assertion_density(source)["per_test"] == {"test_outer": 1}


def test_rule10_assertions_in_the_body_of_a_nested_class_are_not_counted():
    """Rule 10: or class definitions"""
    source = (
        "def test_outer():\n"
        "    class Inner:\n"
        "        assert True\n"
        "        value = 1\n"
        "        assert value\n"
        "    assert Inner.value == 1\n"
    )
    assert assertion_density(source)["per_test"] == {"test_outer": 1}


def test_rule18_weak_names_are_sorted():
    """Rule 18: sorted names"""
    source = (
        "def test_zeta():\n"
        "    pass\n"
        "def test_mid():\n"
        "    assert 1\n"
        "def test_alpha():\n"
        "    pass\n"
        "def test_beta():\n"
        "    pass\n"
    )
    assert assertion_density(source)["weak"] == ["test_alpha", "test_beta", "test_zeta"]
    assert assertion_density(source, min_asserts=2)["weak"] == ["test_alpha", "test_beta", "test_mid", "test_zeta"]


def test_rule19_negative_min_asserts_raises_value_error():
    """Rule 19: min_asserts < 0 [...] raises ValueError"""
    with pytest.raises(ValueError):
        assertion_density("def test_one():\n    assert 1\n", min_asserts=-3)
    with pytest.raises(ValueError):
        assertion_density("x = 1\n", min_asserts=-1)


def test_rule20_bool_min_asserts_raises_value_error():
    """Rule 20: (or bool)"""
    source = "def test_one():\n    assert 1\n    assert 2\n"
    with pytest.raises(ValueError):
        assertion_density(source, min_asserts=False)
    with pytest.raises(ValueError):
        assertion_density(source, min_asserts=True)


def test_rule22_source_that_is_not_a_str_raises_type_error():
    """Rule 22: non-str source raises TypeError"""
    with pytest.raises(TypeError):
        assertion_density(b"def test_one():\n    assert 1\n")
    with pytest.raises(TypeError):
        assertion_density(["def test_one():", "    assert 1"])
