# task337: Test Flakiness Heuristics

## Description

Implement flaky_signals(source: str) -> list[tuple[int, str, str]]. Parse source with ast and examine every test function, meaning a def or async def whose name starts with test_ at module level or directly inside a class (qualified as Class.test_name). Walk every node inside the test body, including nested blocks, lambda expressions, and the bodies of nested classes, but not nested function definitions (def or async def, including the methods of a nested class), and report (line, test_name, signal) for: signal 'sleep' when a call's callee is the attribute sleep on the name time or asyncio; signal 'random' when a call's callee is the attribute random, randint, choice, or shuffle on the name random and no call to random.seed appears earlier in the same test body (earlier meaning a smaller line number); signal 'clock' when a call's callee is time.time, datetime.now, datetime.utcnow, or date.today (the attribute name on the exact name time, datetime, or date); signal 'network' when a call's callee is requests.get, urllib.request.urlopen, or socket.create_connection; signal 'order' when a for loop iterates directly over a set literal or over a call to the name set. The list is sorted by line then signal. Invalid source raises SyntaxError; non-str source raises TypeError. Example: a test test_x that calls time.sleep(1) on line 3 gives [(3, 'test_x', 'sleep')], and a test that calls random.seed(1) on line 3 and random.random() on line 4 gives [].

## Reference solution (src/solution.py)

```python
import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
_RANDOM = {"random", "randint", "choice", "shuffle"}
_CLOCK = {("time", "time"), ("datetime", "now"), ("datetime", "utcnow"), ("date", "today")}
_NETWORK = {("requests", "get"), ("socket", "create_connection")}


def _attr_chain(node: ast.expr):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return tuple(reversed(parts))
    return None


def _signal(call: ast.Call, seeded: bool):
    chain = _attr_chain(call.func)
    if not chain or len(chain) < 2:
        return None
    if len(chain) == 2:
        base, attr = chain
        if attr == "sleep" and base in ("time", "asyncio"):
            return "sleep"
        if base == "random" and attr in _RANDOM and not seeded:
            return "random"
        if (base, attr) in _CLOCK:
            return "clock"
        if (base, attr) in _NETWORK:
            return "network"
    if chain == ("urllib", "request", "urlopen"):
        return "network"
    return None


def _nodes(body: list):
    stack = list(body)
    while stack:
        node = stack.pop()
        if isinstance(node, _FUNCS):
            continue
        yield node
        stack.extend(ast.iter_child_nodes(node))


def _tests(tree: ast.Module):
    for node in tree.body:
        if isinstance(node, _FUNCS) and node.name.startswith("test_"):
            yield node.name, node
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, _FUNCS) and item.name.startswith("test_"):
                    yield f"{node.name}.{item.name}", item


def flaky_signals(source: str) -> list:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    found = []
    for name, func in _tests(tree):
        nodes = list(_nodes(func.body))
        seed_lines = [n.lineno for n in nodes if isinstance(n, ast.Call) and _attr_chain(n.func) == ("random", "seed")]
        for node in nodes:
            if isinstance(node, ast.Call):
                seeded = any(line < node.lineno for line in seed_lines)
                signal = _signal(node, seeded)
                if signal:
                    found.append((node.lineno, name, signal))
            elif isinstance(node, (ast.For, ast.AsyncFor)):
                it = node.iter
                if isinstance(it, ast.Set) or (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "set"):
                    found.append((node.lineno, name, "order"))
    return sorted(found, key=lambda item: (item[0], item[2], item[1]))
```

## Full test suite (tests/test_solution.py)

```python
import textwrap

import pytest

from src.solution import flaky_signals


def check(text):
    return flaky_signals(textwrap.dedent(text).lstrip("\n"))


def test_worked_examples():
    assert flaky_signals("import time\ndef test_x():\n    time.sleep(1)\n") == [(3, "test_x", "sleep")]
    assert flaky_signals("import random\ndef test_y():\n    random.seed(1)\n    random.random()\n") == []


def test_clean_test_has_no_signals():
    assert check("""
    def test_ok():
        assert 1 + 1 == 2
    """) == []


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        flaky_signals("def test_a(:")
    with pytest.raises(TypeError):
        flaky_signals(b"x")


def test_random_without_seed_and_seed_after_use():
    assert check("""
    def test_r():
        random.randint(1, 2)
        random.seed(0)
        random.choice([1])
    """) == [(2, "test_r", "random")]


def test_clock_and_network_signals():
    assert check("""
    def test_c():
        now = datetime.now()
        stamp = time.time()
        today = date.today()
        requests.get("http://x")
        urllib.request.urlopen("http://x")
        socket.create_connection(("h", 1))
    """) == [(2, "test_c", "clock"), (3, "test_c", "clock"), (4, "test_c", "clock"),
             (5, "test_c", "network"), (6, "test_c", "network"), (7, "test_c", "network")]


def test_non_test_functions_and_nested_defs_are_ignored():
    assert check("""
    def helper():
        time.sleep(1)
    def test_t():
        def inner():
            time.sleep(2)
        inner()
    """) == []


def test_set_iteration_signals_order():
    assert check("""
    def test_o():
        for a in {1, 2}:
            pass
        for b in set(items):
            pass
        for c in sorted(set(items)):
            pass
    """) == [(2, "test_o", "order"), (4, "test_o", "order")]


def test_methods_in_classes_are_qualified():
    assert check("""
    class TestK:
        def test_m(self):
            asyncio.sleep(0)
    """) == [(3, "TestK.test_m", "sleep")]


def test_lookalike_names_are_not_signals():
    assert check("""
    def test_l():
        mytime.sleep(1)
        randomizer.random()
        obj.datetime.now()
        get("x")
    """) == []


def test_multiple_signals_same_line_sorted_by_signal():
    assert check("""
    def test_s():
        x = time.time() + random.random(); time.sleep(0)
    """) == [(2, "test_s", "clock"), (2, "test_s", "random"), (2, "test_s", "sleep")]


def test_nested_blocks_inside_test_are_scanned():
    assert check("""
    def test_n():
        if True:
            try:
                time.sleep(0.1)
            finally:
                pass
    """) == [(4, "test_n", "sleep")]


def test_async_test_and_empty_module():
    assert check("""
    async def test_a():
        await asyncio.sleep(0)
    """) == [(2, "test_a", "sleep")]
    assert flaky_signals("") == []


def test_bare_calls_and_nested_definitions_after_a_signal():
    source = (
        "import time\n"
        "def test_a():\n"
        "    sleep(1)\n"
        "    time.sleep(1)\n"
        "    def helper():\n"
        "        time.sleep(2)\n"
        "    class Inner:\n"
        "        pass\n"
    )
    assert flaky_signals(source) == [(4, "test_a", "sleep")]


def test_class_attributes_and_same_line_seed():
    source = (
        "import random\n"
        "class TestX:\n"
        "    limit = 3\n"
        "    def test_one(self):\n"
        "        random.seed(1); random.random()\n"
        "        random.choice([1])\n"
    )
    assert flaky_signals(source) == [(5, "TestX.test_one", "random")]


def test_nested_class_body_is_walked_but_its_methods_are_not():
    source = (
        "def test_a():\n"
        "    class K:\n"
        "        stamp = time.time()\n"
        "        def m(self):\n"
        "            time.sleep(1)\n"
        "    assert K.stamp\n"
    )
    assert flaky_signals(source) == [(3, "test_a", "clock")]


def test_calls_inside_lambdas_are_walked():
    source = "def test_b():\n    wait = lambda: time.sleep(1)\n    wait()\n"
    assert flaky_signals(source) == [(2, "test_b", "sleep")]
```
