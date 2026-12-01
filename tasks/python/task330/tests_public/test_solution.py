import textwrap

import pytest

from src.solution import fixture_cycles, fixture_graph, missing_fixtures

CYCLE = """
import pytest

@pytest.fixture
def db(conn):
    return conn

@pytest.fixture()
def conn(db):
    return db

def test_x(db, tmp):
    pass
"""


def test_linear_dependencies_and_no_cycles():
    src = textwrap.dedent("""
    from pytest import fixture
    @fixture
    def a():
        return 1
    @fixture(scope="module")
    def b(a):
        return a
    @fixture
    def c(b, a):
        return b
    """)
    assert fixture_graph(src) == {"a": [], "b": ["a"], "c": ["a", "b"]}
    assert fixture_cycles(src) == []


def test_self_dependency_is_a_single_name_cycle():
    src = "import pytest\n@pytest.fixture\ndef loop(loop):\n    return loop\n"
    assert fixture_cycles(src) == [["loop"]]


def test_undecorated_and_other_decorators_are_not_fixtures():
    src = textwrap.dedent("""
    import functools
    def plain(x):
        return x
    @functools.lru_cache
    def cached():
        return 1
    """)
    assert fixture_graph(src) == {}


def test_empty_module():
    assert fixture_graph("") == {}
    assert fixture_cycles("") == []
    assert missing_fixtures("") == {}


def test_keyword_only_parameters_are_included():
    src = "import pytest\n@pytest.fixture\ndef a(): pass\n@pytest.fixture\ndef b(*, a): pass\ndef test_t(*, a, k): pass\n"
    assert fixture_graph(src) == {"a": [], "b": ["a"]}
    assert missing_fixtures(src) == {"test_t": ["k"]}


def test_marks_and_other_decorators_are_not_fixtures():
    source = (
        "import pytest\n"
        "def deco(f):\n"
        "    return f\n"
        "@pytest.mark.skip\n"
        "def not_a_fixture():\n"
        "    pass\n"
        "@pytest.hookimpl\n"
        "def hook_impl():\n"
        "    pass\n"
        "@deco\n"
        "def also_not():\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def real(not_a_fixture, also_not, hook_impl):\n"
        "    pass\n"
    )
    assert fixture_graph(source) == {"real": []}


def test_variadic_parameters_are_ignored():
    src = (
        "import pytest\n"
        "@pytest.fixture\n"
        "def a(): pass\n"
        "@pytest.fixture\n"
        "def b(x, /, a, *args, k, **kwargs): pass\n"
        "def test_t(a, *args, **kwargs): pass\n"
        "def test_u(a, *rest, q): pass\n"
    )
    assert fixture_graph(src) == {"a": [], "b": ["a"]}
    assert missing_fixtures(src) == {"test_u": ["q"]}
