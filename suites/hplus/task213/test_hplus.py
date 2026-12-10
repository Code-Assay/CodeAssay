from src.solution import functions_over, max_nesting


def test_rule01_max_nesting_returns_dict_of_str_to_int():
    """Rule 1: max_nesting(source: str) -> dict[str, int]"""
    src = "def a():\n    return 1\n\ndef b(x):\n    while x:\n        x -= 1\n"
    result = max_nesting(src)
    assert isinstance(result, dict)
    assert len(result) == 2
    for name, depth in result.items():
        assert isinstance(name, str)
        assert isinstance(depth, int)


def test_rule02_functions_nested_in_functions_are_not_reported():
    """Rule 2: returns a dict that maps the name of every function defined directly in the module body"""
    src = (
        "def top(n):\n"
        "    def helper(m):\n"
        "        return m\n"
        "    for i in range(n):\n"
        "        def looped():\n"
        "            return i\n"
        "    return helper\n"
        "\n"
        "def other():\n"
        "    async def waiter():\n"
        "        return 0\n"
        "    return waiter\n"
    )
    assert set(max_nesting(src)) == {"top", "other"}


def test_rule06_keys_follow_the_order_of_the_def_lines():
    """Rule 6: with keys in the order of the def lines"""
    src = (
        "def walk(x):\n"
        "    return x\n"
        "\n"
        "async def apply(x):\n"
        "    if x:\n"
        "        pass\n"
        "\n"
        "def main():\n"
        "    return 0\n"
        "\n"
        "def build(x):\n"
        "    while x:\n"
        "        x -= 1\n"
    )
    assert list(max_nesting(src)) == ["walk", "apply", "main", "build"]


def test_rule12_body_of_with_adds_one_level():
    """Rule 12: The bodies of [...] with [...] statements add one level"""
    src = (
        "def read(path):\n"
        "    with open(path) as fh:\n"
        "        data = fh.read()\n"
        "    return data\n"
        "\n"
        "def copy(a, b):\n"
        "    with open(a) as src:\n"
        "        with open(b, 'w') as dst:\n"
        "            dst.write(src.read())\n"
    )
    assert max_nesting(src) == {"read": 1, "copy": 2}


def test_rule14_body_of_try_adds_one_level():
    """Rule 14: The bodies of [...] try [...] statements add one level"""
    src = (
        "def f(x):\n"
        "    try:\n"
        "        if x:\n"
        "            return 1\n"
        "    except ValueError:\n"
        "        pass\n"
        "    return 0\n"
        "\n"
        "def g(n):\n"
        "    try:\n"
        "        while n:\n"
        "            n -= 1\n"
        "    finally:\n"
        "        pass\n"
    )
    assert max_nesting(src) == {"f": 2, "g": 2}


def test_rule18_finally_part_is_one_level_deeper():
    """Rule 18: every statement inside [...] the finally part [...] is one level deeper than the statement itself"""
    src = (
        "def f(res):\n"
        "    try:\n"
        "        res.use()\n"
        "    finally:\n"
        "        if res:\n"
        "            res.close()\n"
        "\n"
        "def g(items):\n"
        "    try:\n"
        "        pass\n"
        "    except KeyError:\n"
        "        pass\n"
        "    finally:\n"
        "        for item in items:\n"
        "            item.close()\n"
    )
    assert max_nesting(src) == {"f": 2, "g": 2}


def test_rule19_elif_stays_at_the_level_of_the_outer_if():
    """Rule 19: An if statement that is [...] in the else part of another if (which is how elif is represented in the ast) stays at the level of that outer if, so an elif chain does not add levels"""
    src = (
        "def grade(x):\n"
        "    if x > 3:\n"
        "        return 'a'\n"
        "    elif x > 2:\n"
        "        return 'b'\n"
        "    elif x > 1:\n"
        "        return 'c'\n"
        "    elif x > 0:\n"
        "        for _ in range(x):\n"
        "            pass\n"
        "    return 'd'\n"
        "\n"
        "def pick(x, y):\n"
        "    if x:\n"
        "        pass\n"
        "    else:\n"
        "        if y:\n"
        "            pass\n"
    )
    assert max_nesting(src) == {"grade": 2, "pick": 1}


def test_rule20_if_with_other_statements_in_an_else_part_is_one_level_deeper():
    """Rule 20: that is the only statement in the else part"""
    src = (
        "def f(a, b):\n"
        "    if a:\n"
        "        pass\n"
        "    else:\n"
        "        if b:\n"
        "            pass\n"
        "        a = b\n"
        "\n"
        "def g(a, b):\n"
        "    if a:\n"
        "        pass\n"
        "    else:\n"
        "        a = b\n"
        "        if b:\n"
        "            pass\n"
    )
    assert max_nesting(src) == {"f": 2, "g": 2}


def test_rule22_nested_async_def_does_not_add_a_level():
    """Rule 22: A nested [...] async def [...] statement does not add a level"""
    src = (
        "def outer(xs):\n"
        "    async def inner():\n"
        "        for x in xs:\n"
        "            pass\n"
        "    return inner\n"
        "\n"
        "async def top(xs):\n"
        "    if xs:\n"
        "        async def inner():\n"
        "            return xs\n"
        "        return inner\n"
    )
    assert max_nesting(src) == {"outer": 1, "top": 1}


def test_rule26_depth_equal_to_limit_is_not_over():
    """Rule 26: returns the names of the top-level functions whose depth is strictly greater than limit"""
    src = (
        "def deep(x):\n"
        "    for a in x:\n"
        "        for b in a:\n"
        "            if b:\n"
        "                pass\n"
        "\n"
        "def mid(x):\n"
        "    while x:\n"
        "        x -= 1\n"
        "\n"
        "def flat(x):\n"
        "    return x\n"
    )
    assert sorted(functions_over(src, 3)) == []
    assert sorted(functions_over(src, 2)) == ["deep"]
    assert sorted(functions_over(src, 1)) == ["deep"]
    assert sorted(functions_over(src, 0)) == ["deep", "mid"]
    assert sorted(functions_over(src, -1)) == ["deep", "flat", "mid"]


def test_rule27_names_are_sorted_alphabetically():
    """Rule 27: sorted alphabetically"""
    src = (
        "def walk(x):\n"
        "    if x:\n"
        "        pass\n"
        "\n"
        "def build(x):\n"
        "    if x:\n"
        "        pass\n"
        "\n"
        "def merge(x):\n"
        "    if x:\n"
        "        pass\n"
        "\n"
        "def apply(x):\n"
        "    if x:\n"
        "        pass\n"
    )
    assert list(functions_over(src, 0)) == ["apply", "build", "merge", "walk"]
