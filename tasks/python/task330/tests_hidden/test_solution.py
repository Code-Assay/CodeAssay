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


def test_worked_example():
    src = textwrap.dedent(CYCLE)
    assert fixture_graph(src) == {"db": ["conn"], "conn": ["db"]}
    assert fixture_cycles(src) == [["conn", "db"]]
    assert missing_fixtures(src) == {"test_x": ["tmp"]}


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        fixture_graph("def (:")
    with pytest.raises(TypeError):
        fixture_graph(None)


def test_missing_fixtures_ignores_request_and_lists_only_tests_with_gaps():
    src = textwrap.dedent("""
    import pytest
    @pytest.fixture
    def a():
        return 1
    def test_ok(a, request):
        pass
    def test_gap(a, b, c):
        pass
    def helper(z):
        pass
    """)
    assert missing_fixtures(src) == {"test_gap": ["b", "c"]}


def test_three_node_cycle_rotated_to_smallest_name():
    src = textwrap.dedent("""
    import pytest
    @pytest.fixture
    def z(x):
        pass
    @pytest.fixture
    def x(y):
        pass
    @pytest.fixture
    def y(z):
        pass
    """)
    assert fixture_cycles(src) == [["x", "y", "z"]]


def test_two_separate_cycles_sorted():
    src = textwrap.dedent("""
    import pytest
    @pytest.fixture
    def b(a): pass
    @pytest.fixture
    def a(b): pass
    @pytest.fixture
    def d(c): pass
    @pytest.fixture
    def c(d): pass
    """)
    assert fixture_cycles(src) == [["a", "b"], ["c", "d"]]


def test_async_fixture_and_test():
    src = "import pytest\n@pytest.fixture\nasync def a(): pass\nasync def test_t(a, q): pass\n"
    assert fixture_graph(src) == {"a": []}
    assert missing_fixtures(src) == {"test_t": ["q"]}


def test_cycle_search_does_not_revisit_nodes():
    source = (
        "import pytest\n"
        "@pytest.fixture\n"
        "def a(b):\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def b(c):\n"
        "    pass\n"
        "@pytest.fixture\n"
        "def c(a, b):\n"
        "    pass\n"
    )
    assert fixture_cycles(source) == [["a", "b", "c"], ["b", "c"]]
