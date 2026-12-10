import pytest

from src.solution import find_untyped_functions


def test_rule04_missing_return_annotation_is_reported():
    """Rule 4: A function is fully annotated only when it has a return annotation"""
    src = "def area(width: float, height: float):\n    return width * height\n"
    assert find_untyped_functions(src) == [("area", 1)]
    src = "x = 0\n\ndef noop():\n    pass\n"
    assert find_untyped_functions(src) == [("noop", 3)]


def test_rule06_positional_only_parameter_needs_annotation():
    """Rule 6: counting positional-only parameters"""
    src = "def scale(value, /, factor: float) -> float:\n    return value * factor\n"
    assert find_untyped_functions(src) == [("scale", 1)]
    src = "def pair(left: int, right, /) -> int:\n    return left\n"
    assert find_untyped_functions(src) == [("pair", 1)]


def test_rule07_keyword_only_parameter_needs_annotation():
    """Rule 7: keyword-only parameters"""
    src = "def connect(host: str, *, timeout) -> None:\n    pass\n"
    assert find_untyped_functions(src) == [("connect", 1)]
    src = "def render(*items: str, sep) -> str:\n    return sep.join(items)\n"
    assert find_untyped_functions(src) == [("render", 1)]


def test_rule08_star_args_parameter_needs_annotation():
    """Rule 8: the *args parameter"""
    src = "def total(*values, **options: int) -> int:\n    return 0\n"
    assert find_untyped_functions(src) == [("total", 1)]
    src = "def first(head: int, *rest) -> int:\n    return head\n"
    assert find_untyped_functions(src) == [("first", 1)]


def test_rule09_star_kwargs_parameter_needs_annotation():
    """Rule 9: and the **kwargs parameter"""
    src = "def configure(*names: str, **settings) -> None:\n    pass\n"
    assert find_untyped_functions(src) == [("configure", 1)]
    src = "def update(target: dict, **changes) -> dict:\n    return target\n"
    assert find_untyped_functions(src) == [("update", 1)]


def test_rule11_only_the_first_positional_parameter_is_exempt():
    """Rule 11: FIRST positional parameter"""
    src = (
        "class Node:\n"
        "    def link(other: int, self) -> int:\n"
        "        return other\n"
    )
    assert find_untyped_functions(src) == [("link", 2)]
    src = (
        "class Registry:\n"
        "    def add(self, cls) -> None:\n"
        "        pass\n"
    )
    assert find_untyped_functions(src) == [("add", 2)]


def test_rule12_first_parameter_with_another_name_is_not_exempt():
    """Rule 12: when it is named exactly"""
    for name in ("Self", "CLS", "self_", "this"):
        src = f"class Shape:\n    def area({name}) -> float:\n        return 0.0\n"
        assert find_untyped_functions(src) == [("area", 2)]


def test_rule15_no_exemption_in_a_function_nested_in_a_function():
    """Rule 15: or to functions nested inside other functions"""
    src = (
        "def build() -> None:\n"
        "    def handler(cls, code: int) -> int:\n"
        "        return code\n"
    )
    assert find_untyped_functions(src) == [("handler", 2)]
    src = (
        "class Service:\n"
        "    def start(self, port: int) -> None:\n"
        "        def log(self, text: str) -> None:\n"
        "            pass\n"
    )
    assert find_untyped_functions(src) == [("log", 3)]


def test_rule17_async_def_is_inspected():
    """Rule 17: Every def and async def is inspected"""
    src = "async def fetch(url):\n    return url\n"
    assert find_untyped_functions(src) == [("fetch", 1)]
    src = (
        "async def ready(delay: float) -> None:\n"
        "    pass\n"
        "\n"
        "async def pending(delay: float):\n"
        "    pass\n"
    )
    assert find_untyped_functions(src) == [("pending", 4)]


def test_rule18_methods_are_inspected():
    """Rule 18: including methods"""
    src = (
        "class Account:\n"
        "    def deposit(self, amount):\n"
        "        return amount\n"
    )
    assert find_untyped_functions(src) == [("deposit", 2)]
    src = (
        "class Stack:\n"
        "    limit = 10\n"
        "    def size(self):\n"
        "        return 0\n"
    )
    assert find_untyped_functions(src) == [("size", 3)]


def test_rule19_dunder_methods_are_inspected():
    """Rule 19: dunder methods"""
    src = (
        "class Point:\n"
        "    def __init__(self, x, y) -> None:\n"
        "        self.x = x\n"
        "    def __repr__(self):\n"
        "        return 'Point'\n"
    )
    assert find_untyped_functions(src) == [("__init__", 2), ("__repr__", 4)]


def test_rule20_nested_inner_functions_are_inspected():
    """Rule 20: and nested inner functions"""
    src = (
        "def outer(n: int) -> int:\n"
        "    def helper(k):\n"
        "        return k + 1\n"
        "    return helper(n)\n"
    )
    assert find_untyped_functions(src) == [("helper", 2)]
    src = (
        "def top() -> None:\n"
        "    def middle() -> None:\n"
        "        def bottom(v: int):\n"
        "            return v\n"
    )
    assert find_untyped_functions(src) == [("bottom", 3)]


def test_rule21_lambdas_are_ignored():
    """Rule 21: lambdas are ignored"""
    assert find_untyped_functions("square = lambda n: n * n\n") == []
    src = (
        "def ordered(values: list) -> list:\n"
        "    return sorted(values, key=lambda item: -item)\n"
    )
    assert find_untyped_functions(src) == []


def test_rule24_text_in_comments_is_irrelevant():
    """Rule 24: or comments"""
    src = (
        "# def legacy(a, b):\n"
        "#     return a + b\n"
        "def current(a: int, b: int) -> int:  # def shadow(x):\n"
        "    return a + b\n"
    )
    assert find_untyped_functions(src) == []
    src = "def area(w: float, h: float):  # -> float\n    return w * h\n"
    assert find_untyped_functions(src) == [("area", 1)]


def test_rule25_result_is_sorted_by_line():
    """Rule 25: The result is sorted [...] by (lineno, function_name)"""
    src = (
        "def walk(a):\n"
        "    def step(b):\n"
        "        return b\n"
        "    return step(a)\n"
        "def jump(c):\n"
        "    return c\n"
    )
    assert find_untyped_functions(src) == [("walk", 1), ("step", 2), ("jump", 5)]
    src = (
        "class Box:\n"
        "    def store(self, item):\n"
        "        pass\n"
        "def load(box):\n"
        "    pass\n"
    )
    assert find_untyped_functions(src) == [("store", 2), ("load", 4)]


def test_rule26_result_is_in_ascending_order():
    """Rule 26: ascending"""
    src = (
        "def beta(x):\n"
        "    return x\n"
        "\n"
        "def alpha(y):\n"
        "    return y\n"
        "\n"
        "def gamma(z):\n"
        "    return z\n"
    )
    assert find_untyped_functions(src) == [("beta", 1), ("alpha", 4), ("gamma", 7)]


def test_rule27_invalid_source_raises_value_error():
    """Rule 27: Raise ValueError if source is not valid Python"""
    for bad in ("def f(a) -> int\n    return a\n", "x = = 1\n", "class :\n    pass\n"):
        with pytest.raises(ValueError):
            find_untyped_functions(bad)


def test_rule28_worked_example():
    r"""Rule 28: Example: find_untyped_functions('def add(a, b):\n    return a + b\ndef mul(a: int, b: int) -> int:\n    return a * b') -> [('add', 1)]"""
    src = 'def add(a, b):\n    return a + b\ndef mul(a: int, b: int) -> int:\n    return a * b'
    assert find_untyped_functions(src) == [('add', 1)]
