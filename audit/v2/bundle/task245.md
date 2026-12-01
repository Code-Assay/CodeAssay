# task245: Chunked Transfer Decoder

## Description

Implement decode_chunked(body: bytes) -> tuple[bytes, dict[str, str]] that decodes an HTTP/1.1 chunked transfer encoding body. The body is a sequence of chunks; each chunk is a size line, then the chunk data, then CRLF. The size line is a hexadecimal number (either case) made only of hexadecimal digits, with no sign, prefix, or underscore, optionally followed by a semicolon and chunk extensions, which are ignored, and ends with CRLF. A chunk with size zero is the last chunk; after it come zero or more trailer lines of the form 'Name: value' each ending with CRLF, then one final CRLF. The function returns the concatenation of all chunk data and a dict of trailers whose names are lowercased and stripped and whose values are stripped. The following raise ValueError: a size line that is not valid hexadecimal, a size line without CRLF, fewer than size bytes of data available, data not followed by CRLF, no zero-size chunk before the body ends, a missing final CRLF after the trailers, or a trailer line without a colon. Bytes after the final CRLF are ignored. body must be bytes, not bytearray (TypeError otherwise); an empty body raises ValueError. Example: decode_chunked(b'4\r\nWiki\r\n5\r\npedia\r\n0\r\n\r\n') == (b'Wikipedia', {}) and decode_chunked(b'1\r\nx\r\n0\r\nX-Sum: 1\r\n\r\n') == (b'x', {'x-sum': '1'}).

## Reference solution (src/solution.py)

```python
CRLF = b"\r\n"


def _read_line(body: bytes, pos: int) -> tuple[bytes, int]:
    end = body.find(CRLF, pos)
    if end < 0:
        raise ValueError("line without CRLF")
    return body[pos:end], end + 2


def decode_chunked(body: bytes) -> tuple[bytes, dict[str, str]]:
    if not isinstance(body, bytes):
        raise TypeError("body must be bytes")
    body = bytes(body)
    if not body:
        raise ValueError("empty body")
    pos = 0
    out = bytearray()
    while True:
        line, pos = _read_line(body, pos)
        size_text = line.split(b";", 1)[0].strip()
        if not size_text or any(c not in b"0123456789abcdefABCDEF" for c in size_text):
            raise ValueError(f"invalid chunk size: {size_text!r}")
        size = int(size_text, 16)
        if size < 0:
            raise ValueError("negative chunk size")
        if size == 0:
            break
        data = body[pos:pos + size]
        if len(data) < size:
            raise ValueError("truncated chunk data")
        pos += size
        if body[pos:pos + 2] != CRLF:
            raise ValueError("chunk data not followed by CRLF")
        pos += 2
        out.extend(data)
    trailers: dict[str, str] = {}
    while True:
        line, pos = _read_line(body, pos)
        if line == b"":
            break
        name, sep, value = line.partition(b":")
        if not sep:
            raise ValueError("trailer line without colon")
        trailers[name.decode("latin-1").strip().lower()] = value.decode("latin-1").strip()
    return bytes(out), trailers
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import decode_chunked


def test_worked_example_two_chunks():
    assert decode_chunked(b"4\r\nWiki\r\n5\r\npedia\r\n0\r\n\r\n") == (b"Wikipedia", {})


def test_trailer_is_lowercased_and_stripped():
    assert decode_chunked(b"1\r\nx\r\n0\r\nX-Sum: 1\r\n\r\n") == (b"x", {"x-sum": "1"})


def test_missing_zero_chunk_raises_value_error():
    with pytest.raises(ValueError):
        decode_chunked(b"4\r\nWiki\r\n")


def test_uppercase_hex_and_extensions_ignored():
    assert decode_chunked(b"A;ext=1\r\n0123456789\r\n0\r\n\r\n") == (b"0123456789", {})


def test_missing_final_crlf_raises_value_error():
    with pytest.raises(ValueError):
        decode_chunked(b"1\r\nx\r\n0\r\n")


def test_invalid_size_line_raises_value_error():
    with pytest.raises(ValueError):
        decode_chunked(b"zz\r\nab\r\n0\r\n\r\n")
    with pytest.raises(ValueError):
        decode_chunked(b"\r\nab\r\n0\r\n\r\n")


def test_truncated_data_raises_value_error():
    with pytest.raises(ValueError):
        decode_chunked(b"5\r\nab")
    with pytest.raises(ValueError):
        decode_chunked(b"-1\r\nab\r\n0\r\n\r\n")


def test_data_not_followed_by_crlf_raises_value_error():
    with pytest.raises(ValueError):
        decode_chunked(b"2\r\nabc\r\n0\r\n\r\n")


def test_multiple_trailers_and_trailing_garbage_ignored():
    body = b"2\r\nhi\r\n0\r\nA: 1\r\nB:two \r\n\r\nGARBAGE"
    assert decode_chunked(body) == (b"hi", {"a": "1", "b": "two"})


def test_trailer_without_colon_raises_value_error():
    with pytest.raises(ValueError):
        decode_chunked(b"0\r\nbad trailer\r\n\r\n")


def test_empty_payload_with_only_last_chunk():
    assert decode_chunked(b"0\r\n\r\n") == (b"", {})


def test_non_bytes_body_raises_type_error_and_empty_raises_value_error():
    with pytest.raises(TypeError):
        decode_chunked("0\r\n\r\n")
    with pytest.raises(ValueError):
        decode_chunked(b"")


def test_chunk_data_may_contain_crlf_bytes():
    assert decode_chunked(b"4\r\na\r\nb\r\n0\r\n\r\n") == (b"a\r\nb", {})


def test_size_line_is_hexadecimal_exactly():
    sixteen = b"0123456789abcdef"
    assert decode_chunked(b"10\r\n" + sixteen + b"\r\n0\r\n\r\n") == (sixteen, {})
    with pytest.raises(ValueError):
        decode_chunked(b"g\r\n" + sixteen + b"\r\n0\r\n\r\n")


def test_bytearray_body_raises_type_error():
    with pytest.raises(TypeError):
        decode_chunked(bytearray(b"0\r\n\r\n"))


def test_size_line_rejects_sign_prefix_and_underscore():
    for bad in (b"+1\r\nx\r\n0\r\n\r\n", b"0x1\r\nx\r\n0\r\n\r\n",
                b"1_0\r\n0123456789abcdef\r\n0\r\n\r\n"):
        with pytest.raises(ValueError):
            decode_chunked(bad)
```
