import pytest

from src.solution import find_bare_excepts


def test_rule02_deeper_handler_on_earlier_line_comes_first():
    """Rule 2: returns the sorted-ascending list"""
    in_function_then_module = (
        "def load():\n"
        "    try:\n"
        "        fetch()\n"
        "    except:\n"
        "        pass\n"
        "try:\n"
        "    start()\n"
        "except:\n"
        "    pass\n"
    )
    assert find_bare_excepts(in_function_then_module) == [4, 8]
    in_loop_then_module = (
        "for job in jobs:\n"
        "    for step in job:\n"
        "        try:\n"
        "            step()\n"
        "        except:\n"
        "            pass\n"
        "try:\n"
        "    finish()\n"
        "except:\n"
        "    pass\n"
    )
    assert find_bare_excepts(in_loop_then_module) == [5, 9]


def test_rule07_handler_with_as_name_is_not_reported():
    """Rule 7: and `except OSError as e:` are all fine and are never reported"""
    only_named = (
        "try:\n"
        "    fetch()\n"
        "except KeyError as err:\n"
        "    log(err)\n"
    )
    assert find_bare_excepts(only_named) == []
    named_then_bare = (
        "try:\n"
        "    fetch()\n"
        "except LookupError as problem:\n"
        "    log(problem)\n"
        "except:\n"
        "    pass\n"
    )
    assert find_bare_excepts(named_then_bare) == [5]


def test_rule08_bare_handler_inside_function_body():
    """Rule 8: Every except handler in the module is inspected, including handlers in try statements nested inside functions"""
    direct = (
        "def load(path):\n"
        "    try:\n"
        "        return read(path)\n"
        "    except:\n"
        "        return None\n"
    )
    assert find_bare_excepts(direct) == [4]
    function_in_function = (
        "def outer():\n"
        "    def inner():\n"
        "        try:\n"
        "            work()\n"
        "        except:\n"
        "            pass\n"
        "    return inner\n"
    )
    assert find_bare_excepts(function_in_function) == [5]


def test_rule09_bare_handler_inside_class():
    """Rule 9: including handlers in try statements nested inside [...] classes"""
    class_body = (
        "class Loader:\n"
        "    try:\n"
        "        import json\n"
        "    except:\n"
        "        json = None\n"
    )
    assert find_bare_excepts(class_body) == [4]
    method = (
        "class Worker:\n"
        "    def run(self):\n"
        "        try:\n"
        "            self.step()\n"
        "        except:\n"
        "            self.failed = True\n"
    )
    assert find_bare_excepts(method) == [5]


def test_rule10_bare_handler_inside_loop():
    """Rule 10: including handlers in try statements nested inside [...] loops"""
    while_loop = (
        "while True:\n"
        "    try:\n"
        "        step()\n"
        "    except:\n"
        "        break\n"
    )
    assert find_bare_excepts(while_loop) == [4]
    for_loop = (
        "for item in queue:\n"
        "    try:\n"
        "        handle(item)\n"
        "    except KeyError:\n"
        "        pass\n"
        "    except:\n"
        "        raise\n"
    )
    assert find_bare_excepts(for_loop) == [6]


def test_rule11_bare_handler_inside_with_block():
    """Rule 11: including handlers in try statements nested inside [...] with-blocks"""
    one_with = (
        "with open(name) as fh:\n"
        "    try:\n"
        "        data = fh.read()\n"
        "    except:\n"
        "        data = ''\n"
    )
    assert find_bare_excepts(one_with) == [4]
    with_in_with = (
        "with lock:\n"
        "    with pool as p:\n"
        "        try:\n"
        "            p.run()\n"
        "        except:\n"
        "            pass\n"
    )
    assert find_bare_excepts(with_in_with) == [5]


def test_rule12_bare_handler_of_try_inside_another_try():
    """Rule 12: including handlers in try statements nested inside [...] and other try statements"""
    in_try_body = (
        "try:\n"
        "    try:\n"
        "        first()\n"
        "    except:\n"
        "        second()\n"
        "except ValueError:\n"
        "    third()\n"
    )
    assert find_bare_excepts(in_try_body) == [4]
    in_handler_body = (
        "try:\n"
        "    first()\n"
        "except ValueError:\n"
        "    try:\n"
        "        second()\n"
        "    except:\n"
        "        third()\n"
    )
    assert find_bare_excepts(in_handler_body) == [6]
    in_finally_body = (
        "try:\n"
        "    first()\n"
        "finally:\n"
        "    try:\n"
        "        second()\n"
        "    except:\n"
        "        third()\n"
    )
    assert find_bare_excepts(in_finally_body) == [6]


def test_rule16_invalid_python_raises_value_error():
    """Rule 16: Raise ValueError if source is not valid Python (ast.parse raises SyntaxError)"""
    with pytest.raises(ValueError):
        find_bare_excepts("def broken(:\n    pass\n")
    with pytest.raises(ValueError):
        find_bare_excepts("x = = 1\n")


def test_rule17_worked_example():
    r"""Rule 17: Example: find_bare_excepts('try:\n    risky()\nexcept ValueError:\n    pass\nexcept:\n    pass') -> [5] because only the handler on line 5 is bare"""
    assert find_bare_excepts('try:\n    risky()\nexcept ValueError:\n    pass\nexcept:\n    pass') == [5]
