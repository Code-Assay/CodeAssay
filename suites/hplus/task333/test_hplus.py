import pytest

from src.solution import boolean_parameters, boolean_traps


def test_rule07_attribute_chain_on_another_expression_is_expr():
    """Rule 07: on a name"""
    assert boolean_traps("get().run(True)\n") == [(1, "<expr>", 0)]
    assert boolean_traps("items[0].flag.set(1, False)\n") == [(1, "<expr>", 1)]


def test_rule09_calls_with_an_allowed_callee_are_skipped():
    """Rule 09: calls whose callee text is in allow are skipped"""
    src = "cfg.reset(True)\nstart(False, True)\nstop(True)\n"
    assert boolean_traps(src, allow=frozenset({"cfg.reset", "stop"})) == [(2, "start", 0), (2, "start", 1)]
    assert boolean_traps(src, allow=frozenset({"start"})) == [(1, "cfg.reset", 0), (3, "stop", 0)]


def test_rule11_definitions_inside_classes_and_functions_are_reported():
    """Rule 11: boolean_parameters reports (line, function, parameter) for every function or method definition anywhere in the module"""
    src = (
        "class Lamp:\n"
        "    def switch(self, on=True):\n"
        "        pass\n"
        "def build(kind):\n"
        "    def make(cache=False):\n"
        "        pass\n"
        "    class Part:\n"
        "        def fit(self, tight=True):\n"
        "            pass\n"
    )
    found = boolean_parameters(src)
    assert [(line, parameter) for line, _, parameter in found] == [(2, "on"), (5, "cache"), (8, "tight")]


def test_rule12_definitions_inside_an_if_statement():
    """Rule 12: including inside if"""
    src = (
        "if mode:\n"
        "    def load(path, lazy=True):\n"
        "        pass\n"
        "else:\n"
        "    def load(path, lazy=False):\n"
        "        pass\n"
    )
    assert boolean_parameters(src) == [(2, "load", "lazy"), (5, "load", "lazy")]


def test_rule13_definition_inside_a_for_loop():
    """Rule 13: including inside [...] for"""
    src = "for item in items:\n    def handle(item, loud=False):\n        pass\n"
    assert boolean_parameters(src) == [(2, "handle", "loud")]


def test_rule14_definition_inside_a_while_loop():
    """Rule 14: including inside [...] while"""
    src = "while pending:\n    def poll(wait=True):\n        pass\n    break\n"
    assert boolean_parameters(src) == [(2, "poll", "wait")]


def test_rule15_definitions_inside_a_try_statement():
    """Rule 15: including inside [...] try"""
    src = (
        "try:\n"
        "    def fast(x, strict=True):\n"
        "        pass\n"
        "except ImportError:\n"
        "    def fast(x, strict=False):\n"
        "        pass\n"
        "finally:\n"
        "    def done(ok=True):\n"
        "        pass\n"
    )
    assert boolean_parameters(src) == [(2, "fast", "strict"), (5, "fast", "strict"), (8, "done", "ok")]


def test_rule16_definition_inside_a_with_block():
    """Rule 16: including inside [...] and with blocks"""
    src = "with lock:\n    def update(value, force=False):\n        pass\n"
    assert boolean_parameters(src) == [(2, "update", "force")]


def test_rule17_method_is_qualified_with_its_class():
    """Rule 17: (qualified as Class.method"""
    src = (
        "class Door:\n"
        "    def open(self, wide=True):\n"
        "        pass\n"
        "    def close(self, hard, quiet=False):\n"
        "        pass\n"
    )
    assert boolean_parameters(src) == [(2, "Door.open", "wide"), (4, "Door.close", "quiet")]


def test_rule18_nested_function_is_qualified_with_the_outer_function():
    """Rule 18: or outer.inner)"""
    src = "def outer(a):\n    def inner(b, deep=True):\n        pass\n    return inner\n"
    assert boolean_parameters(src) == [(2, "outer.inner", "deep")]


def test_rule19_positional_only_parameters_are_reported():
    """Rule 19: with a positional parameter (positional-only"""
    src = "def f(a, b=True, /, c=1):\n    pass\ndef g(flag=False, /):\n    pass\n"
    assert boolean_parameters(src) == [(1, "f", "b"), (3, "g", "flag")]


def test_rule23_traps_of_one_line_are_ordered_by_position_before_callee():
    """Rule 23: then by position"""
    assert boolean_traps("a(1, True); b(True)\n") == [(1, "b", 0), (1, "a", 1)]
    assert boolean_traps("a(0, 0, False); m(None, True); z(True)\n") == [(1, "z", 0), (1, "m", 1), (1, "a", 2)]


def test_rule24_parameters_of_one_function_keep_their_order():
    """Rule 24: or parameter order"""
    assert boolean_parameters("def f(zeta=True, alpha=False):\n    pass\n") == [(1, "f", "zeta"), (1, "f", "alpha")]
    assert boolean_parameters("def g(q, n=True, m=False, b=True):\n    pass\n") == [
        (1, "g", "n"),
        (1, "g", "m"),
        (1, "g", "b"),
    ]


def test_rule27_bytes_and_none_raise_type_error():
    """Rule 27: non-str source raises TypeError"""
    with pytest.raises(TypeError):
        boolean_traps(b"f(True)\n")
    with pytest.raises(TypeError):
        boolean_parameters(b"def f(a=True):\n    pass\n")
    with pytest.raises(TypeError):
        boolean_traps(None)
