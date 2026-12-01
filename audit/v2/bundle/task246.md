# task246: URL Template Expander

## Description

Implement expand(template: str, variables: dict) -> str, a subset of RFC 6570 URI templates. Text outside braces is copied unchanged. An expression is '{' + optional operator + a comma-separated list of variable names + '}'. Without an operator (simple expansion), each variable's value is converted with str() and percent-encoded as UTF-8, keeping only the unreserved characters A-Z, a-z, 0-9, '-', '.', '_', '~'; a list or tuple value expands to its items encoded the same way and joined by commas; the expanded variables are joined by commas; a variable that is missing from variables or whose value is None contributes nothing, and the commas between contributions are only those between present variables. The operator '+' (reserved expansion) works the same but additionally keeps the reserved characters ':/?#[]@!$&'()*+,;=' and existing percent-triplets '%XX' unencoded, with their hexadecimal digits written in uppercase. The operator '?' (form-style query expansion) produces '?' followed by 'name=value' pairs joined by '&', only for variables that are present and not None, each value encoded as in simple expansion; when no listed variable is present the expression expands to the empty string. Percent-encoding uses uppercase hexadecimal. Errors raise ValueError: an unbalanced '{' or '}', an empty expression '{}', an operator other than '+' and '?', an empty variable name, or a variable name containing characters other than ASCII letters, digits, and underscore (the whole name must match). Example: expand('/users/{id}{?page,sort}', {'id': 'a b', 'page': 2}) == '/users/a%20b?page=2' and expand('{+path}/x', {'path': '/a/b'}) == '/a/b/x'.

## Reference solution (src/solution.py)

```python
import re

_UNRESERVED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
_RESERVED = set(":/?#[]@!$&'()*+,;=")
_NAME = re.compile(r"^[A-Za-z0-9_]+$")
_TRIPLET = re.compile(r"%[0-9A-Fa-f]{2}")


def _encode(value, keep_reserved: bool) -> str:
    text = str(value)
    out = []
    i = 0
    while i < len(text):
        ch = text[i]
        if keep_reserved and ch == "%" and _TRIPLET.match(text, i):
            out.append(text[i:i + 3].upper())
            i += 3
            continue
        if ch in _UNRESERVED or (keep_reserved and ch in _RESERVED):
            out.append(ch)
        else:
            out.append("".join(f"%{b:02X}" for b in ch.encode("utf-8")))
        i += 1
    return "".join(out)


def _value(value, keep_reserved: bool) -> str:
    if isinstance(value, (list, tuple)):
        return ",".join(_encode(v, keep_reserved) for v in value)
    return _encode(value, keep_reserved)


def _expression(body: str, variables: dict) -> str:
    if body == "":
        raise ValueError("empty expression")
    op = ""
    if body[0] in "+?":
        op, body = body[0], body[1:]
    elif not body[0].isalnum() and body[0] != "_":
        raise ValueError(f"unsupported operator: {body[0]!r}")
    names = body.split(",")
    for name in names:
        if not _NAME.fullmatch(name):
            raise ValueError(f"invalid variable name: {name!r}")
    present = [(n, variables[n]) for n in names if variables.get(n) is not None]
    if op == "?":
        if not present:
            return ""
        return "?" + "&".join(f"{n}={_value(v, False)}" for n, v in present)
    return ",".join(_value(v, op == "+") for _, v in present)


def expand(template: str, variables: dict) -> str:
    if not isinstance(template, str):
        raise TypeError("template must be a str")
    out = []
    i = 0
    while i < len(template):
        ch = template[i]
        if ch == "{":
            close = template.find("}", i)
            if close < 0:
                raise ValueError("unbalanced '{'")
            out.append(_expression(template[i + 1:close], variables))
            i = close + 1
        elif ch == "}":
            raise ValueError("unbalanced '}'")
        else:
            out.append(ch)
            i += 1
    return "".join(out)
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import expand


def test_worked_examples():
    assert expand("/users/{id}{?page,sort}", {"id": "a b", "page": 2}) == "/users/a%20b?page=2"
    assert expand("{+path}/x", {"path": "/a/b"}) == "/a/b/x"


def test_simple_expansion_encodes_reserved_characters():
    assert expand("{v}", {"v": "a/b?c"}) == "a%2Fb%3Fc"


def test_unbalanced_braces_raise_value_error():
    with pytest.raises(ValueError):
        expand("/a/{id", {"id": 1})
    with pytest.raises(ValueError):
        expand("/a/id}", {"id": 1})


def test_multiple_variables_joined_by_commas_skipping_missing():
    assert expand("{a,b,c}", {"a": 1, "c": 3}) == "1,3"
    assert expand("{a,b}", {}) == ""


def test_list_values_join_with_commas():
    assert expand("{list}", {"list": ["red", "green blue"]}) == "red,green%20blue"


def test_empty_expression_and_bad_operator_raise_value_error():
    with pytest.raises(ValueError):
        expand("{}", {})
    with pytest.raises(ValueError):
        expand("{#frag}", {"frag": "x"})


def test_query_expansion_with_none_and_missing():
    assert expand("/p{?a,b,c}", {"a": None, "b": "x y", "c": 0}) == "/p?b=x%20y&c=0"
    assert expand("/p{?a}", {}) == "/p"


def test_invalid_variable_name_raises_value_error():
    with pytest.raises(ValueError):
        expand("{a-b}", {"a-b": 1})
    with pytest.raises(ValueError):
        expand("{a,}", {"a": 1})


def test_reserved_expansion_keeps_percent_triplets_and_encodes_others():
    assert expand("{+v}", {"v": "a%20b c"}) == "a%20b%20c"
    assert expand("{+v}", {"v": "50%"}) == "50%25"


def test_unicode_is_percent_encoded_as_utf8_uppercase():
    assert expand("{v}", {"v": "é"}) == "%C3%A9"
    assert expand("{+v}", {"v": "é/"}) == "%C3%A9/"


def test_literal_text_is_copied_and_unreserved_kept():
    assert expand("/a-b/{v}", {"v": "x.y_z~"}) == "/a-b/x.y_z~"


def test_non_str_template_raises_type_error():
    with pytest.raises(TypeError):
        expand(None, {})


def test_numbers_and_empty_string_values():
    assert expand("{n}", {"n": 3.5}) == "3.5"
    assert expand("{e}", {"e": ""}) == ""
    assert expand("{?e}", {"e": ""}) == "?e="


def test_variable_names_may_start_with_underscore():
    assert expand("{_x}", {"_x": 1}) == "1"
    assert expand("{+_p}", {"_p": "/a"}) == "/a"


def test_tuple_values_expand_like_lists():
    assert expand("{v}", {"v": ("a", "b c")}) == "a,b%20c"
    assert expand("{?v}", {"v": (1, 2)}) == "?v=1,2"


def test_newline_in_variable_name_raises_value_error():
    with pytest.raises(ValueError):
        expand("{a\n}", {"a\n": 1})
    with pytest.raises(ValueError):
        expand("{?a\n}", {"a\n": 1})


def test_kept_percent_triplets_are_uppercased():
    assert expand("{+v}", {"v": "a%2fb"}) == "a%2Fb"
```
