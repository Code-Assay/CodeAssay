from src.solution import unreachable


def _source(*lines):
    return "\n".join(lines) + "\n"


def test_rule05_async_def_body_is_a_block():
    """Rule 5: or async def body"""
    source = _source(
        "async def fetch(client):",
        "    return await client.get()",
        "    client.close()",
        "",
        "async def run(queue):",
        "    raise RuntimeError",
        "    queue.put(1)",
    )
    assert unreachable(source) == [3, 7]


def test_rule06_class_body_is_a_block():
    """Rule 6: a class body"""
    source = _source(
        "class Config:",
        "    raise NotImplementedError",
        "    debug = True",
        "    level = 2",
    )
    assert unreachable(source) == [3]
    nested = _source(
        "def make():",
        "    class Local:",
        "        raise RuntimeError",
        "        size = 1",
        "    return Local",
    )
    assert unreachable(nested) == [4]


def test_rule09_async_for_body_is_a_block():
    """Rule 9: the body [...] of [...] async for"""
    source = _source(
        "async def drain(stream):",
        "    async for item in stream:",
        "        continue",
        "        print(item)",
    )
    assert unreachable(source) == [4]


def test_rule10_while_body_is_a_block():
    """Rule 10: the body [...] of [...] while"""
    source = _source(
        "def poll(queue):",
        "    while queue:",
        "        return queue.pop()",
        "        queue.clear()",
    )
    assert unreachable(source) == [4]
    assert unreachable("while True:\n    continue\n    x = 1\n") == [3]


def test_rule12_with_body_is_a_block():
    """Rule 12: a with [...] body"""
    source = _source(
        "def load(path):",
        "    with open(path) as handle:",
        "        raise OSError",
        "        handle.read()",
    )
    assert unreachable(source) == [4]


def test_rule13_async_with_body_is_a_block():
    """Rule 13: or async with body"""
    source = _source(
        "async def send(session, data):",
        "    async with session:",
        "        return data",
        "        session.flush()",
    )
    assert unreachable(source) == [4]


def test_rule14_try_body_is_a_block():
    """Rule 14: the body [...] of try"""
    source = _source(
        "def parse(text):",
        "    try:",
        "        return int(text)",
        "        text = text.strip()",
        "    except ValueError:",
        "        pass",
    )
    assert unreachable(source) == [4]


def test_rule15_each_except_handler_is_a_block():
    """Rule 15: each except handler"""
    source = _source(
        "def convert(text):",
        "    try:",
        "        value = int(text)",
        "    except ValueError:",
        "        return None",
        "        value = 0",
        "    except TypeError:",
        "        raise",
        "        value = 1",
    )
    assert unreachable(source) == [6, 9]


def test_rule16_else_part_of_try_is_a_block():
    """Rule 16: the else part [...] of try"""
    source = _source(
        "def read(path):",
        "    try:",
        "        handle = open(path)",
        "    except OSError:",
        "        handle = None",
        "    else:",
        "        return handle",
        "        handle.close()",
    )
    assert unreachable(source) == [8]


def test_rule17_finally_part_of_try_is_a_block():
    """Rule 17: and the finally part of try"""
    source = _source(
        "def close(handle):",
        "    try:",
        "        handle.flush()",
        "    finally:",
        "        return None",
        "        handle.close()",
    )
    assert unreachable(source) == [6]


def test_rule18_each_case_body_of_match_is_a_block():
    """Rule 18: and each case body of match"""
    source = _source(
        "def describe(value):",
        "    match value:",
        "        case 0:",
        "            return 'zero'",
        "            value = 1",
        "        case str():",
        "            raise TypeError",
        "            value = 2",
        "        case _:",
        "            pass",
    )
    assert unreachable(source) == [5, 8]


def test_rule21_break_terminates_its_block():
    """Rule 21: A statement terminates its block when it is [...] break"""
    source = _source(
        "def first(items):",
        "    for item in items:",
        "        break",
        "        print(item)",
    )
    assert unreachable(source) == [4]
    assert unreachable("while True:\n    break\n    x = 1\n") == [3]


def test_rule26_try_statement_does_not_terminate_its_block():
    """Rule 26: try [...] never terminate a block by this rule"""
    source = _source(
        "def parse(text):",
        "    try:",
        "        return int(text)",
        "    except ValueError:",
        "        return 0",
        "    return -1",
    )
    assert unreachable(source) == []


def test_rule27_with_statement_does_not_terminate_its_block():
    """Rule 27: with [...] never terminate a block by this rule"""
    source = _source(
        "def first_line(path):",
        "    with open(path) as handle:",
        "        return handle.readline()",
        "    return None",
    )
    assert unreachable(source) == []


def test_rule28_match_statement_does_not_terminate_its_block():
    """Rule 28: and match statements never terminate a block by this rule"""
    source = _source(
        "def name(value):",
        "    match value:",
        "        case 1:",
        "            return 'one'",
        "        case _:",
        "            return 'other'",
        "    return 'none'",
    )
    assert unreachable(source) == []


def test_rule33_line_reported_by_two_blocks_appears_once():
    """Rule 33: and contains no duplicates"""
    source = _source(
        "def f(a):",
        "    return 0",
        "    if a: return 1; x = 2",
    )
    assert unreachable(source) == [3]
