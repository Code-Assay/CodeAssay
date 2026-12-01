# task251: Multipart Form Parser

## Description

Implement parse_multipart(body: bytes, boundary: str) -> list[dict] for a multipart/form-data body. boundary must be a str of 1 to 70 characters (ValueError otherwise); body must be bytes, not bytearray (TypeError otherwise). The delimiter line is two hyphen characters followed by the boundary; the closing delimiter is the delimiter followed by two more hyphen characters. A delimiter line starts at the beginning of the body or right after a CRLF, and the delimiter text is followed by CRLF or by the two closing hyphens; a line that merely begins with the delimiter text is content. Everything before the first delimiter line is a preamble and is ignored, and everything after the closing delimiter is ignored. Each part begins after a delimiter line and its CRLF, then has zero or more header lines of the form 'Name: value' terminated by CRLF, then an empty line (CRLF), then the content, which extends up to but not including the CRLF that immediately precedes the next delimiter line. A part whose header lines are not followed by an empty line has empty content. Header names are compared case-insensitively. Each returned dict has the keys name (the value of the name parameter of the Content-Disposition header), filename (the filename parameter, or None when absent), content_type (the Content-Type header value stripped, or 'text/plain' when absent), and data (the content bytes). Header parameters are separated by semicolons; a value may be in double quotes, which are removed and may enclose a semicolon, or bare. Errors raise ValueError: no closing delimiter, a part whose Content-Disposition header is missing or whose first token is not form-data or which has no name parameter, a header line without a colon. A body with a closing delimiter but no parts returns []. Example: parse_multipart(b'--B\r\nContent-Disposition: form-data; name="f"\r\n\r\nhi\r\n--B--', 'B') == [{'name': 'f', 'filename': None, 'content_type': 'text/plain', 'data': b'hi'}].

## Reference solution (src/solution.py)

```python
CRLF = b"\r\n"


def _split_params(value: str) -> list[str]:
    pieces, buf, quoted = [], [], False
    for ch in value:
        if ch == '"':
            quoted = not quoted
        if ch == ";" and not quoted:
            pieces.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    pieces.append("".join(buf))
    return [p.strip() for p in pieces]


def _params(value: str) -> tuple[str, dict[str, str]]:
    pieces = _split_params(value)
    params: dict[str, str] = {}
    for piece in pieces[1:]:
        name, sep, val = piece.partition("=")
        if not sep:
            continue
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] == '"':
            val = val[1:-1]
        params[name.strip().lower()] = val
    return pieces[0].lower(), params


def _headers(block: bytes) -> dict[str, str]:
    headers: dict[str, str] = {}
    for line in block.split(CRLF):
        if not line:
            continue
        name, sep, value = line.decode("latin-1").partition(":")
        if not sep:
            raise ValueError(f"header line without colon: {line!r}")
        headers[name.strip().lower()] = value.strip()
    return headers


def _part(raw: bytes) -> dict:
    head, sep, data = raw.partition(CRLF + CRLF)
    if not sep:
        head, data = raw, b""
    headers = _headers(head)
    disposition = headers.get("content-disposition")
    if disposition is None:
        raise ValueError("part without Content-Disposition")
    kind, params = _params(disposition)
    if kind != "form-data" or "name" not in params:
        raise ValueError("Content-Disposition must be form-data with a name")
    return {
        "name": params["name"],
        "filename": params.get("filename"),
        "content_type": headers.get("content-type", "text/plain"),
        "data": data,
    }


def _next_delimiter(body: bytes, delim: bytes, pos: int) -> tuple[int, bool]:
    """Find the next delimiter line at or after pos: (index, is_closing) or (-1, False)."""
    while True:
        i = body.find(delim, pos)
        if i < 0:
            return -1, False
        if i == 0 or body[i - 2:i] == CRLF:
            after = body[i + len(delim):i + len(delim) + 2]
            if after == b"--":
                return i, True
            if after == CRLF:
                return i, False
        pos = i + 1


def parse_multipart(body: bytes, boundary: str) -> list[dict]:
    if not isinstance(body, bytes):
        raise TypeError("body must be bytes")
    if not isinstance(boundary, str) or not 1 <= len(boundary) <= 70:
        raise ValueError("boundary must be 1 to 70 characters")
    delim = b"--" + boundary.encode()
    parts = []
    pos, closing = _next_delimiter(body, delim, 0)
    while pos >= 0 and not closing:
        start = pos + len(delim) + 2
        nxt, closing = _next_delimiter(body, delim, start)
        if nxt < 0:
            break
        parts.append(_part(body[start:nxt - 2]))
        pos = nxt
    if pos < 0 or not closing:
        raise ValueError("missing closing delimiter")
    return parts
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import parse_multipart

ONE = b'--B\r\nContent-Disposition: form-data; name="f"\r\n\r\nhi\r\n--B--'


def test_worked_example_single_text_part():
    assert parse_multipart(ONE, "B") == [
        {"name": "f", "filename": None, "content_type": "text/plain", "data": b"hi"}
    ]


def test_two_parts_with_file_and_content_type():
    body = (b"--B\r\nContent-Disposition: form-data; name=\"a\"\r\n\r\n1\r\n"
            b"--B\r\nContent-Disposition: form-data; name=\"up\"; filename=\"x.bin\"\r\n"
            b"Content-Type: application/octet-stream\r\n\r\n\x00\x01\r\n--B--\r\n")
    parts = parse_multipart(body, "B")
    assert [p["name"] for p in parts] == ["a", "up"]
    assert parts[1]["filename"] == "x.bin"
    assert parts[1]["content_type"] == "application/octet-stream"
    assert parts[1]["data"] == b"\x00\x01"


def test_missing_closing_delimiter_raises_value_error():
    with pytest.raises(ValueError):
        parse_multipart(b'--B\r\nContent-Disposition: form-data; name="f"\r\n\r\nhi\r\n', "B")


def test_preamble_and_epilogue_are_ignored():
    body = b"preamble\r\n" + ONE + b"\r\nepilogue"
    assert parse_multipart(body, "B")[0]["data"] == b"hi"


def test_empty_content_and_no_parts():
    body = b'--B\r\nContent-Disposition: form-data; name="e"\r\n\r\n\r\n--B--'
    assert parse_multipart(body, "B")[0]["data"] == b""
    assert parse_multipart(b"--B--", "B") == []


def test_part_without_disposition_or_name_raises_value_error():
    with pytest.raises(ValueError):
        parse_multipart(b"--B\r\nContent-Type: text/plain\r\n\r\nhi\r\n--B--", "B")
    with pytest.raises(ValueError):
        parse_multipart(b"--B\r\nContent-Disposition: form-data; filename=\"x\"\r\n\r\nhi\r\n--B--", "B")


def test_header_names_are_case_insensitive_and_bare_values_allowed():
    body = b"--B\r\ncontent-disposition: form-data; name=plain\r\nCONTENT-TYPE: text/html\r\n\r\n<b>\r\n--B--"
    part = parse_multipart(body, "B")[0]
    assert part["name"] == "plain"
    assert part["content_type"] == "text/html"


def test_header_line_without_colon_raises_value_error():
    with pytest.raises(ValueError):
        parse_multipart(b"--B\r\nContent-Disposition: form-data; name=\"f\"\r\nbroken\r\n\r\nhi\r\n--B--", "B")


def test_content_may_contain_crlf_and_dashes():
    body = b"--B\r\nContent-Disposition: form-data; name=\"t\"\r\n\r\nline1\r\n--notB\r\nline3\r\n--B--"
    assert parse_multipart(body, "B")[0]["data"] == b"line1\r\n--notB\r\nline3"


def test_disposition_not_form_data_raises_value_error():
    with pytest.raises(ValueError):
        parse_multipart(b"--B\r\nContent-Disposition: attachment; name=\"f\"\r\n\r\nhi\r\n--B--", "B")


def test_boundary_length_limits():
    with pytest.raises(ValueError):
        parse_multipart(b"----", "")
    with pytest.raises(ValueError):
        parse_multipart(b"--" + b"x" * 71 + b"--", "x" * 71)
    ok = "y" * 70
    assert parse_multipart(("--" + ok + "--").encode(), ok) == []


def test_non_bytes_body_raises_type_error():
    with pytest.raises(TypeError):
        parse_multipart("--B--", "B")


def test_bare_parameter_and_missing_blank_line():
    body = b'--B\r\nContent-Disposition: form-data; name="f"; bare\r\n--B--'
    part = parse_multipart(body, "B")[0]
    assert part["name"] == "f" and part["data"] == b""


def test_three_parts_keep_order():
    body = b"".join(
        b"--B\r\nContent-Disposition: form-data; name=\"%d\"\r\n\r\n%d\r\n" % (i, i) for i in range(3)
    ) + b"--B--"
    assert [p["name"] for p in parse_multipart(body, "B")] == ["0", "1", "2"]


def test_bare_token_before_name_and_empty_quoted_name():
    body = b'--B\r\nContent-Disposition: form-data; bare; name="f"\r\n\r\nx\r\n--B--'
    assert parse_multipart(body, "B")[0]["name"] == "f"
    body = b'--B\r\nContent-Disposition: form-data; name=""\r\n\r\nx\r\n--B--'
    assert parse_multipart(body, "B")[0]["name"] == ""


def test_line_that_only_starts_with_the_delimiter_is_content():
    body = b'--B\r\nContent-Disposition: form-data; name="f"\r\n\r\nhi\r\n--Bx\r\n--B--'
    assert parse_multipart(body, "B")[0]["data"] == b"hi\r\n--Bx"
    body = b"x--B--\r\n" + ONE
    assert parse_multipart(body, "B")[0]["data"] == b"hi"


def test_quoted_parameter_value_may_contain_a_semicolon():
    body = b'--B\r\nContent-Disposition: form-data; name="a;b"; filename="c;d"\r\n\r\nhi\r\n--B--'
    part = parse_multipart(body, "B")[0]
    assert part["name"] == "a;b" and part["filename"] == "c;d"


def test_bytearray_body_raises_type_error():
    with pytest.raises(TypeError):
        parse_multipart(bytearray(b"--B--"), "B")
```
