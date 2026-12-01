# task380: Simple HTTP Request Line Parser

## Description

Implement parse_request_line(line: bytes) -> dict and split_target(target: str) -> dict. parse_request_line takes the bytes of one HTTP/1.1 request line, which must end with exactly the two bytes CRLF and contain only ASCII (ValueError otherwise; a value that is not bytes, bytearray included, raises TypeError). The text before the CRLF is split on single spaces and must give exactly three parts, so a doubled space, a leading or trailing space, or a missing part raises ValueError. The method must consist of one or more uppercase ASCII letters and nothing else (so a method followed by a newline is invalid), the request target must be non-empty and contain no whitespace characters (including tab), and the version must be exactly 'HTTP/1.0' or 'HTTP/1.1'; any other value raises ValueError. The result is {'method': method, 'target': target, 'version': version} with the strings unchanged. split_target classifies a target string: '*' returns {'asterisk': True}; a target starting with '/' is origin-form and returns {'path': p, 'query': q, 'fragment': f} where the fragment is the text after the first '#' (or '' when absent), the query is the text between the first '?' and the fragment (or '' when absent), and the path is the text before both; a target starting with 'http://' or 'https://' (lowercase) is absolute-form and returns {'absolute': target}; otherwise the target must be authority-form 'host:port' with a non-empty host without ':' and a port made only of digits with a value from 0 to 65535, returning {'host': host, 'port': int}; any other target raises ValueError. Example: parse_request_line(b'GET /a?b=1 HTTP/1.1\r\n') == {'method': 'GET', 'target': '/a?b=1', 'version': 'HTTP/1.1'} and split_target('/a?b=1#f') == {'path': '/a', 'query': 'b=1', 'fragment': 'f'}.

## Reference solution (src/solution.py)

```python
import re

_METHOD = re.compile(r"[A-Z]+")
_VERSIONS = ("HTTP/1.0", "HTTP/1.1")


def parse_request_line(line: bytes) -> dict:
    if not isinstance(line, bytes):
        raise TypeError("request line must be bytes")
    if not line.endswith(b"\r\n"):
        raise ValueError("request line must end with CRLF")
    try:
        text = bytes(line[:-2]).decode("ascii")
    except UnicodeDecodeError as exc:
        raise ValueError("request line must be ASCII") from exc
    parts = text.split(" ")
    if len(parts) != 3:
        raise ValueError("request line must have exactly three parts")
    method, target, version = parts
    if not _METHOD.fullmatch(method):
        raise ValueError(f"invalid method: {method!r}")
    if target == "" or any(ch.isspace() for ch in target):
        raise ValueError(f"invalid request target: {target!r}")
    if version not in _VERSIONS:
        raise ValueError(f"unsupported version: {version!r}")
    return {"method": method, "target": target, "version": version}


def split_target(target: str) -> dict:
    if target == "*":
        return {"asterisk": True}
    if target.startswith("/"):
        rest, _, fragment = target.partition("#")
        path, _, query = rest.partition("?")
        return {"path": path, "query": query, "fragment": fragment}
    if target.startswith("http://") or target.startswith("https://"):
        return {"absolute": target}
    host, sep, port = target.partition(":")
    if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
        raise ValueError(f"invalid request target: {target!r}")
    number = int(port)
    if number > 65535:
        raise ValueError(f"port out of range: {port!r}")
    return {"host": host, "port": number}
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import parse_request_line, split_target


def test_example_from_description():
    expected = {"method": "GET", "target": "/a?b=1", "version": "HTTP/1.1"}
    assert parse_request_line(b"GET /a?b=1 HTTP/1.1\r\n") == expected
    assert split_target("/a?b=1#f") == {"path": "/a", "query": "b=1", "fragment": "f"}


def test_connect_with_authority_form_target():
    line = b"CONNECT example.com:443 HTTP/1.1\r\n"
    parsed = parse_request_line(line)
    assert parsed == {"method": "CONNECT", "target": "example.com:443", "version": "HTTP/1.1"}
    assert split_target(parsed["target"]) == {"host": "example.com", "port": 443}


def test_missing_crlf_raises_value_error():
    with pytest.raises(ValueError):
        parse_request_line(b"GET / HTTP/1.1")
    with pytest.raises(ValueError):
        parse_request_line(b"GET / HTTP/1.1\n")
    with pytest.raises(ValueError):
        parse_request_line(b"GET / HTTP/1.1\r")


def test_origin_form_without_query_or_fragment():
    assert split_target("/") == {"path": "/", "query": "", "fragment": ""}
    assert split_target("/a/b") == {"path": "/a/b", "query": "", "fragment": ""}
    assert split_target("/a#f") == {"path": "/a", "query": "", "fragment": "f"}


def test_extra_spaces_raise_value_error():
    for bad in (b"GET  / HTTP/1.1\r\n", b"GET / HTTP/1.1 \r\n", b" GET / HTTP/1.1\r\n", b"GET / HTTP/1.1 x\r\n"):
        with pytest.raises(ValueError):
            parse_request_line(bad)


def test_asterisk_and_absolute_forms():
    assert split_target("*") == {"asterisk": True}
    assert split_target("http://h/p?q#f") == {"absolute": "http://h/p?q#f"}
    assert split_target("https://h:8443/") == {"absolute": "https://h:8443/"}


def test_invalid_method_raises_value_error():
    for bad in (b"get / HTTP/1.1\r\n", b"GET1 / HTTP/1.1\r\n", b"G-T / HTTP/1.1\r\n", b"Get / HTTP/1.1\r\n"):
        with pytest.raises(ValueError):
            parse_request_line(bad)


def test_version_must_be_1_0_or_1_1():
    assert parse_request_line(b"GET / HTTP/1.0\r\n")["version"] == "HTTP/1.0"
    for bad in (b"GET / HTTP/2.0\r\n", b"GET / HTTP/1.2\r\n", b"GET / http/1.1\r\n", b"GET / HTTP/1\r\n", b"GET / HTTP/1.1.1\r\n"):
        with pytest.raises(ValueError):
            parse_request_line(bad)


def test_options_asterisk_request_line():
    parsed = parse_request_line(b"OPTIONS * HTTP/1.0\r\n")
    assert parsed == {"method": "OPTIONS", "target": "*", "version": "HTTP/1.0"}
    assert split_target(parsed["target"]) == {"asterisk": True}


def test_port_boundaries_in_authority_form():
    assert split_target("h:0") == {"host": "h", "port": 0}
    assert split_target("h:65535") == {"host": "h", "port": 65535}
    with pytest.raises(ValueError):
        split_target("h:65536")
    with pytest.raises(ValueError):
        split_target("h:")
    with pytest.raises(ValueError):
        split_target(":80")


def test_target_is_kept_verbatim_with_empty_query_or_fragment():
    parsed = parse_request_line(b"GET /a%20b?x=1#f HTTP/1.1\r\n")
    assert parsed["target"] == "/a%20b?x=1#f"
    assert split_target("/a?") == {"path": "/a", "query": "", "fragment": ""}
    assert split_target("/a#") == {"path": "/a", "query": "", "fragment": ""}
    assert split_target("/a?#") == {"path": "/a", "query": "", "fragment": ""}


def test_fragment_may_contain_question_mark():
    assert split_target("/p#f?x") == {"path": "/p", "query": "", "fragment": "f?x"}
    assert split_target("/p?a=1&b=2#s#t") == {"path": "/p", "query": "a=1&b=2", "fragment": "s#t"}
    assert split_target("/p?a?b") == {"path": "/p", "query": "a?b", "fragment": ""}


def test_missing_part_tab_and_non_bytes_raise():
    with pytest.raises(ValueError):
        parse_request_line(b"GET /\r\n")
    with pytest.raises(ValueError):
        parse_request_line(b"GET /a\tb HTTP/1.1\r\n")
    with pytest.raises(ValueError):
        parse_request_line("GET /\xe9 HTTP/1.1\r\n".encode("latin-1"))
    with pytest.raises(TypeError):
        parse_request_line("GET / HTTP/1.1\r\n")


def test_unclassifiable_targets_raise_value_error():
    for bad in ("HTTP://x", "ftp://x", "host", "host:abc", "host:1:2", "", "host:-1", "h:1 "):
        with pytest.raises(ValueError):
            split_target(bad)


def test_bytearray_and_newline_inside_method_are_rejected():
    with pytest.raises(TypeError):
        parse_request_line(bytearray(b"GET / HTTP/1.1\r\n"))
    with pytest.raises(ValueError):
        parse_request_line(b"GET\n / HTTP/1.1\r\n")
```
