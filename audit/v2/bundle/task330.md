# task330: Fixture Dependency Graph

## Description

Implement fixture_graph(source: str) -> dict[str, list[str]], fixture_cycles(source: str) -> list[list[str]], and missing_fixtures(source: str) -> dict[str, list[str]]. Parse source with ast. A fixture is a module-level function decorated with pytest.fixture, pytest.fixture(...), fixture, or fixture(...). fixture_graph maps each fixture name, in source order, to the sorted names of its parameters that are also fixtures in the module. fixture_cycles returns every elementary cycle in that graph as a list of names rotated to start at its smallest name, with the list of cycles sorted; a fixture that depends on itself is the cycle [name]. missing_fixtures maps each test function (module-level def named test_*) to the sorted parameters that are neither fixtures in the module nor named request, listing only tests that have at least one such parameter. The parameters of a fixture or test are its positional-only, ordinary, and keyword-only parameter names; *args and **kwargs are ignored. Invalid source raises SyntaxError; non-str source raises TypeError. Example: fixtures db(conn) and conn(db) give fixture_graph == {'db': ['conn'], 'conn': ['db']} and fixture_cycles == [['conn', 'db']]; a test test_x(db, tmp) gives missing_fixtures == {'test_x': ['tmp']}.

## Reference solution (src/solution.py)

```python
import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _is_fixture_decorator(node: ast.expr) -> bool:
    target = node.func if isinstance(node, ast.Call) else node
    if isinstance(target, ast.Attribute):
        return target.attr == "fixture" and isinstance(target.value, ast.Name) and target.value.id == "pytest"
    return isinstance(target, ast.Name) and target.id == "fixture"


def _params(func) -> list:
    args = func.args
    return [a.arg for a in args.posonlyargs + args.args + args.kwonlyargs]


def _parse(source: str) -> ast.Module:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    return ast.parse(source)


def fixture_graph(source: str) -> dict:
    tree = _parse(source)
    fixtures = [n for n in tree.body if isinstance(n, _FUNCS) and any(_is_fixture_decorator(d) for d in n.decorator_list)]
    names = {f.name for f in fixtures}
    return {f.name: sorted(p for p in _params(f) if p in names) for f in fixtures}


def fixture_cycles(source: str) -> list:
    graph = fixture_graph(source)
    cycles = set()

    def walk(start: str, node: str, path: list, seen: set) -> None:
        for nxt in graph.get(node, []):
            if nxt == start:
                cycle = path[:]
                smallest = cycle.index(min(cycle))
                cycles.add(tuple(cycle[smallest:] + cycle[:smallest]))
            elif nxt not in seen:
                walk(start, nxt, path + [nxt], seen | {nxt})

    for name in graph:
        walk(name, name, [name], {name})
    return sorted(list(c) for c in cycles)


def missing_fixtures(source: str) -> dict:
    tree = _parse(source)
    fixtures = set(fixture_graph(source))
    result = {}
    for node in tree.body:
        if isinstance(node, _FUNCS) and node.name.startswith("test_"):
            missing = sorted(p for p in _params(node) if p not in fixtures and p != "request")
            if missing:
                result[node.name] = missing
    return result
```

## Full test suite (tests/test_solution.py)

```python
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


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        fixture_graph("def (:")
    with pytest.raises(TypeError):
        fixture_graph(None)


def test_self_dependency_is_a_single_name_cycle():
    src = "import pytest\n@pytest.fixture\ndef loop(loop):\n    return loop\n"
    assert fixture_cycles(src) == [["loop"]]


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


def test_empty_module():
    assert fixture_graph("") == {}
    assert fixture_cycles("") == []
    assert missing_fixtures("") == {}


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


def test_keyword_only_parameters_are_included():
    src = "import pytest\n@pytest.fixture\ndef a(): pass\n@pytest.fixture\ndef b(*, a): pass\ndef test_t(*, a, k): pass\n"
    assert fixture_graph(src) == {"a": [], "b": ["a"]}
    assert missing_fixtures(src) == {"test_t": ["k"]}


def test_async_fixture_and_test():
    src = "import pytest\n@pytest.fixture\nasync def a(): pass\nasync def test_t(a, q): pass\n"
    assert fixture_graph(src) == {"a": []}
    assert missing_fixtures(src) == {"test_t": ["q"]}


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
```
