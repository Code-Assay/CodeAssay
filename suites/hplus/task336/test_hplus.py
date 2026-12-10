import pytest

from src.solution import string_concat_in_loops


def test_rule02_function_scope_is_tracked_apart_from_the_module():
    """Rule 2: separately as a scope"""
    uses_module_name = (
        "s = ''\n"
        "def f(xs):\n"
        "    for x in xs:\n"
        "        s += x\n"
    )
    assert string_concat_in_loops(uses_module_name) == []
    uses_function_name = (
        "def f():\n"
        "    s = ''\n"
        "for x in xs:\n"
        "    s += x\n"
    )
    assert string_concat_in_loops(uses_function_name) == []


def test_rule03_attribute_and_subscript_targets_are_not_tracked():
    """Rule 3: for each simple name"""
    attribute = (
        "class Box:\n"
        "    def fill(self, xs):\n"
        "        self.text = ''\n"
        "        for x in xs:\n"
        "            self.text += x\n"
    )
    assert string_concat_in_loops(attribute) == []
    subscript = (
        "parts = ['']\n"
        "for x in xs:\n"
        "    parts[0] += x\n"
    )
    assert string_concat_in_loops(subscript) == []


def test_rule05_fstring_binding_is_a_string_value():
    """Rule 5: an f-string"""
    source = (
        "label = f'{prefix}:'\n"
        "for part in parts:\n"
        "    label += part\n"
    )
    assert string_concat_in_loops(source) == [(3, "label")]
    source = (
        "def render(n):\n"
        "    msg = f'n={n}'\n"
        "    while go():\n"
        "        msg = msg + '.'\n"
    )
    assert string_concat_in_loops(source) == [(4, "msg")]


def test_rule06_str_call_binding_is_a_string_value():
    """Rule 6: a str(...) call"""
    source = (
        "total = str(count)\n"
        "for d in digits:\n"
        "    total += d\n"
    )
    assert string_concat_in_loops(source) == [(3, "total")]
    source = (
        "out = str()\n"
        "while more():\n"
        "    out = out + nxt()\n"
    )
    assert string_concat_in_loops(source) == [(3, "out")]


def test_rule11_name_in_a_list_target_is_not_a_string():
    """Rule 11: a name inside a [...] list [...] target"""
    source = (
        "s = ''\n"
        "for pair in pairs:\n"
        "    [s, n] = pair\n"
        "    s += 'x'\n"
    )
    assert string_concat_in_loops(source) == []


def test_rule12_name_in_a_starred_target_is_not_a_string():
    """Rule 12: or starred target"""
    source = (
        "s = ''\n"
        "for row in rows:\n"
        "    head, *s = row\n"
        "    s += 'x'\n"
    )
    assert string_concat_in_loops(source) == []
    source = (
        "t = ''\n"
        "for row in rows:\n"
        "    *t, last = row\n"
        "    t = t + 'x'\n"
    )
    assert string_concat_in_loops(source) == []


def test_rule13_with_as_target_is_not_a_string():
    """Rule 13: a with-as target"""
    source = (
        "t = ''\n"
        "for name in names:\n"
        "    with open(name) as t:\n"
        "        t += 'a'\n"
        "    t += 'b'\n"
    )
    assert string_concat_in_loops(source) == []


def test_rule14_except_as_target_is_not_a_string():
    """Rule 14: and an except-as target"""
    source = (
        "e = ''\n"
        "for x in xs:\n"
        "    try:\n"
        "        work(x)\n"
        "    except ValueError as e:\n"
        "        e += 'a'\n"
        "    e += 'b'\n"
    )
    assert string_concat_in_loops(source) == []


def test_rule16_concatenation_outside_a_loop_body_is_not_reported():
    """Rule 16: Inside a for or while loop body [...] report (line, name)"""
    source = (
        "s = ''\n"
        "if flag:\n"
        "    s += 'c'\n"
        "with lock:\n"
        "    s = s + 'd'\n"
    )
    assert string_concat_in_loops(source) == []
    source = (
        "def build(xs):\n"
        "    out = ''\n"
        "    for x in xs:\n"
        "        pass\n"
        "    out += 'end'\n"
        "    return out\n"
    )
    assert string_concat_in_loops(source) == []


def test_rule22_function_defined_in_a_loop_is_not_part_of_the_loop_body():
    """Rule 22: but not nested function [...] definitions"""
    source = (
        "s = ''\n"
        "for x in xs:\n"
        "    def helper(v):\n"
        "        s += v\n"
        "    s += x\n"
    )
    assert string_concat_in_loops(source) == [(5, "s")]


def test_rule23_class_defined_in_a_loop_is_not_part_of_the_loop_body():
    """Rule 23: or class definitions"""
    source = (
        "s = ''\n"
        "for x in xs:\n"
        "    class Row:\n"
        "        s += 'a'\n"
        "    s += x\n"
    )
    assert string_concat_in_loops(source) == [(5, "s")]


def test_rule26_plain_assignment_with_another_operator_is_not_reported():
    """Rule 26: with operator Add"""
    source = (
        "s = ''\n"
        "for x in xs:\n"
        "    s = s * 2\n"
    )
    assert string_concat_in_loops(source) == []
    source = (
        "fmt = '%s,'\n"
        "while cond:\n"
        "    fmt = fmt % 3\n"
    )
    assert string_concat_in_loops(source) == []


def test_rule27_plain_assignment_with_another_left_operand_is_not_reported():
    """Rule 27: whose left operand is the same name"""
    source = (
        "s = ''\n"
        "for x in xs:\n"
        "    s = x + s\n"
    )
    assert string_concat_in_loops(source) == []
    source = (
        "s = ''\n"
        "while cond:\n"
        "    s = x + '!'\n"
    )
    assert string_concat_in_loops(source) == []


def test_rule31_results_are_sorted_by_line_across_scopes():
    """Rule 31: Results are sorted by line"""
    source = (
        "def f(xs):\n"
        "    t = ''\n"
        "    for x in xs:\n"
        "        t += x\n"
        "s = ''\n"
        "for x in xs:\n"
        "    s += x\n"
    )
    assert string_concat_in_loops(source) == [(4, "t"), (7, "s")]


def test_rule32_reports_of_one_line_are_sorted_by_name():
    """Rule 32: then name"""
    source = (
        "b = ''\n"
        "a = ''\n"
        "for x in xs:\n"
        "    b += x; a += x\n"
    )
    assert string_concat_in_loops(source) == [(4, "a"), (4, "b")]


def test_rule34_bytes_source_raises_type_error():
    """Rule 34: non-str source raises TypeError"""
    for source in (b"", b"s = ''\nfor x in xs:\n    s += x\n"):
        with pytest.raises(TypeError):
            string_concat_in_loops(source)
