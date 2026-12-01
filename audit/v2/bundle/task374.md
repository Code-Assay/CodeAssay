# task374: HTTP Header Field Parser

## Description

Implement parse_headers(raw: bytes) -> list[tuple[str, str]], get_header(headers: list[tuple[str, str]], name: str) -> str | None, get_all(headers: list[tuple[str, str]], name: str) -> list[str], and combine(headers: list[tuple[str, str]]) -> dict[str, str | list[str]]. parse_headers decodes raw as latin-1 and parses an HTTP/1.1 header block: every line ends in CRLF and the block is terminated by an empty line, so a block with at least one field contains a CRLF followed directly by another CRLF, and a block with no fields is just the terminating CRLF; anything after the terminating empty line is ignored. It returns (name, value) pairs in order, where the name is the text before the first colon with surrounding whitespace removed and lowercased, and the value is the text after the first colon with surrounding whitespace removed. A line that starts with a space or a tab is an obsolete line fold: its stripped text is appended to the value of the previous header field, joined by a single space. It raises ValueError when the terminating empty line is missing, when a line has no colon, when a fold line appears before any header field, when a line contains a bare CR or LF, or when a name, after the surrounding whitespace has been removed, is empty or contains a character that is not an HTTP token character (letters, digits, and the characters ! # $ % & ' * + - . ^ _ ` | ~), so a name containing whitespace raises ValueError. A block that starts with the terminating empty line returns an empty list. get_header returns the value of the first pair whose name equals name case-insensitively, or None when there is none. get_all returns the values of all such pairs in order. combine returns a dict keyed by lowercased name: repeated names are joined with ', ' in order, except that the key 'set-cookie' always holds a list of its values, even when there is only one. Example: parse_headers(b'Host: a\r\nX-Long: one\r\n two\r\n\r\n') == [('host', 'a'), ('x-long', 'one two')].

## Reference solution (src/solution.py)

```python
import re

_TOKEN = re.compile(r"^[!#$%&'*+\-.^_`|~0-9A-Za-z]+$")


def parse_headers(raw: bytes) -> list[tuple[str, str]]:
    text = raw.decode("latin-1")
    if text.startswith("\r\n"):
        return []
    end = text.find("\r\n\r\n")
    if end < 0:
        raise ValueError("header block is not terminated by an empty line")
    headers: list[tuple[str, str]] = []
    for line in text[:end].split("\r\n"):
        if "\r" in line or "\n" in line:
            raise ValueError("bare CR or LF inside a header line")
        if line[:1] in (" ", "\t"):
            if not headers:
                raise ValueError("line fold before any header field")
            name, value = headers[-1]
            headers[-1] = (name, value + " " + line.strip())
            continue
        if ":" not in line:
            raise ValueError(f"header line without a colon: {line!r}")
        name, value = line.split(":", 1)
        name = name.strip()
        if not _TOKEN.match(name):
            raise ValueError(f"invalid header name: {name!r}")
        headers.append((name.lower(), value.strip()))
    return headers


def get_header(headers: list[tuple[str, str]], name: str) -> str | None:
    wanted = name.lower()
    for key, value in headers:
        if key.lower() == wanted:
            return value
    return None


def get_all(headers: list[tuple[str, str]], name: str) -> list[str]:
    wanted = name.lower()
    return [value for key, value in headers if key.lower() == wanted]


def combine(headers: list[tuple[str, str]]) -> dict[str, str | list[str]]:
    result: dict[str, str | list[str]] = {}
    for key, value in headers:
        key = key.lower()
        if key == "set-cookie":
            result.setdefault(key, []).append(value)
        elif key in result:
            result[key] = result[key] + ", " + value
        else:
            result[key] = value
    return result
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import combine, get_all, get_header, parse_headers


def test_example_from_description():
    raw = b"Host: a\r\nX-Long: one\r\n two\r\n\r\n"
    assert parse_headers(raw) == [("host", "a"), ("x-long", "one two")]


def test_repeated_names_are_kept_in_order_and_combined():
    headers = parse_headers(b"Accept: a\r\nX-Other: 1\r\naccept: b\r\n\r\n")
    assert headers == [("accept", "a"), ("x-other", "1"), ("accept", "b")]
    assert get_header(headers, "ACCEPT") == "a"
    assert get_all(headers, "Accept") == ["a", "b"]
    assert combine(headers) == {"accept": "a, b", "x-other": "1"}


def test_missing_terminating_empty_line_raises_value_error():
    with pytest.raises(ValueError):
        parse_headers(b"Host: a\r\n")
    with pytest.raises(ValueError):
        parse_headers(b"Host: a")


def test_empty_block_returns_empty_list():
    assert parse_headers(b"\r\n") == []
    assert parse_headers(b"\r\nignored body") == []


def test_line_without_colon_raises_value_error():
    with pytest.raises(ValueError):
        parse_headers(b"Host a\r\n\r\n")


def test_name_with_whitespace_raises_value_error():
    with pytest.raises(ValueError):
        parse_headers(b"Bad Name: x\r\n\r\n")
    with pytest.raises(ValueError):
        parse_headers(b": x\r\n\r\n")


def test_multiple_folds_with_tabs_join_with_single_space():
    raw = b"X: one\r\n\t  two  \r\n   three\r\nY:z\r\n\r\n"
    assert parse_headers(raw) == [("x", "one two three"), ("y", "z")]


def test_fold_before_any_header_raises_value_error():
    with pytest.raises(ValueError):
        parse_headers(b" folded\r\nHost: a\r\n\r\n")


def test_combine_keeps_set_cookie_as_list():
    headers = [("Set-Cookie", "a=1"), ("set-cookie", "b=2"), ("x", "1")]
    assert combine(headers) == {"set-cookie": ["a=1", "b=2"], "x": "1"}
    assert combine([("Set-Cookie", "only")]) == {"set-cookie": ["only"]}


def test_body_after_terminator_ignored_and_empty_value_allowed():
    raw = b"Empty:\r\nHost:   b   \r\n\r\nNot: a header\r\n"
    assert parse_headers(raw) == [("empty", ""), ("host", "b")]


def test_non_token_character_in_name_raises_value_error():
    with pytest.raises(ValueError):
        parse_headers(b"X(y): 1\r\n\r\n")
    with pytest.raises(ValueError):
        parse_headers(b'X"y": 1\r\n\r\n')


def test_get_header_returns_none_when_absent():
    headers = [("host", "a")]
    assert get_header(headers, "x-missing") is None
    assert get_all(headers, "x-missing") == []
    assert get_header(headers, "HOST") == "a"
    assert combine([]) == {}


def test_bytes_are_decoded_as_latin1_and_token_names_pass():
    raw = b"X-Name: caf\xe9\r\nA!#$%&'*+-.^_`|~1: v\r\n\r\n"
    assert parse_headers(raw) == [("x-name", "caf\xe9"), ("a!#$%&'*+-.^_`|~1", "v")]


def test_bare_lf_or_cr_inside_a_line_raises_value_error():
    with pytest.raises(ValueError):
        parse_headers(b"Host: a\nX: b\r\n\r\n")
    with pytest.raises(ValueError):
        parse_headers(b"Host: a\rb\r\n\r\n")


def test_values_may_contain_colons():
    headers = parse_headers(b"Host: example.com:8080\r\nDate: Mon, 01 Jan 2024 00:00:00 GMT\r\n\r\n")
    assert headers == [("host", "example.com:8080"), ("date", "Mon, 01 Jan 2024 00:00:00 GMT")]
```
