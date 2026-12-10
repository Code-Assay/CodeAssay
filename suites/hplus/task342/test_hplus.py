import pytest

from src.solution import cognitive_complexity, functions_over


def _source(*lines):
    return "\n".join(lines) + "\n"


def test_rule04_methods_of_a_module_level_class_are_scored():
    """Rule 4: and every method of a module-level class"""
    source = _source(
        "class Stack:",
        "    def push(self, item):",
        "        if item is None:",
        "            raise ValueError",
        "        self.items.append(item)",
        "",
        "    def drain(self):",
        "        while self.items:",
        "            for item in self.items:",
        "                pass",
        "",
        "def helper():",
        "    pass",
    )
    assert cognitive_complexity(source) == {"Stack.push": 1, "Stack.drain": 3, "helper": 0}


def test_rule05_method_names_are_qualified_with_the_class_name():
    """Rule 5: (qualified as Class.method)"""
    source = _source(
        "class Reader:",
        "    def run(self, rows):",
        "        for row in rows:",
        "            pass",
        "",
        "class Writer:",
        "    def run(self):",
        "        pass",
    )
    assert set(cognitive_complexity(source)) == {"Reader.run", "Writer.run"}


def test_rule11_async_for_adds_one_plus_the_nesting_level():
    """Rule 11: a [...] async for [...] statement adds 1 plus the nesting level"""
    assert cognitive_complexity(_source(
        "async def consume(stream):",
        "    async for item in stream:",
        "        pass",
    )) == {"consume": 1}
    assert cognitive_complexity(_source(
        "async def consume(stream, ready):",
        "    if ready:",
        "        async for item in stream:",
        "            pass",
    )) == {"consume": 3}


def test_rule15_with_statement_adds_nothing():
    """Rule 15: a with statement adds nothing"""
    assert cognitive_complexity(_source(
        "def load_text(path):",
        "    with open(path) as handle:",
        "        return handle.read()",
    )) == {"load_text": 0}
    assert cognitive_complexity(_source(
        "def run(jobs, lock):",
        "    for job in jobs:",
        "        with lock:",
        "            job.start()",
    )) == {"run": 1}


def test_rule23_body_of_a_with_block_is_one_level_deeper():
    """Rule 23: the bodies of [...] with blocks are one nesting level deeper"""
    assert cognitive_complexity(_source(
        "def copy(target, rows):",
        "    with target:",
        "        for row in rows:",
        "            pass",
    )) == {"copy": 2}
    assert cognitive_complexity(_source(
        "def copy(first, second, n):",
        "    with first:",
        "        with second:",
        "            while n:",
        "                n -= 1",
    )) == {"copy": 3}


def test_rule25_nested_class_definition_adds_one_plus_the_nesting_level():
    """Rule 25: a nested [...] class definition adds 1 plus the nesting level"""
    assert cognitive_complexity(_source(
        "def make():",
        "    class Local:",
        "        pass",
        "    return Local",
    )) == {"make": 1}
    assert cognitive_complexity(_source(
        "def make(flag):",
        "    if flag:",
        "        class Local:",
        "            pass",
    )) == {"make": 3}


def test_rule29_operands_in_parentheses_join_the_same_sequence():
    """Rule 29: parentheses do not matter, and the operators of a boolean sub-expression that is a direct operand join the same left to right sequence, so (a and b) and c adds 1 and a and (b or c) and d adds 3"""
    assert cognitive_complexity("def f(p, q, r):\n    return (p or q) or r\n") == {"f": 1}
    assert cognitive_complexity("def f(p, q, r, s):\n    return p and (q and r) and s\n") == {"f": 1}
    assert cognitive_complexity("def f(a, b, c, d, e):\n    return a and (b or c) and (d or e)\n") == {"f": 4}


def test_rule36_bytes_source_raises_type_error():
    """Rule 36: non-str source raises TypeError"""
    with pytest.raises(TypeError):
        cognitive_complexity(b"def f():\n    pass\n")
    with pytest.raises(TypeError):
        functions_over(b"def f():\n    pass\n", 0)


def test_rule37_worked_example():
    """Rule 37: Example: def f(a, b): if a: for x in b: if x: return 1 scores 1 + (1 + 1) + (1 + 2) = 6, and def g(a, b, c): return a and b or c scores 2"""
    assert cognitive_complexity("def g(a, b, c): return a and b or c") == {"g": 2}
