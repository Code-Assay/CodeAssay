import pytest

from src.solution import decode_chunked


def test_rule01_returns_tuple_of_bytes_and_dict_of_str():
    """Rule 1: decode_chunked(body: bytes) -> tuple[bytes, dict[str, str]]"""
    for body in (b"3\r\nabc\r\n2\r\nde\r\n0\r\nEtag: v7\r\n\r\n", b"0\r\n\r\n"):
        result = decode_chunked(body)
        assert isinstance(result, tuple)
        data, trailers = result
        assert isinstance(data, bytes)
        assert isinstance(trailers, dict)
        assert all(isinstance(k, str) and isinstance(v, str) for k, v in trailers.items())


def test_rule02_size_is_read_as_hexadecimal():
    """Rule 2: The size line is a hexadecimal number"""
    eighteen = b"abcdefghijklmnopqr"
    assert decode_chunked(b"12\r\n" + eighteen + b"\r\n0\r\n\r\n") == (eighteen, {})
    thirty_two = b"0123456789abcdef" * 2
    assert decode_chunked(b"20\r\n" + thirty_two + b"\r\n3\r\nxyz\r\n0\r\n\r\n") == (thirty_two + b"xyz", {})


def test_rule03_size_digits_in_upper_and_lower_case():
    """Rule 3: (either case)"""
    for size_text, size in ((b"C", 12), (b"1F", 31), (b"e", 14), (b"1b", 27)):
        payload = (b"0123456789" * 4)[:size]
        assert decode_chunked(size_text + b"\r\n" + payload + b"\r\n0\r\n\r\n") == (payload, {})


def test_rule04_size_with_a_sign_raises_value_error():
    """Rule 4: with no sign"""
    for body in (b"+2\r\nhi\r\n0\r\n\r\n", b"-0\r\n\r\n", b"1\r\nz\r\n+0\r\n\r\n"):
        with pytest.raises(ValueError):
            decode_chunked(body)


def test_rule05_size_with_a_prefix_raises_value_error():
    """Rule 5: with no [...] prefix"""
    for body in (b"0x2\r\nhi\r\n0\r\n\r\n", b"0XA\r\n0123456789\r\n0\r\n\r\n", b"1\r\nz\r\n0x0\r\n\r\n"):
        with pytest.raises(ValueError):
            decode_chunked(body)


def test_rule06_size_with_an_underscore_raises_value_error():
    """Rule 6: with no [...] underscore"""
    seventeen = b"0123456789abcdefg"
    for body in (b"1_1\r\n" + seventeen + b"\r\n0\r\n\r\n", b"2\r\nhi\r\n0_0\r\n\r\n"):
        with pytest.raises(ValueError):
            decode_chunked(body)


def test_rule07_chunk_extensions_are_ignored():
    """Rule 7: optionally followed by a semicolon and chunk extensions, which are ignored"""
    assert decode_chunked(b"3;name=value\r\nabc\r\n0\r\n\r\n") == (b"abc", {})
    assert decode_chunked(b"1;a=b;c=d\r\nz\r\n2;q\r\nhi\r\n0;last\r\nK: v\r\n\r\n") == (b"zhi", {"k": "v"})


def test_rule12_trailer_names_are_stripped():
    """Rule 12: whose names are [...] stripped"""
    assert decode_chunked(b"0\r\n X-Check : ok\r\n\r\n") == (b"", {"x-check": "ok"})
    assert decode_chunked(b"2\r\nhi\r\n0\r\nEtag  : v2\r\n\r\n") == (b"hi", {"etag": "v2"})


def test_rule14_size_that_is_not_hexadecimal_raises_value_error():
    """Rule 14: The following raise ValueError: a size line that is not valid hexadecimal"""
    for body in (b"q\r\nx\r\n0\r\n\r\n", b"2h\r\nab\r\n0\r\n\r\n", b"1\r\nx\r\nend\r\n\r\n", b"1.0\r\nx\r\n0\r\n\r\n"):
        with pytest.raises(ValueError):
            decode_chunked(body)


def test_rule15_size_line_without_crlf_raises_value_error():
    """Rule 15: The following raise ValueError: [...] a size line without CRLF"""
    for body in (b"4\nWiki\r\n0\r\n\r\n", b"1\r\nx\r\n0\nX: 1\r\n\r\n", b"7"):
        with pytest.raises(ValueError):
            decode_chunked(body)


def test_rule17_data_not_followed_by_crlf_raises_value_error():
    """Rule 17: The following raise ValueError: [...] data not followed by CRLF"""
    for body in (b"3\r\nabcXY0\r\n\r\n", b"2\r\nhi\n0\r\n\r\n", b"1\r\nq--0\r\n\r\n"):
        with pytest.raises(ValueError):
            decode_chunked(body)


def test_rule20_trailer_line_without_a_colon_raises_value_error():
    """Rule 20: The following raise ValueError: [...] or a trailer line without a colon"""
    for body in (b"2\r\nok\r\n0\r\nX-Sum 1\r\n\r\n", b"0\r\nA: 1\r\nBogus\r\n\r\n"):
        with pytest.raises(ValueError):
            decode_chunked(body)


def test_rule22_body_that_is_not_bytes_raises_type_error():
    """Rule 22: body must be bytes [...] (TypeError otherwise)"""
    for body in ([48, 13, 10, 13, 10], memoryview(b"0\r\n\r\n"), "1\r\nx\r\n0\r\n\r\n", None):
        with pytest.raises(TypeError):
            decode_chunked(body)


def test_rule24_empty_body_raises_value_error():
    """Rule 24: an empty body raises ValueError"""
    with pytest.raises(ValueError):
        decode_chunked(b"")
