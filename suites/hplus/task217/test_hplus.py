from src.solution import has_shadowing, shadowed_builtins


def test_rule03_each_name_reports_the_line_on_which_it_appears():
    """Rule 3: on which the bound name itself appears (so in a multiline unpacking target [...] each name reports its own line)"""
    src = "(len,\n abs,\n hash) = 1, 2, 3\n"
    assert shadowed_builtins(src) == [(1, "len", "assign"), (2, "abs", "assign"), (3, "hash", "assign")]
    src = "[\n    any,\n    all,\n] = 1, 2\n"
    assert shadowed_builtins(src) == [(2, "any", "assign"), (3, "all", "assign")]
    src = "def f(\n    abs,\n    hash,\n):\n    pass\n"
    assert shadowed_builtins(src) == [(2, "abs", "param"), (3, "hash", "param")]


def test_rule04_names_of_a_multiline_import_report_their_own_line():
    """Rule 4: or a multiline import each name reports its own line"""
    src = "from m import (\n    abs,\n    other,\n    len,\n)\n"
    assert shadowed_builtins(src) == [(2, "abs", "import"), (4, "len", "import")]


def test_rule05_every_name_in_dir_builtins_is_a_builtin():
    """Rule 5: a name is a builtin when it is an attribute of the builtins module (name in dir(builtins))"""
    assert shadowed_builtins("ValueError = 1\n") == [(1, "ValueError", "assign")]
    assert shadowed_builtins("class KeyError(Exception):\n    pass\n") == [(1, "KeyError", "class")]
    assert shadowed_builtins("def f(NotImplemented):\n    pass\n") == [(1, "NotImplemented", "param")]


def test_rule06_builtin_names_starting_with_an_underscore_do_not_count():
    """Rule 6: Names starting with an underscore never count"""
    src = "__doc__ = 'x'\n__spec__ = None\ndef __loader__(__package__):\n    pass\nlen = 1\n"
    assert shadowed_builtins(src) == [(5, "len", "assign")]


def test_rule07_a_name_bound_twice_gives_two_tuples():
    """Rule 7: Every binding occurrence is reported separately, so a name bound twice gives two tuples"""
    assert shadowed_builtins("sum = 1; sum = 2\n") == [(1, "sum", "assign"), (1, "sum", "assign")]
    assert shadowed_builtins("min = min = 0\n") == [(1, "min", "assign"), (1, "min", "assign")]
    assert shadowed_builtins("len = 1\nlen = 2\n") == [(1, "len", "assign"), (2, "len", "assign")]


def test_rule09_target_of_an_annotated_assignment_is_assign():
    """Rule 9: of an annotated assignment"""
    assert shadowed_builtins("abs: int = 5\n") == [(1, "abs", "assign")]
    assert shadowed_builtins("x = 0\nhash: float = 1.5\n") == [(2, "hash", "assign")]


def test_rule10_annotated_assignment_without_a_value_is_assign():
    """Rule 10: (with or without a value)"""
    assert shadowed_builtins("abs: int\n") == [(1, "abs", "assign")]
    assert shadowed_builtins("x = 0\nhash: float\nformat: float = 1.5\n") == [(2, "hash", "assign"), (3, "format", "assign")]


def test_rule11_target_of_an_augmented_assignment_is_assign():
    """Rule 11: of an augmented assignment"""
    assert shadowed_builtins("abs -= 2\n") == [(1, "abs", "assign")]
    assert shadowed_builtins("x = 0\nhash *= 3\nformat |= 1\n") == [(2, "hash", "assign"), (3, "format", "assign")]


def test_rule12_target_of_the_walrus_operator_is_assign():
    """Rule 12: of the walrus operator"""
    assert shadowed_builtins("print((abs := 5))\n") == [(1, "abs", "assign")]
    assert shadowed_builtins("x = 0\nwhile (hash := x) > 3:\n    pass\n") == [(2, "hash", "assign")]


def test_rule13_as_clause_of_a_with_item_is_assign():
    """Rule 13: or of the as clause of a with item"""
    assert shadowed_builtins("with ctx() as abs:\n    pass\n") == [(1, "abs", "assign")]
    assert shadowed_builtins("with a() as hash, b() as other:\n    pass\n") == [(1, "hash", "assign")]


def test_rule14_as_clause_of_an_except_handler_is_assign():
    """Rule 14: of the as clause of [...] an except handler"""
    src = "try:\n    pass\nexcept OSError as abs:\n    pass\nexcept (KeyError, IndexError) as hash:\n    pass\n"
    assert shadowed_builtins(src) == [(3, "abs", "assign"), (5, "hash", "assign")]


def test_rule17_name_in_a_starred_unpacking_target_is_assign():
    """Rule 17: including names inside [...] and starred unpacking targets"""
    assert shadowed_builtins("first, *abs = 1, 2, 3\n") == [(1, "abs", "assign")]
    assert shadowed_builtins("[*hash, last] = 'abc'\n") == [(1, "hash", "assign")]


def test_rule19_parameter_of_an_async_def_is_param():
    """Rule 19: 'param' for every parameter of a [...] async def"""
    assert shadowed_builtins("async def fetch(abs, other):\n    pass\n") == [(1, "abs", "param")]
    assert shadowed_builtins("x = 0\nasync def g(key, hash=None):\n    pass\n") == [(2, "hash", "param")]


def test_rule20_parameter_of_a_lambda_is_param():
    """Rule 20: 'param' for every parameter of a [...] or lambda"""
    assert shadowed_builtins("f = lambda abs: 0\n") == [(1, "abs", "param")]
    assert shadowed_builtins("x = [1]\nx.sort(key=lambda hash, other=0: 0)\n") == [(2, "hash", "param")]


def test_rule21_positional_only_parameter_is_param():
    """Rule 21: including positional-only"""
    assert shadowed_builtins("def f(abs, hash, /, other):\n    pass\n") == [(1, "abs", "param"), (1, "hash", "param")]


def test_rule22_keyword_only_parameter_is_param():
    """Rule 22: including [...] keyword-only"""
    assert shadowed_builtins("def f(other, *, abs, hash=1):\n    pass\n") == [(1, "abs", "param"), (1, "hash", "param")]


def test_rule23_star_args_name_is_param():
    """Rule 23: including [...] *args"""
    assert shadowed_builtins("def f(other, *abs):\n    pass\n") == [(1, "abs", "param")]
    assert shadowed_builtins("g = lambda *hash: 0\n") == [(1, "hash", "param")]


def test_rule24_double_star_kwargs_name_is_param():
    """Rule 24: including [...] and **kwargs names"""
    assert shadowed_builtins("def f(other, **abs):\n    pass\n") == [(1, "abs", "param")]
    assert shadowed_builtins("g = lambda **hash: 0\n") == [(1, "hash", "param")]


def test_rule26_name_of_an_async_def_is_def():
    """Rule 26: 'def' for the name of a [...] or async def"""
    assert shadowed_builtins("async def abs():\n    pass\n") == [(1, "abs", "def")]
    assert shadowed_builtins("x = 0\nasync def hash(y):\n    return y\n") == [(2, "hash", "def")]


def test_rule27_name_of_a_class_is_class():
    """Rule 27: 'class' for the name of a class"""
    assert shadowed_builtins("class abs:\n    pass\n") == [(1, "abs", "class")]
    assert shadowed_builtins("x = 0\nclass hash(Base):\n    y = 1\n") == [(2, "hash", "class")]


def test_rule32_target_of_an_async_for_is_for():
    """Rule 32: 'for' for every plain name in the target of a [...] or async for statement"""
    src = "async def f(stream):\n    async for abs in stream:\n        pass\n    async for key, hash in stream:\n        pass\n"
    assert shadowed_builtins(src) == [(2, "abs", "for"), (4, "hash", "for")]


def test_rule33_target_of_a_comprehension_is_for():
    """Rule 33: 'for' for every plain name in the target of a [...] or of a comprehension"""
    src = "a = [1 for abs in xs for other in ys]\nb = {1 for hash in xs}\n"
    assert shadowed_builtins(src) == [(1, "abs", "for"), (2, "hash", "for")]


def test_rule40_code_inside_a_class_is_inspected():
    """Rule 40: Code inside [...] classes [...] is inspected in the same way"""
    src = "class Box:\n    abs = 1\n    def size(self, hash):\n        return hash\n"
    assert shadowed_builtins(src) == [(2, "abs", "assign"), (3, "hash", "param")]


def test_rule44_equal_line_and_name_are_sorted_by_kind():
    """Rule 44: The result is sorted by ([...] kind)"""
    assert shadowed_builtins("for abs in xs: abs = 1\n") == [(1, "abs", "assign"), (1, "abs", "for")]
    assert shadowed_builtins("def max(max): max = 0\n") == [(1, "max", "assign"), (1, "max", "def"), (1, "max", "param")]


def test_rule46_has_shadowing_is_true_when_a_builtin_is_bound():
    """Rule 46: returns True when the list is not empty"""
    assert has_shadowing("def f(abs):\n    pass\n") is True
    assert has_shadowing("import os as hash\n") is True
