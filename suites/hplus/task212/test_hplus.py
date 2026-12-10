import pytest

from src.solution import long_functions


def test_rule03_async_def_is_reported():
    """Rule 3: or async def"""
    src = "async def pull(queue):\n    first = 1\n    second = 2\n    return first + second\n"
    assert long_functions(src, 2) == [("pull", 1, 3)]
    two = "def plain():\n    pass\n\n\nasync def wait_all(jobs):\n    done = []\n    todo = list(jobs)\n"
    assert long_functions(two, 1) == [("wait_all", 5, 2)]


def test_rule10_statements_inside_a_while_loop_are_counted():
    """Rule 10: such as [...] while"""
    src = "def drain(n):\n    while n:\n        n -= 1\n        print(n)\n    return n\n"
    # the while, the two statements inside it, and the return give 4
    assert long_functions(src, 3) == [("drain", 1, 4)]


def test_rule11_statements_inside_a_with_block_are_counted():
    """Rule 11: such as [...] with"""
    src = (
        "def load(path):\n"
        "    with open(path) as handle:\n"
        "        text = handle.read()\n"
        "        size = len(text)\n"
        "    return size\n"
    )
    # the with, the two statements inside it, and the return give 4
    assert long_functions(src, 3) == [("load", 1, 4)]


def test_rule13_statements_in_case_bodies_of_a_match_are_counted():
    """Rule 13: such as [...] or match [...] case bodies"""
    src = (
        "def pick(v):\n"
        "    match v:\n"
        "        case 1:\n"
        "            r = 'one'\n"
        "        case 2:\n"
        "            r = 'two'\n"
        "            v = 0\n"
        "        case _:\n"
        "            r = 'many'\n"
        "    return r\n"
    )
    # the match, the four statements in its case bodies, and the return give 6
    assert long_functions(src, 5) == [("pick", 1, 6)]


def test_rule18_body_of_nested_async_def_is_not_counted_for_the_enclosing_function():
    """Rule 18: A nested [...] async def [...] but the statements inside its body are not counted for the enclosing function"""
    src = (
        "def outer():\n"
        "    async def inner():\n"
        "        a = 1\n"
        "        b = 2\n"
        "        c = 3\n"
        "    return inner\n"
    )
    # outer: the async def and the return give 2
    assert [entry for entry in long_functions(src, 1) if entry[0] == "outer"] == [("outer", 1, 2)]


def test_rule19_body_of_nested_class_is_not_counted_for_the_enclosing_function():
    """Rule 19: A nested [...] or class statement [...] but the statements inside its body are not counted for the enclosing function"""
    src = (
        "def build():\n"
        "    class Local:\n"
        "        size = 3\n"
        "        limit = 4\n"
        "    return Local\n"
    )
    # build: the class statement and the return give 2
    assert [entry for entry in long_functions(src, 1) if entry[0] == "build"] == [("build", 1, 2)]


def test_rule22_string_expression_that_is_not_the_first_statement_counts():
    """Rule 22: meaning a string expression statement that is the first statement of the function body"""
    last = "def g(v):\n    v += 1\n    'later text'\n"
    assert long_functions(last, 1) == [("g", 1, 2)]
    inner = "def h(v):\n    if v:\n        'first in the if block'\n        v = 0\n    return v\n"
    # the if, the string expression, the assignment, and the return give 4
    assert long_functions(inner, 3) == [("h", 1, 4)]


def test_rule23_method_names_join_class_names_with_a_dot():
    """Rule 23: Qualified names join class names with a dot ('Outer.Inner.method' for methods)"""
    one = "class Shape:\n    def area(self):\n        w = 2\n        h = 3\n        return w * h\n"
    assert [entry[0] for entry in long_functions(one, 2)] == ["Shape.area"]
    nested = (
        "class A:\n"
        "    class B:\n"
        "        class C:\n"
        "            def run(self):\n"
        "                x = 1\n"
        "                return x\n"
    )
    assert [entry[0] for entry in long_functions(nested, 1)] == ["A.B.C.run"]


def test_rule27_invalid_source_raises_syntax_error():
    """Rule 27: Invalid source raises SyntaxError (the exception from ast.parse propagates)"""
    for source in ("def broken(:\n    pass\n", "value = = 1\n", "class :\n    pass\n"):
        with pytest.raises(SyntaxError):
            long_functions(source, 5)
