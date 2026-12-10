from src.solution import unused_locals


def test_rule05_async_def_is_inspected():
    """Rule 5: and async def is inspected"""
    src = "async def fetch(url):\n    reply = 1\n    size = 2\n    return size\n"
    assert unused_locals(src) == {"fetch": ["reply"]}
    src = "class Client:\n    async def close(self):\n        left = 0\n"
    assert unused_locals(src) == {"Client.close": ["left"]}


def test_rule11_keys_follow_the_def_lines():
    """Rule 11: keys are in the order of the def lines"""
    src = (
        "def walk():\n"
        "    n = 1\n"
        "    def step():\n"
        "        k = 2\n"
        "    def back():\n"
        "        j = 3\n"
        "\n"
        "class Box:\n"
        "    def lid(self):\n"
        "        w = 4\n"
        "\n"
        "def apply():\n"
        "    v = 5\n"
    )
    assert list(unused_locals(src)) == ["walk", "walk.step", "walk.back", "Box.lid", "apply"]


def test_rule17_names_inside_a_list_target_are_locals():
    """Rule 17: including names inside [...] list [...] unpacking targets"""
    assert unused_locals("def f(pair):\n    [left, right] = pair\n    return left\n") == {"f": ["right"]}
    assert unused_locals("def g(data):\n    [head, [mid, tail]] = data\n    return mid\n") == {"g": ["head", "tail"]}


def test_rule20_async_for_target_is_a_local():
    """Rule 20: the target of a [...] async for statement"""
    src = (
        "async def pump(stream, sink):\n"
        "    async for chunk in stream:\n"
        "        pass\n"
        "    async for item in sink:\n"
        "        print(item)\n"
    )
    assert unused_locals(src) == {"pump": ["chunk"]}


def test_rule25_names_bound_inside_a_lambda_are_not_locals():
    """Rule 25: Names bound inside a nested [...] lambda [...] belong to that nested scope and are not locals of the function"""
    assert unused_locals("def f():\n    pick = lambda item: 0\n    return pick\n") == {}
    assert unused_locals("def g():\n    mark = lambda: (seen := 1)\n    return mark\n") == {}


def test_rule27_names_bound_inside_a_comprehension_are_not_locals():
    """Rule 27: Names bound inside a nested [...] comprehension belong to that nested scope and are not locals of the function"""
    assert unused_locals("def f(rows):\n    count = len([0 for row in rows])\n    return count\n") == {}
    assert unused_locals("def g(pairs):\n    return {0: 1 for key, value in pairs}\n") == {}


def test_rule32_read_inside_a_comprehension_counts():
    """Rule 32: anywhere inside the function, including [...] comprehensions"""
    src = (
        "def f(rows):\n"
        "    scale = 2\n"
        "    offset = 1\n"
        "    spare = 0\n"
        "    return {r: r * scale for r in rows}, sum(r + offset for r in rows)\n"
    )
    assert unused_locals(src) == {"f": ["spare"]}


def test_rule35_names_with_a_leading_underscore_are_not_reported():
    """Rule 35: These names are never reported: names starting with an underscore"""
    src = "def f(value):\n    _ = value\n    _scratch = 1\n    __mark__ = 2\n    kept = 3\n"
    assert unused_locals(src) == {"f": ["kept"]}


def test_rule36_names_declared_global_are_not_reported():
    """Rule 36: These names are never reported: [...] names declared global [...] in that function"""
    src = "def setup():\n    global registry, ready\n    registry = {}\n    ready = True\n    local = 1\n"
    assert unused_locals(src) == {"setup": ["local"]}


def test_rule37_names_declared_nonlocal_are_not_reported():
    """Rule 37: These names are never reported: [...] names declared [...] nonlocal in that function"""
    src = (
        "def counter():\n"
        "    count = 0\n"
        "    def bump():\n"
        "        nonlocal count\n"
        "        count = 5\n"
        "    return bump, count\n"
    )
    assert unused_locals(src) == {}


def test_rule38_parameters_bound_again_are_not_reported():
    """Rule 38: These names are never reported: [...] the function's own parameters"""
    assert unused_locals("def scale(value, factor):\n    value = 0\n    factor = 1\n") == {}
    src = (
        "def call(first, /, second, *rest, flag, **extra):\n"
        "    first = 1\n"
        "    second = 2\n"
        "    rest = ()\n"
        "    flag = 3\n"
        "    extra = {}\n"
    )
    assert unused_locals(src) == {}
