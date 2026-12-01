# task338: Parametrize Case Deduplicator

## Description

Implement parametrize_duplicates(source: str) -> list[tuple[str, str, list[int]]] and parametrize_arity_issues(source: str) -> list[tuple[str, int]]. Parse source with ast. A parametrize decorator is a call whose callee is pytest.mark.parametrize, mark.parametrize, or the bare name parametrize, applied to a function at module level or inside a class (qualified as Class.name), with two positional arguments: the names, given as a string literal of comma-separated names or as a list or tuple literal of string literals, and the cases, given as a list or tuple literal; decorators whose names or cases are not literals of these shapes are skipped. Each case is either a bare expression (for a single name) or a tuple or list literal of expressions; a call whose callee is exactly pytest.param counts as the tuple of its positional arguments; any other call, such as foo.param(...), is a bare expression. Two cases are duplicates when ast.dump of their normalized form is equal, where a bare expression and a one-element tuple are normalized to the same form. parametrize_duplicates returns, in source order of the decorated functions, (function name, names text as written with single spaces after commas, sorted 0-based indices of every case that repeats an earlier case) for functions that have at least one duplicate. parametrize_arity_issues returns (function name, index) for cases whose element count differs from the number of names, where a bare expression counts as one element. Invalid source raises SyntaxError; non-str source raises TypeError. Example: @pytest.mark.parametrize('x', [1, 2, 1]) on test_t gives [('test_t', 'x', [2])], and @pytest.mark.parametrize('a,b', [(1, 2), (3,)]) gives arity issues [('test_u', 1)].

## Reference solution (src/solution.py)

```python
import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _is_parametrize(call: ast.expr) -> bool:
    if not isinstance(call, ast.Call):
        return False
    func = call.func
    if isinstance(func, ast.Name):
        return func.id == "parametrize"
    if isinstance(func, ast.Attribute) and func.attr == "parametrize":
        base = func.value
        if isinstance(base, ast.Name) and base.id == "mark":
            return True
        return (isinstance(base, ast.Attribute) and base.attr == "mark"
                and isinstance(base.value, ast.Name) and base.value.id == "pytest")
    return False


def _names(node: ast.expr):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [n.strip() for n in node.value.split(",") if n.strip()]
    if isinstance(node, (ast.List, ast.Tuple)) and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in node.elts):
        return [e.value for e in node.elts]
    return None


def _elements(case: ast.expr) -> list:
    if (isinstance(case, ast.Call) and isinstance(case.func, ast.Attribute) and case.func.attr == "param"
            and isinstance(case.func.value, ast.Name) and case.func.value.id == "pytest"):
        return list(case.args)
    if isinstance(case, (ast.Tuple, ast.List)):
        return list(case.elts)
    return [case]


def _decorated(tree: ast.Module):
    for node in tree.body:
        if isinstance(node, _FUNCS):
            yield node.name, node
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, _FUNCS):
                    yield f"{node.name}.{item.name}", item


def _parametrizations(source: str):
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    for name, func in _decorated(tree):
        for dec in func.decorator_list:
            if not _is_parametrize(dec) or len(dec.args) < 2:
                continue
            names = _names(dec.args[0])
            cases = dec.args[1]
            if names is None or not isinstance(cases, (ast.List, ast.Tuple)):
                continue
            yield name, names, [_elements(c) for c in cases.elts]


def parametrize_duplicates(source: str) -> list:
    result = []
    for name, names, cases in _parametrizations(source):
        seen = set()
        dups = []
        for index, elements in enumerate(cases):
            key = tuple(ast.dump(e) for e in elements)
            if key in seen:
                dups.append(index)
            seen.add(key)
        if dups:
            result.append((name, ", ".join(names), dups))
    return result


def parametrize_arity_issues(source: str) -> list:
    return [(name, index) for name, names, cases in _parametrizations(source)
            for index, elements in enumerate(cases) if len(elements) != len(names)]
```

## Full test suite (tests/test_solution.py)

```python
import textwrap

import pytest

from src.solution import parametrize_arity_issues, parametrize_duplicates


def src(text):
    return textwrap.dedent(text).lstrip("\n")


def test_worked_examples():
    dup = src("""
    import pytest
    @pytest.mark.parametrize('x', [1, 2, 1])
    def test_t(x):
        pass
    """)
    assert parametrize_duplicates(dup) == [("test_t", "x", [2])]
    arity = src("""
    @pytest.mark.parametrize('a,b', [(1, 2), (3,)])
    def test_u(a, b):
        pass
    """)
    assert parametrize_arity_issues(arity) == [("test_u", 1)]


def test_no_duplicates_and_matching_arity():
    code = src("""
    @pytest.mark.parametrize("a, b", [(1, 2), (2, 1)])
    def test_ok(a, b):
        pass
    """)
    assert parametrize_duplicates(code) == []
    assert parametrize_arity_issues(code) == []


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        parametrize_duplicates("@x(")
    with pytest.raises(TypeError):
        parametrize_arity_issues(None)


def test_bare_and_one_tuple_cases_are_equal():
    code = src("""
    @parametrize('x', [1, (1,), [1], 2])
    def test_b(x):
        pass
    """)
    assert parametrize_duplicates(code) == [("test_b", "x", [1, 2])]


def test_pytest_param_uses_positional_values_only():
    code = src("""
    @pytest.mark.parametrize('a,b', [pytest.param(1, 2, id='first'), (1, 2), pytest.param(3, 4)])
    def test_p(a, b):
        pass
    """)
    assert parametrize_duplicates(code) == [("test_p", "a, b", [1])]
    assert parametrize_arity_issues(code) == []


def test_non_literal_decorators_are_skipped():
    code = src("""
    CASES = [1, 1]
    @pytest.mark.parametrize('x', CASES)
    def test_v(x):
        pass
    @pytest.mark.parametrize(NAMES, [1, 1])
    def test_w(x):
        pass
    """)
    assert parametrize_duplicates(code) == []
    assert parametrize_arity_issues(code) == []


def test_list_of_names_and_class_methods():
    code = src("""
    class TestK:
        @mark.parametrize(['a', 'b'], [(1, 2), (1, 2), (1,)])
        def test_m(self, a, b):
            pass
    """)
    assert parametrize_duplicates(code) == [("TestK.test_m", "a, b", [1])]
    assert parametrize_arity_issues(code) == [("TestK.test_m", 2)]


def test_other_decorators_and_marks_are_ignored():
    code = src("""
    @pytest.mark.skip
    @functools.lru_cache
    @pytest.mark.parametrize('x', [1])
    def test_s(x):
        pass
    """)
    assert parametrize_duplicates(code) == []
    assert parametrize_arity_issues(code) == []


def test_structural_equality_of_expressions():
    code = src("""
    @pytest.mark.parametrize('x', [[1, 2], [1, 2], {'k': 1}, {'k': 1}, f(1), f(1), f(2)])
    def test_e(x):
        pass
    """)
    assert parametrize_duplicates(code) == [("test_e", "x", [1, 3, 5])]


def test_multiple_functions_in_source_order():
    code = src("""
    @pytest.mark.parametrize('x', [1, 1])
    def test_first(x):
        pass
    @pytest.mark.parametrize('y', [2, 3])
    def test_second(y):
        pass
    @pytest.mark.parametrize('z', ['a', 'a', 'a'])
    def test_third(z):
        pass
    """)
    assert parametrize_duplicates(code) == [("test_first", "x", [1]), ("test_third", "z", [1, 2])]


def test_arity_with_bare_values_for_two_names():
    code = src("""
    @pytest.mark.parametrize('a, b', [1, (1, 2), (1, 2, 3)])
    def test_a(a, b):
        pass
    """)
    assert parametrize_arity_issues(code) == [("test_a", 0), ("test_a", 2)]


def test_empty_module_and_decorator_with_one_argument():
    assert parametrize_duplicates("") == []
    assert parametrize_duplicates("@pytest.mark.parametrize('x')\ndef test_o(x):\n    pass\n") == []


def test_lookalike_decorators_are_ignored_without_crashing():
    source = (
        "import pytest\n"
        "from pytest import mark\n"
        "@mark.foo('a,b', [(1,)])\n"
        "def test_a(a, b):\n"
        "    pass\n"
        "@foo.parametrize('a,b', [(1,)])\n"
        "def test_b(a, b):\n"
        "    pass\n"
        "@make()('a,b', [(1,)])\n"
        "def test_c(a, b):\n"
        "    pass\n"
        "@pytest.mark.parametrize([x, 'b'], [(1,)])\n"
        "def test_d(x, b):\n"
        "    pass\n"
    )
    assert parametrize_arity_issues(source) == []
    assert parametrize_duplicates(source) == []


def test_other_decorators_before_parametrize_are_skipped():
    source = (
        "import pytest\n"
        "@pytest.mark.slow\n"
        "@pytest.mark.parametrize(names, [1])\n"
        "@pytest.mark.parametrize('a,b', [(1,)])\n"
        "def test_a(a, b):\n"
        "    pass\n"
    )
    assert parametrize_arity_issues(source) == [("test_a", 0)]


def test_lookalike_param_calls_are_bare_expressions():
    code = src("""
    @pytest.mark.parametrize('a,b', [foo.param(1, 2), (1, 2), foo.param(1, 2)])
    def test_l(a, b):
        pass
    """)
    assert parametrize_arity_issues(code) == [("test_l", 0), ("test_l", 2)]
    assert parametrize_duplicates(code) == [("test_l", "a, b", [2])]
```
