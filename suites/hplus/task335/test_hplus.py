import pytest

from src.solution import global_usage


def usage(*lines):
    return global_usage("\n".join(lines) + "\n")


def test_rule02_name_bound_by_augmented_assignment_is_module_level():
    """Rule 2: including augmented [...] assignment"""
    result = usage(
        "hits += 2",
        "def show():",
        "    return hits",
        "def reset():",
        "    global hits",
        "    hits = 0",
    )
    assert result["reads"] == ["hits"]
    assert result["writes"] == ["hits"]


def test_rule03_name_bound_by_annotated_assignment_with_a_value_is_module_level():
    """Rule 3: annotated assignment"""
    result = usage(
        "limit: int = 10",
        "ratio: float = 0.5",
        "def f():",
        "    return limit * ratio",
    )
    assert result["reads"] == ["limit", "ratio"]


def test_rule13_statements_inside_a_module_level_while_block_do_not_bind():
    """Rule 13: Statements nested inside a module-level [...] while [...] block do not bind module-level names"""
    result = usage(
        "n = 0",
        "while n < 3:",
        "    seen = n",
        "    import json",
        "    n += 1",
        "def f():",
        "    return seen, json, n",
    )
    assert result["reads"] == ["n"]


def test_rule15_statements_inside_a_module_level_with_block_do_not_bind():
    """Rule 15: Statements nested inside a module-level [...] with block do not bind module-level names"""
    result = usage(
        "base = 1",
        "with open('data.txt') as handle:",
        "    text = handle.read()",
        "    def parse():",
        "        pass",
        "def f():",
        "    return text, parse, base",
    )
    assert result["reads"] == ["base"]


def test_rule20_declarations_come_in_the_order_of_their_lines():
    """Rule 20: sorted by line"""
    result = usage(
        "def first():",
        "    global zed",
        "def second():",
        "    global alpha",
    )
    assert result["declarations"] == [(2, "global", "zed"), (4, "global", "alpha")]
    result = usage(
        "def outer():",
        "    def inner():",
        "        global deep",
        "    return inner",
        "def other():",
        "    global flat",
    )
    assert result["declarations"] == [(3, "global", "deep"), (6, "global", "flat")]


def test_rule22_writes_are_sorted_and_not_in_the_order_of_assignment():
    """Rule 22: writes is the sorted list"""
    result = usage(
        "zeta = beta = alpha = 0",
        "def f():",
        "    global zeta, beta",
        "    zeta = 1",
        "    beta = 2",
        "def g():",
        "    global alpha",
        "    alpha = 3",
    )
    assert result["writes"] == ["alpha", "beta", "zeta"]


def test_rule23_global_name_that_the_module_does_not_bind_is_not_a_write():
    """Rule 23: writes is the [...] list of module-level names"""
    result = usage(
        "known = 0",
        "def setup():",
        "    global known, cache",
        "    known = 1",
        "    cache = {}",
    )
    assert result["writes"] == ["known"]


def test_rule25_assignment_in_nested_blocks_of_the_function_is_a_write():
    """Rule 25: (in nested blocks at any depth"""
    result = usage(
        "flag = 0",
        "count = 0",
        "def f(items):",
        "    global flag, count",
        "    if items:",
        "        for item in items:",
        "            while item:",
        "                flag = 1",
        "                item = None",
        "    try:",
        "        pass",
        "    finally:",
        "        count = 2",
    )
    assert result["writes"] == ["count", "flag"]


def test_rule26_assignment_in_a_nested_function_is_not_a_write_of_the_outer_function():
    """Rule 26: but not in a nested function"""
    result = usage(
        "state = 0",
        "def outer():",
        "    global state",
        "    def inner():",
        "        state = 1",
        "        return state",
        "    return inner",
    )
    assert result["writes"] == []


def test_rule27_assignment_in_a_nested_class_is_not_a_write_of_the_function():
    """Rule 27: or class)"""
    result = usage(
        "state = 0",
        "def outer():",
        "    global state",
        "    class Holder:",
        "        state = 1",
        "    return Holder",
    )
    assert result["writes"] == []


def test_rule31_names_loaded_outside_every_function_are_not_reads():
    """Rule 31: loaded (ast.Load) inside a function body"""
    result = usage(
        "width = 3",
        "height = 4",
        "area = width * height",
        "print(area)",
        "def f():",
        "    return height",
    )
    assert result["reads"] == ["height"]


def test_rule32_parameters_of_every_kind_are_bound():
    """Rule 32: a name counts as bound in a function when it is a parameter"""
    result = usage(
        "a = b = c = d = e = 1",
        "def f(a, b=2, *c, d, **e):",
        "    return a, b, c, d, e",
    )
    assert result["reads"] == []


def test_rule33_name_assigned_in_the_function_is_bound():
    """Rule 33: is assigned"""
    result = usage(
        "p = q = r = 0",
        "def f():",
        "    p, q = 1, 2",
        "    r = p + q",
        "    return r",
    )
    assert result["reads"] == []


def test_rule34_target_of_a_for_loop_is_bound():
    """Rule 34: or used as a loop [...] target"""
    result = usage(
        "idx = row = col = 0",
        "def f(grid):",
        "    for idx in range(3):",
        "        pass",
        "    for row, col in grid:",
        "        pass",
        "    return idx, row, col",
    )
    assert result["reads"] == []


def test_rule35_target_after_as_of_a_with_statement_is_bound():
    """Rule 35: or with-as [...] target"""
    result = usage(
        "handle = None",
        "def f(path):",
        "    with open(path) as handle:",
        "        return handle.read()",
    )
    assert result["reads"] == []


def test_rule36_name_after_as_of_an_except_clause_is_bound():
    """Rule 36: or except-as target"""
    result = usage(
        "err = None",
        "def f():",
        "    try:",
        "        return 1",
        "    except ValueError as err:",
        "        return str(err)",
    )
    assert result["reads"] == []


def test_rule37_name_of_a_nested_function_is_bound():
    """Rule 37: is defined as a nested function"""
    result = usage(
        "def helper():",
        "    return 1",
        "def f():",
        "    def helper():",
        "        return 2",
        "    return helper()",
    )
    assert result["reads"] == []


def test_rule38_name_of_a_nested_class_is_bound():
    """Rule 38: is defined as a nested [...] or class"""
    result = usage(
        "class Point:",
        "    pass",
        "def f():",
        "    class Point:",
        "        pass",
        "    return Point()",
    )
    assert result["reads"] == []


def test_rule39_name_imported_in_the_function_is_bound():
    """Rule 39: is imported"""
    result = usage(
        "import os",
        "from json import dumps",
        "def f():",
        "    import os",
        "    from pickle import dumps",
        "    return os.sep, dumps",
    )
    assert result["reads"] == []


def test_rule40_name_declared_global_in_the_function_is_bound():
    """Rule 40: or is declared global [...] there"""
    result = usage(
        "total = 0",
        "def f():",
        "    global total",
        "    return total",
    )
    assert result["reads"] == []


def test_rule41_name_declared_nonlocal_in_the_function_is_bound():
    """Rule 41: is declared [...] nonlocal there"""
    result = usage(
        "total = 0",
        "def outer():",
        "    total = 1",
        "    def inner():",
        "        nonlocal total",
        "        return total",
        "    return inner",
    )
    assert result["reads"] == []


def test_rule42_builtin_name_that_the_module_binds_is_listed():
    """Rule 42: a builtin name is listed only when the module itself binds it at the top level (for example len = 5)"""
    result = usage(
        "max = 10",
        "id = 3",
        "def f(values):",
        "    return max, id, len(values), sorted(values)",
    )
    assert result["reads"] == ["id", "max"]


def test_rule43_names_bound_in_a_nested_function_are_not_reads_of_the_outer_function():
    """Rule 43: Names inside nested functions are analyzed for the nested function's own bindings"""
    result = usage(
        "y = 1",
        "z = 2",
        "def outer():",
        "    def inner(y):",
        "        z = y",
        "        return y + z",
        "    return inner",
    )
    assert result["reads"] == []


def test_rule44_comprehension_target_and_lambda_parameter_are_not_bound_in_the_function():
    """Rule 44: Comprehension targets and lambda parameters bind only inside that comprehension or lambda: they do not count as bound in the function"""
    result = usage(
        "item = 0",
        "key = 0",
        "def f(data):",
        "    squares = {item: item * item for item in data}",
        "    pick = lambda key: key + 1",
        "    return item, key, squares, pick",
    )
    assert result["reads"] == ["item", "key"]


def test_rule45_module_name_loaded_inside_a_comprehension_or_lambda_is_a_read():
    """Rule 45: a name loaded inside a comprehension or lambda is a read of the function"""
    result = usage(
        "scale = 2",
        "offset = 1",
        "def f(data):",
        "    return [v * scale for v in data]",
        "def g():",
        "    return lambda v: v + offset",
    )
    assert result["reads"] == ["offset", "scale"]


def test_rule46_load_of_a_comprehension_target_or_lambda_parameter_is_not_a_read():
    """Rule 46: unless it is such a target or parameter"""
    result = usage(
        "k = v = n = 0",
        "def f(table):",
        "    return {k: v for k, v in table.items()}",
        "def g():",
        "    return sorted([3, 1, 2], key=lambda n: -n)",
    )
    assert result["reads"] == []


def test_rule48_bytes_or_list_source_raises_type_error():
    """Rule 48: non-str source raises TypeError"""
    with pytest.raises(TypeError):
        global_usage(b"x = 1\n")
    with pytest.raises(TypeError):
        global_usage(["x = 1"])
