from src.solution import compute_complexity


def test_rule07_async_for_loop_counts():
    """Rule 7: or async for loop"""
    src = (
        "async def pump(stream):\n"
        "    async for item in stream:\n"
        "        print(item)\n"
    )
    assert compute_complexity(src) == [("pump", 1, 2)]
    src = (
        "async def drain(q, out):\n"
        "    total = 0\n"
        "    async for n in q:\n"
        "        total += n\n"
        "    async for m in out:\n"
        "        total -= m\n"
        "    return total\n"
    )
    assert compute_complexity(src) == [("drain", 1, 3)]


def test_rule08_while_loop_counts():
    """Rule 8: a while loop"""
    src = (
        "def countdown(n):\n"
        "    while n > 0:\n"
        "        n -= 1\n"
        "    return n\n"
    )
    assert compute_complexity(src) == [("countdown", 1, 2)]
    src = (
        "def spin(a, b):\n"
        "    while a:\n"
        "        while b:\n"
        "            b -= 1\n"
        "        a -= 1\n"
    )
    assert compute_complexity(src) == [("spin", 1, 3)]


def test_rule11_each_if_clause_of_a_comprehension_counts():
    """Rule 11: and each if-clause of a comprehension"""
    src = (
        "def evens(xs):\n"
        "    return [x for x in xs if x % 2 == 0]\n"
    )
    assert compute_complexity(src) == [("evens", 1, 2)]
    src = (
        "def pick(d):\n"
        "    return {k: v for k, v in d.items() if v if k}\n"
    )
    assert compute_complexity(src) == [("pick", 1, 3)]
    src = (
        "def uniq(a, b):\n"
        "    return {x + y for x in a if x for y in b if y}\n"
    )
    assert compute_complexity(src) == [("uniq", 1, 3)]


def test_rule13_boolean_expression_with_or_counts():
    """Rule 13: / or)"""
    src = (
        "def pick(a, b):\n"
        "    return a or b\n"
    )
    assert compute_complexity(src) == [("pick", 1, 2)]
    src = (
        "def any3(a, b, c):\n"
        "    x = a or b or c\n"
        "    return x\n"
    )
    assert compute_complexity(src) == [("any3", 1, 3)]


def test_rule17_with_statement_adds_nothing():
    """Rule 17: with [...] statements [...] do NOT add anything"""
    src = (
        "def read(path):\n"
        "    with open(path) as fh:\n"
        "        return fh.read()\n"
    )
    assert compute_complexity(src) == [("read", 1, 1)]
    src = (
        "def load(p, flag):\n"
        "    with open(p) as fh:\n"
        "        if flag:\n"
        "            return fh.read()\n"
        "    return None\n"
    )
    assert compute_complexity(src) == [("load", 1, 2)]


def test_rule18_finally_adds_nothing():
    """Rule 18: finally statements [...] do NOT add anything"""
    src = (
        "def run(job):\n"
        "    try:\n"
        "        job()\n"
        "    finally:\n"
        "        print('done')\n"
    )
    assert compute_complexity(src) == [("run", 1, 1)]
    src = (
        "def safe(job):\n"
        "    try:\n"
        "        job()\n"
        "    except OSError:\n"
        "        pass\n"
        "    finally:\n"
        "        print('x')\n"
    )
    assert compute_complexity(src) == [("safe", 1, 2)]


def test_rule19_assert_adds_nothing():
    """Rule 19: and assert do NOT add anything"""
    src = (
        "def check(x):\n"
        "    assert x\n"
        "    return x\n"
    )
    assert compute_complexity(src) == [("check", 1, 1)]
    src = (
        "def half(n):\n"
        "    assert n >= 0, 'negative'\n"
        "    if n:\n"
        "        return n // 2\n"
        "    return 0\n"
    )
    assert compute_complexity(src) == [("half", 1, 2)]


def test_rule20_code_of_a_nested_def_is_excluded():
    """Rule 20: code inside a nested def [...] is excluded"""
    src = (
        "def make(limit):\n"
        "    def clip(v):\n"
        "        if v > limit:\n"
        "            return limit\n"
        "        return v\n"
        "    return clip\n"
    )
    assert ("make", 1, 1) in compute_complexity(src)
    src = (
        "def a():\n"
        "    def b():\n"
        "        def c():\n"
        "            for i in range(3):\n"
        "                print(i)\n"
        "        return c\n"
        "    return b\n"
    )
    result = compute_complexity(src)
    assert ("a", 1, 1) in result
    assert ("b", 2, 1) in result


def test_rule21_code_of_a_nested_async_def_is_excluded():
    """Rule 21: code inside a nested [...] async def [...] is excluded"""
    src = (
        "def outer(x):\n"
        "    async def inner(y):\n"
        "        if y:\n"
        "            return 1\n"
        "        return 0\n"
        "    return inner\n"
    )
    assert ("outer", 1, 1) in compute_complexity(src)
    src = (
        "async def serve(q):\n"
        "    async def handle(m):\n"
        "        for part in m:\n"
        "            print(part)\n"
        "    return handle\n"
    )
    assert ("serve", 1, 1) in compute_complexity(src)


def test_rule22_code_of_a_lambda_is_excluded():
    """Rule 22: code inside a nested [...] lambda [...] is excluded"""
    src = (
        "def order(xs):\n"
        "    return sorted(xs, key=lambda v: v if v else 0)\n"
    )
    assert ("order", 1, 1) in compute_complexity(src)
    src = (
        "def build(n):\n"
        "    check = lambda a, b: a and b\n"
        "    return check(n, 1)\n"
    )
    assert ("build", 1, 1) in compute_complexity(src)


def test_rule23_code_of_a_nested_class_is_excluded():
    """Rule 23: code inside a nested [...] or class is excluded"""
    src = (
        "def factory(flag):\n"
        "    class Box:\n"
        "        size = 1 if flag else 2\n"
        "    return Box\n"
    )
    assert ("factory", 1, 1) in compute_complexity(src)
    src = (
        "def plugin(debug):\n"
        "    class P:\n"
        "        if debug:\n"
        "            level = 2\n"
        "        def run(self, x):\n"
        "            if x:\n"
        "                return 1\n"
        "            return 0\n"
        "    return P\n"
    )
    assert ("plugin", 1, 1) in compute_complexity(src)


def test_rule24_nested_function_has_its_own_entry():
    """Rule 24: any nested def/async def is reported as its own separate entry"""
    src = (
        "def make(limit):\n"
        "    def clip(v):\n"
        "        if v > limit:\n"
        "            return limit\n"
        "        return v\n"
        "    return clip\n"
    )
    assert ("clip", 2, 2) in compute_complexity(src)
    src = (
        "def a():\n"
        "    def b():\n"
        "        def c():\n"
        "            for i in range(3):\n"
        "                print(i)\n"
        "        return c\n"
        "    return b\n"
    )
    result = compute_complexity(src)
    assert ("b", 2, 1) in result
    assert ("c", 3, 2) in result
    src = (
        "def start():\n"
        "    async def worker(q):\n"
        "        for j in q:\n"
        "            print(j)\n"
        "    return worker\n"
    )
    assert ("worker", 2, 2) in compute_complexity(src)


def test_rule25_async_def_is_inspected():
    """Rule 25: Every def and async def is inspected"""
    src = (
        "async def fetch(u):\n"
        "    if u:\n"
        "        return 1\n"
        "    return 0\n"
    )
    assert compute_complexity(src) == [("fetch", 1, 2)]
    src = (
        "def first():\n"
        "    return 1\n"
        "\n"
        "async def second(x):\n"
        "    return x and 1\n"
    )
    assert ("second", 4, 2) in compute_complexity(src)


def test_rule28_result_is_sorted_by_line():
    """Rule 28: The result is sorted [...] by (lineno"""
    src = (
        "def a():\n"
        "    def b():\n"
        "        return 1\n"
        "    return b\n"
        "\n"
        "def c():\n"
        "    return 2\n"
    )
    assert compute_complexity(src) == [("a", 1, 1), ("b", 2, 1), ("c", 6, 1)]
    src = (
        "class K:\n"
        "    def m(self):\n"
        "        def helper():\n"
        "            return 0\n"
        "        return helper\n"
        "    def n(self):\n"
        "        return 1\n"
    )
    assert compute_complexity(src) == [("m", 2, 1), ("helper", 3, 1), ("n", 6, 1)]


def test_rule29_result_is_in_ascending_order():
    """Rule 29: ascending"""
    src = (
        "def zeta():\n"
        "    return 1\n"
        "\n"
        "def alpha(x):\n"
        "    return x\n"
        "\n"
        "def mid():\n"
        "    return 0\n"
    )
    assert compute_complexity(src) == [("zeta", 1, 1), ("alpha", 4, 1), ("mid", 7, 1)]


def test_rule32_worked_example():
    r"""Rule 32: Example: compute_complexity('def f(a):\n    if a > 0:\n        for i in range(a):\n            if i % 2 == 0 and i > 1:\n                print(i)\n    return a') -> [('f', 1, 5)]"""
    result = compute_complexity('def f(a):\n    if a > 0:\n        for i in range(a):\n            if i % 2 == 0 and i > 1:\n                print(i)\n    return a')
    assert result == [('f', 1, 5)]
