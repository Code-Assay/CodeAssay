# task275: TOML Subset Parser

## Description

Implement class TomlError(ValueError) and parse_toml(text: str) -> dict for this subset of TOML without using tomllib. Lines are processed in order; a '#' outside a string starts a comment; blank lines are ignored. A table header '[a.b]' selects the nested dict a -> b for the following keys, creating intermediate dicts; a key line 'key = value' assigns into the current table, where key is a bare key of letters, digits, '-', and '_', or a dotted key 'a.b' that nests. Values: a basic string in double quotes with the escapes \\, \", \n, and \t (any other backslash sequence is kept as the two characters); a literal string in single quotes with no escapes; an integer with optional sign and underscores between digits; a float with a decimal point or an exponent; true or false; an array in square brackets of scalars of one kind, which may span several lines and may end with a trailing comma; commas and square brackets inside the strings of an array are part of the strings. Errors raise TomlError with the 1-based line number in the message: a key defined twice, a table header repeated, a line without '=', an unterminated string, a value that matches no form, an array mixing kinds (int and float count as different kinds), and an unterminated array at end of text. Example: parse_toml('[server]\nhost = "h"\nports = [80, 443]\n') == {'server': {'host': 'h', 'ports': [80, 443]}}.

## Reference solution (src/solution.py)

```python
import re

_INT = re.compile(r"^[+-]?\d+(?:_\d+)*$")
_FLOAT = re.compile(r"^[+-]?(?:\d+(?:_\d+)*)(?:\.\d+(?:_\d+)*)?(?:[eE][+-]?\d+)?$")
_KEY = re.compile(r"^[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*$")


class TomlError(ValueError):
    """A parse error with the line number in the message."""


def _strip_comment(line: str) -> str:
    quote = None
    escaped = False
    for i, ch in enumerate(line):
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\" and quote == '"':
                escaped = True
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#":
            return line[:i]
    return line


def _scalar(raw: str, n: int):
    raw = raw.strip()
    if raw.startswith('"'):
        if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
            raise TomlError(f"line {n}: unterminated string")
        body = raw[1:-1]
        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
    if raw.startswith("'"):
        if len(raw) < 2 or not raw.endswith("'"):
            raise TomlError(f"line {n}: unterminated string")
        return raw[1:-1]
    if raw in ("true", "false"):
        return raw == "true"
    if _INT.match(raw):
        return int(raw.replace("_", ""))
    if _FLOAT.match(raw) and ("." in raw or "e" in raw or "E" in raw):
        return float(raw.replace("_", ""))
    raise TomlError(f"line {n}: unrecognized value {raw!r}")


def _split_items(body: str, n: int) -> list:
    """Split an array body on commas that are outside strings."""
    items, current, quote, escaped = [], [], None, False
    for ch in body:
        if quote:
            current.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\" and quote == '"':
                escaped = True
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
            current.append(ch)
        elif ch == ",":
            items.append("".join(current))
            current = []
        else:
            current.append(ch)
    if quote:
        raise TomlError(f"line {n}: unterminated string")
    items.append("".join(current))
    return [s.strip() for s in items]


def _closes_array(raw: str) -> bool:
    """True when a ']' appears outside every string in raw."""
    quote, escaped = None, False
    for ch in raw:
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\" and quote == '"':
                escaped = True
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "]":
            return True
    return False


def _array(raw: str, n: int) -> list:
    items = _split_items(raw.strip()[1:-1], n)
    if items and items[-1] == "":
        items.pop()
    values = [_scalar(item, n) for item in items if item != ""]
    kinds = {type(v) for v in values}
    if len(kinds) > 1:
        raise TomlError(f"line {n}: mixed types in array")
    return values


def _assign(table: dict, dotted: str, value, n: int) -> None:
    parts = dotted.split(".")
    for part in parts[:-1]:
        table = table.setdefault(part, {})
        if not isinstance(table, dict):
            raise TomlError(f"line {n}: key {part!r} is not a table")
    if parts[-1] in table:
        raise TomlError(f"line {n}: duplicate key {parts[-1]!r}")
    table[parts[-1]] = value


def parse_toml(text: str) -> dict:
    root: dict = {}
    current = root
    seen_tables: set = set()
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        n = i + 1
        line = _strip_comment(lines[i]).strip()
        if not line:
            i += 1
            continue
        if line.startswith("["):
            name = line[1:-1].strip() if line.endswith("]") else None
            if not name or not _KEY.match(name):
                raise TomlError(f"line {n}: bad table header")
            if name in seen_tables:
                raise TomlError(f"line {n}: table {name!r} defined twice")
            seen_tables.add(name)
            current = root
            for part in name.split("."):
                current = current.setdefault(part, {})
            i += 1
            continue
        key, sep, raw = line.partition("=")
        key = key.strip()
        if not sep or not _KEY.match(key):
            raise TomlError(f"line {n}: expected 'key = value'")
        raw = raw.strip()
        if raw.startswith("["):
            start = n
            while not _closes_array(raw):
                i += 1
                if i >= len(lines):
                    raise TomlError(f"line {start}: unterminated array")
                raw += " " + _strip_comment(lines[i]).strip()
            value = _array(raw, start)
        else:
            value = _scalar(raw, n)
        _assign(current, key, value, n)
        i += 1
    return root
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import TomlError, parse_toml


def test_worked_example():
    assert parse_toml('[server]\nhost = "h"\nports = [80, 443]\n') == {"server": {"host": "h", "ports": [80, 443]}}


def test_scalars_of_every_kind():
    text = 'a = 1\nb = -2_000\nc = 3.5\nd = 1e3\ne = true\nf = false\ng = \'lit\\n\'\n'
    assert parse_toml(text) == {"a": 1, "b": -2000, "c": 3.5, "d": 1000.0, "e": True, "f": False, "g": "lit\\n"}


def test_duplicate_key_raises_with_line_number():
    with pytest.raises(TomlError) as info:
        parse_toml("a = 1\na = 2\n")
    assert "line 2" in str(info.value)


def test_escapes_in_basic_strings_and_comments():
    text = 's = "a\\"b\\\\c\\n\\t#notcomment" # real comment\n'
    assert parse_toml(text) == {"s": 'a"b\\c\n\t#notcomment'}


def test_dotted_keys_and_nested_tables():
    text = "a.b = 1\n[x.y]\nz = 2\n[x]\nw = 3\n"
    assert parse_toml(text) == {"a": {"b": 1}, "x": {"y": {"z": 2}, "w": 3}}


def test_missing_equals_and_unterminated_string():
    with pytest.raises(TomlError) as info:
        parse_toml("just text\n")
    assert "line 1" in str(info.value)
    with pytest.raises(TomlError):
        parse_toml('s = "open\n')
    with pytest.raises(TomlError):
        parse_toml("s = 'open\n")


def test_multiline_array_with_trailing_comma():
    text = "xs = [\n  1,\n  2, # two\n  3,\n]\nafter = 'ok'\n"
    assert parse_toml(text) == {"xs": [1, 2, 3], "after": "ok"}


def test_mixed_array_and_unterminated_array_raise():
    with pytest.raises(TomlError):
        parse_toml("xs = [1, 2.0]\n")
    with pytest.raises(TomlError):
        parse_toml('xs = [1, "a"]\n')
    with pytest.raises(TomlError) as info:
        parse_toml("xs = [1,\n 2\n")
    assert "line 1" in str(info.value)


def test_empty_text_and_only_comments():
    assert parse_toml("") == {}
    assert parse_toml("# c\n\n   # d\n") == {}


def test_repeated_table_header_raises():
    with pytest.raises(TomlError) as info:
        parse_toml("[a]\nx = 1\n[a]\ny = 2\n")
    assert "line 3" in str(info.value)


def test_unrecognized_value_raises():
    for bad in ("v = yes\n", "v = 1.2.3\n", "v = 1__0\n", "v = @\n"):
        with pytest.raises(TomlError):
            parse_toml(bad)


def test_empty_array_and_string_array():
    assert parse_toml("e = []\ns = ['a', \"b\"]\n") == {"e": [], "s": ["a", "b"]}


def test_int_and_float_are_different_kinds_but_plain_ints_stay_int():
    assert parse_toml("v = 10\nw = 10.0\n") == {"v": 10, "w": 10.0}
    assert isinstance(parse_toml("v = 10\n")["v"], int)


def test_empty_strings_and_escape_edge_cases():
    assert parse_toml('a = "" # comment') == {"a": ""}
    assert parse_toml("b = ''") == {"b": ""}
    assert parse_toml('c = "x\\\\"') == {"c": "x\\"}
    assert parse_toml('d = "a\\qb"') == {"d": "a\\qb"}
    with pytest.raises(TomlError):
        parse_toml('e = "a\\"')


def test_blank_lines_do_not_swallow_the_next_line():
    assert parse_toml("a = 1\n\nb = 2\n\n\nc = 3\n") == {"a": 1, "b": 2, "c": 3}


def test_bad_headers_and_keys_raise_toml_error():
    with pytest.raises(TomlError):
        parse_toml("[abc")
    with pytest.raises(TomlError):
        parse_toml("[bad name]")
    with pytest.raises(TomlError):
        parse_toml("bad key = 1")
    with pytest.raises(TomlError):
        parse_toml("justakey")


def test_commas_and_brackets_inside_array_strings():
    assert parse_toml('x = ["a,b", "c]d"]') == {"x": ["a,b", "c]d"]}
    assert parse_toml("y = [\n  'p,q',\n  ']',\n]\n") == {"y": ["p,q", "]"]}
    with pytest.raises(TomlError):
        parse_toml('z = ["a,b]')


def test_escaped_quotes_and_mixed_quotes_inside_array_strings():
    assert parse_toml('x = ["a\\"b]", \'c"d\']') == {"x": ['a"b]', 'c"d']}
    assert parse_toml("y = [\n  \"p\\\\\",\n  'q]',\n]") == {"y": ["p\\", "q]"]}
```
