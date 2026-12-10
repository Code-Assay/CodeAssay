import pytest

from src.solution import fixture_cycles, fixture_graph, missing_fixtures


def test_rule02_decorated_function_inside_class_or_function_is_no_fixture():
    """Rule 2: A fixture is a module-level function"""
    src = (
        "import pytest\n"
        "@pytest.fixture\n"
        "def top():\n"
        "    pass\n"
        "class Holder:\n"
        "    @pytest.fixture\n"
        "    def inner(self, top):\n"
        "        pass\n"
        "def factory():\n"
        "    @pytest.fixture\n"
        "    def nested(top):\n"
        "        pass\n"
        "    return nested\n"
    )
    assert fixture_graph(src) == {"top": []}


def test_rule05_bare_name_fixture_as_decorator():
    """Rule 5: decorated with [...] fixture, or"""
    src = (
        "from pytest import fixture\n"
        "@fixture\n"
        "def res():\n"
        "    pass\n"
        "@fixture\n"
        "def user(res):\n"
        "    pass\n"
    )
    assert fixture_graph(src) == {"res": [], "user": ["res"]}


def test_rule06_called_name_fixture_as_decorator():
    """Rule 6: or fixture(...)"""
    src = (
        "from pytest import fixture\n"
        "@fixture(autouse=True)\n"
        "def res():\n"
        "    pass\n"
        "@fixture()\n"
        "def user(res):\n"
        "    pass\n"
    )
    assert fixture_graph(src) == {"res": [], "user": ["res"]}


def test_rule08_fixture_names_come_in_source_order():
    """Rule 8: in source order"""
    src = (
        "import pytest\n"
        "@pytest.fixture\n"
        "def zeta():\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def alpha(zeta):\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def mid():\n"
        "    pass\n"
    )
    assert list(fixture_graph(src)) == ["zeta", "alpha", "mid"]


def test_rule09_names_of_one_fixture_are_sorted():
    """Rule 9: to the sorted names of its parameters"""
    src = (
        "import pytest\n"
        "@pytest.fixture\n"
        "def north():\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def east():\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def west():\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def hub(west, north, east):\n"
        "    pass\n"
    )
    assert fixture_graph(src)["hub"] == ["east", "north", "west"]


def test_rule10_parameters_that_are_no_fixtures_are_left_out():
    """Rule 10: that are also fixtures in the module"""
    src = (
        "import pytest\n"
        "@pytest.fixture\n"
        "def cfg():\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def client(cfg, tmp_path, monkeypatch):\n"
        "    pass\n"
        "def helper():\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def page(helper, client):\n"
        "    pass\n"
    )
    assert fixture_graph(src) == {"cfg": [], "client": ["cfg"], "page": ["client"]}


def test_rule13_list_of_cycles_is_sorted():
    """Rule 13: with the list of cycles sorted"""
    src = (
        "import pytest\n"
        "@pytest.fixture\n"
        "def q(p):\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def p(q):\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def n(m):\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def m(n):\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def b(a):\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def a(b):\n"
        "    pass\n"
    )
    assert fixture_cycles(src) == [["a", "b"], ["m", "n"], ["p", "q"]]


def test_rule14_fixture_that_names_itself_is_a_cycle_of_one():
    """Rule 14: a fixture that depends on itself is the cycle [name]"""
    src = (
        "import pytest\n"
        "@pytest.fixture\n"
        "def plain():\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def again(again, plain):\n"
        "    pass\n"
    )
    assert fixture_cycles(src) == [["again"]]


def test_rule16_test_function_inside_class_or_function_is_not_listed():
    """Rule 16: (module-level def"""
    src = (
        "class TestGroup:\n"
        "    def test_method(self, alpha):\n"
        "        pass\n"
        "def outer():\n"
        "    def test_inner(beta):\n"
        "        pass\n"
        "def test_top(gamma):\n"
        "    pass\n"
    )
    assert missing_fixtures(src) == {"test_top": ["gamma"]}


def test_rule18_missing_parameters_are_sorted():
    """Rule 18: to the sorted parameters"""
    src = "def test_order(zebra, mango, apple):\n    pass\n"
    assert missing_fixtures(src) == {"test_order": ["apple", "mango", "zebra"]}


def test_rule21_positional_only_parameters_count():
    """Rule 21: The parameters of a fixture or test are its positional-only"""
    src = (
        "import pytest\n"
        "@pytest.fixture\n"
        "def base():\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def derived(base, /):\n"
        "    pass\n"
        "def test_one(base, extra, /):\n"
        "    pass\n"
    )
    assert fixture_graph(src) == {"base": [], "derived": ["base"]}
    assert missing_fixtures(src) == {"test_one": ["extra"]}


def test_rule22_keyword_only_parameters_count():
    """Rule 22: The parameters of a fixture or test are its [...] keyword-only parameter names"""
    src = (
        "import pytest\n"
        "@pytest.fixture\n"
        "def base():\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def derived(*, base):\n"
        "    pass\n"
        "def test_one(*, base, extra):\n"
        "    pass\n"
    )
    assert fixture_graph(src) == {"base": [], "derived": ["base"]}
    assert missing_fixtures(src) == {"test_one": ["extra"]}


def test_rule23_name_after_star_is_ignored():
    """Rule 23: *args [...] are ignored"""
    src = (
        "import pytest\n"
        "@pytest.fixture\n"
        "def items():\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def bag(*items):\n"
        "    pass\n"
        "def test_v(*values):\n"
        "    pass\n"
    )
    assert fixture_graph(src) == {"items": [], "bag": []}
    assert missing_fixtures(src) == {}


def test_rule24_name_after_double_star_is_ignored():
    """Rule 24: and **kwargs are ignored"""
    src = (
        "import pytest\n"
        "@pytest.fixture\n"
        "def options():\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def runner(**options):\n"
        "    pass\n"
        "def test_w(**extra):\n"
        "    pass\n"
    )
    assert fixture_graph(src) == {"options": [], "runner": []}
    assert missing_fixtures(src) == {}


def test_rule26_bytes_source_raises_type_error():
    """Rule 26: non-str source raises TypeError"""
    for func in (fixture_graph, fixture_cycles, missing_fixtures):
        with pytest.raises(TypeError):
            func(b"import pytest\n")
