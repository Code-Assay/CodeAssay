import pytest

from src.solution import coverage_gaps


def _gap(name, total, covered, ratio, missing):
    return {"name": name, "total": total, "covered": covered, "ratio": ratio, "missing": missing}


def _executable(source):
    """The executable lines of the only function of source: its missing lines when no line was executed."""
    result = coverage_gaps(source, set(), 1.0)
    assert len(result) == 1
    return result[0]["missing"]


def test_rule03_async_def_is_inspected():
    """Rule 3: Every def and async def is inspected"""
    src = (
        "async def fetch(url):\n"
        "    data = await get(url)\n"
        "    return data\n"
    )
    assert coverage_gaps(src, set()) == [_gap("fetch", 2, 0, 0.0, [2, 3])]
    assert coverage_gaps(src, {2}) == [_gap("fetch", 2, 1, 0.5, [3])]


def test_rule05_methods_inside_a_class_are_inspected():
    """Rule 5: inside classes"""
    src = (
        "class Account:\n"
        "    def deposit(self, amount):\n"
        "        self.balance += amount\n"
        "        return self.balance\n"
        "\n"
        "    def close(self):\n"
        "        self.open = False\n"
    )
    result = coverage_gaps(src, {3}, 1.0)
    assert sorted(gap["missing"] for gap in result) == [[4], [7]]


def test_rule06_functions_inside_other_functions_are_inspected():
    """Rule 6: and inside other functions"""
    two_levels = (
        "def make_counter():\n"
        "    def bump(step):\n"
        "        total = step + 1\n"
        "        return total\n"
        "    return bump\n"
    )
    assert len(coverage_gaps(two_levels, set(), 1.0)) == 2
    three_levels = (
        "def a():\n"
        "    def b():\n"
        "        def c():\n"
        "            return 0\n"
        "        return c\n"
        "    return b\n"
    )
    assert len(coverage_gaps(three_levels, set(), 1.0)) == 3


def test_rule07_name_of_a_method_starts_with_the_class_names():
    """Rule 7: name is the qualified name that joins enclosing class [...] names [...] ('C.m' for a method"""
    one_class = (
        "class Account:\n"
        "    def deposit(self, amount):\n"
        "        return amount\n"
    )
    assert [gap["name"] for gap in coverage_gaps(one_class, set())] == ["Account.deposit"]
    class_in_class = (
        "class Shop:\n"
        "    class Cart:\n"
        "        def add(self, item):\n"
        "            return item\n"
    )
    assert [gap["name"] for gap in coverage_gaps(class_in_class, set())] == ["Shop.Cart.add"]


def test_rule08_name_of_a_nested_function_starts_with_the_function_names():
    """Rule 8: name is the qualified name that joins enclosing [...] function names [...] 'outer.inner' for a nested function)"""
    two_levels = (
        "def make_counter():\n"
        "    def bump(step):\n"
        "        return step + 1\n"
        "    return bump\n"
    )
    names = sorted(gap["name"] for gap in coverage_gaps(two_levels, set(), 1.0))
    assert names == ["make_counter", "make_counter.bump"]
    three_levels = (
        "def a():\n"
        "    def b():\n"
        "        def c():\n"
        "            return 0\n"
        "        return c\n"
        "    return b\n"
    )
    names = sorted(gap["name"] for gap in coverage_gaps(three_levels, set(), 1.0))
    assert names == ["a", "a.b", "a.b.c"]


def test_rule09_enclosing_names_are_joined_with_dots():
    """Rule 9: with dots"""
    function_in_method = (
        "class Repo:\n"
        "    def save(self):\n"
        "        def retry():\n"
        "            return 1\n"
        "        return retry\n"
    )
    names = sorted(gap["name"] for gap in coverage_gaps(function_in_method, set(), 1.0))
    assert names == ["Repo.save", "Repo.save.retry"]
    method_in_function = (
        "def build():\n"
        "    class Node:\n"
        "        def value(self):\n"
        "            return 0\n"
        "    return Node\n"
    )
    names = sorted(gap["name"] for gap in coverage_gaps(method_in_function, set(), 1.0))
    assert names == ["build", "build.Node.value"]


def test_rule16_statements_in_a_while_body_are_collected():
    """Rule 16: nested blocks (the bodies [...] of [...] while"""
    src = (
        "def drain(queue):\n"
        "    while queue:\n"
        "        item = queue.pop()\n"
        "        handle(item)\n"
        "    return None\n"
    )
    assert _executable(src) == [2, 3, 4, 5]


def test_rule17_statements_under_the_else_of_a_while_are_collected():
    """Rule 17: nested blocks ([...] else parts of [...] while"""
    src = (
        "def search(items):\n"
        "    i = 0\n"
        "    while i < len(items):\n"
        "        i += 1\n"
        "    else:\n"
        "        found = False\n"
        "        i = -1\n"
        "    return i\n"
    )
    assert _executable(src) == [2, 3, 4, 6, 7, 8]


def test_rule18_statements_in_a_with_body_are_collected():
    """Rule 18: nested blocks (the bodies [...] of [...] with"""
    src = (
        "def read_all(path):\n"
        "    with open(path) as handle:\n"
        "        text = handle.read()\n"
        "        size = len(text)\n"
        "    return text, size\n"
    )
    assert _executable(src) == [2, 3, 4, 5]


def test_rule20_statements_under_the_else_of_a_try_are_collected():
    """Rule 20: nested blocks ([...] else parts of [...] try"""
    src = (
        "def parse(text):\n"
        "    try:\n"
        "        value = int(text)\n"
        "    except ValueError:\n"
        "        value = None\n"
        "    else:\n"
        "        value += 1\n"
        "        text = ''\n"
        "    return value\n"
    )
    assert _executable(src) == [2, 3, 5, 7, 8, 9]


def test_rule21_statements_in_case_bodies_are_collected():
    """Rule 21: nested blocks (the bodies [...] of [...] match statements [...] and case bodies)"""
    src = (
        "def describe(code):\n"
        "    match code:\n"
        "        case 200:\n"
        "            label = 'ok'\n"
        "        case 404:\n"
        "            label = 'missing'\n"
        "            code = 0\n"
        "        case _:\n"
        "            label = 'other'\n"
        "    return label\n"
    )
    assert _executable(src) == [2, 4, 6, 7, 9, 10]


def test_rule26_while_line_counts():
    """Rule 26: so an [...] while [...] line counts because it starts a statement"""
    plain = (
        "def countdown(n):\n"
        "    while n > 0:\n"
        "        n -= 1\n"
        "    return n\n"
    )
    assert _executable(plain) == [2, 3, 4]
    while_in_for = (
        "def spin(rows):\n"
        "    for row in rows:\n"
        "        while row:\n"
        "            row.pop()\n"
        "    return rows\n"
    )
    assert _executable(while_in_for) == [2, 3, 4, 5]


def test_rule28_with_line_counts():
    """Rule 28: so an [...] or with line counts because it starts a statement"""
    src = (
        "def copy(source, target):\n"
        "    with open(source) as a:\n"
        "        with open(target, 'w') as b:\n"
        "            b.write(a.read())\n"
        "    return target\n"
    )
    assert _executable(src) == [2, 3, 4, 5]


def test_rule32_case_lines_do_not_count():
    """Rule 32: while [...] and case lines do not"""
    src = (
        "def kind(value):\n"
        "    match value:\n"
        "        case []:\n"
        "            return 'empty'\n"
        "        case [first, *rest] if rest:\n"
        "            return 'many'\n"
        "    return 'one'\n"
    )
    assert _executable(src) == [2, 4, 6, 7]


def test_rule37_string_expression_that_is_not_the_first_statement_counts():
    """Rule 37: (a string expression that is the first statement of the function body)"""
    second_statement = (
        "def f(x):\n"
        "    y = x + 1\n"
        "    'not a docstring'\n"
        "    return y\n"
    )
    assert _executable(second_statement) == [2, 3, 4]
    after_a_docstring = (
        "def g():\n"
        "    '''doc'''\n"
        "    'second string'\n"
        "    return 1\n"
    )
    assert _executable(after_a_docstring) == [3, 4]
    first_in_a_block = (
        "def h(x):\n"
        "    if x:\n"
        "        'first statement of the if body'\n"
        "    return x\n"
    )
    assert _executable(first_in_a_block) == [2, 3, 4]


def test_rule38_nested_def_counts_as_one_line_of_the_enclosing_function():
    """Rule 38: A nested def [...] statement counts as one line of the enclosing function"""
    src = (
        "def make_counter():\n"
        "    count = 0\n"
        "    def bump(step):\n"
        "        return count + step\n"
        "    return bump\n"
    )
    result = coverage_gaps(src, set(), 1.0)
    outer = [gap for gap in result if gap["name"] == "make_counter"]
    assert [(gap["total"], gap["missing"]) for gap in outer] == [(3, [2, 3, 5])]


def test_rule39_nested_class_counts_as_one_line_of_the_enclosing_function():
    """Rule 39: A nested [...] class statement counts as one line of the enclosing function"""
    src = (
        "def build():\n"
        "    class Node:\n"
        "        size = 0\n"
        "    return Node\n"
    )
    assert coverage_gaps(src, set(), 1.0) == [_gap("build", 2, 0, 0.0, [2, 4])]
    assert coverage_gaps(src, {2}, 1.0) == [_gap("build", 2, 1, 0.5, [4])]


def test_rule40_statements_of_a_nested_def_do_not_count_for_the_enclosing_function():
    """Rule 40: A nested def [...] but the statements inside it belong only to that nested definition"""
    src = (
        "def retry(times):\n"
        "    def attempt():\n"
        "        value = compute()\n"
        "        check(value)\n"
        "        return value\n"
        "    return attempt\n"
    )
    assert coverage_gaps(src, {3, 4, 5}) == [_gap("retry", 2, 0, 0.0, [2, 6])]


def test_rule41_statements_of_a_nested_class_do_not_count_for_the_enclosing_function():
    """Rule 41: A nested [...] class statement [...] but the statements inside it belong only to that nested definition"""
    src = (
        "def factory():\n"
        "    class Item:\n"
        "        kind = 'plain'\n"
        "        def label(self):\n"
        "            return self.kind\n"
        "    return Item\n"
    )
    result = coverage_gaps(src, set(), 1.0)
    outer = [gap for gap in result if gap["name"] == "factory"]
    assert [(gap["total"], gap["missing"]) for gap in outer] == [(2, [2, 6])]


def test_rule47_missing_lines_are_in_ascending_order():
    """Rule 47: missing is the sorted list"""
    lines_7_to_10 = (
        "import os\n"
        "import sys\n"
        "\n"
        "LIMIT = 10\n"
        "\n"
        "def late(x):\n"
        "    a = x + 1\n"
        "    b = a * 2\n"
        "    c = b - 3\n"
        "    return c\n"
    )
    assert coverage_gaps(lines_7_to_10, {10}, 1.0) == [_gap("late", 4, 1, 0.25, [7, 8, 9])]
    lines_15_to_17 = "\n" * 13 + (
        "def far():\n"
        "    a = 1\n"
        "    b = 2\n"
        "    return a + b\n"
    )
    assert coverage_gaps(lines_15_to_17, set(), 1.0) == [_gap("far", 3, 0, 0.0, [15, 16, 17])]


def test_rule48_function_without_executable_lines_is_never_reported():
    """Rule 48: A function with total 0 has ratio 1.0 and is never reported"""
    src = (
        "def placeholder():\n"
        "    '''Nothing here yet.\n"
        "\n"
        "    Still nothing.\n"
        "    '''\n"
    )
    assert coverage_gaps(src, set(), 1.0) == []
    assert coverage_gaps(src, set()) == []
    assert coverage_gaps(src, {1, 2}, 0.5) == []


def test_rule49_rounded_ratio_is_compared_with_threshold():
    """Rule 49: A function is reported when its rounded ratio"""
    three = "def f():\n    a = 1\n    b = 2\n    return a + b\n"
    # 2 of 3 lines: the ratio rounds up to 0.667, which is not below 0.667
    assert coverage_gaps(three, {2, 3}, 0.667) == []
    # 1 of 3 lines: the ratio rounds down to 0.333, which is below 0.3333
    assert coverage_gaps(three, {2}, 0.3333) == [_gap("f", 3, 1, 0.333, [3, 4])]


def test_rule51_result_is_ordered_by_ratio():
    """Rule 51: The result is sorted by ratio"""
    src = (
        "def a_first():\n"
        "    x = 1\n"
        "    y = 2\n"
        "    return x + y\n"
        "\n"
        "def b_second():\n"
        "    return 0\n"
        "\n"
        "def c_third():\n"
        "    p = 1\n"
        "    return p\n"
    )
    result = coverage_gaps(src, {2, 3, 10}, 1.0)
    assert [gap["name"] for gap in result] == ["b_second", "c_third", "a_first"]
    assert [gap["ratio"] for gap in result] == [0.0, 0.5, 0.667]


def test_rule52_lower_ratio_comes_first():
    """Rule 52: sorted by ratio ascending"""
    src = (
        "def alpha():\n"
        "    return 1\n"
        "\n"
        "def beta():\n"
        "    x = 2\n"
        "    return x\n"
    )
    result = coverage_gaps(src, {5}, 1.0)
    assert [(gap["name"], gap["ratio"]) for gap in result] == [("alpha", 0.0), ("beta", 0.5)]


def test_rule53_equal_ratios_are_ordered_by_name():
    """Rule 53: and then by name"""
    src = (
        "def pear():\n"
        "    return 1\n"
        "\n"
        "def apple():\n"
        "    return 2\n"
        "\n"
        "def mango():\n"
        "    return 3\n"
    )
    assert [gap["name"] for gap in coverage_gaps(src, set())] == ["apple", "mango", "pear"]


def test_rule54_threshold_outside_zero_to_one_raises_value_error():
    """Rule 54: threshold outside the [...] interval [0, 1] raises ValueError"""
    src = "def f():\n    return 1\n"
    for bad in (1.5, -0.001, 2, -3):
        with pytest.raises(ValueError):
            coverage_gaps(src, set(), bad)
