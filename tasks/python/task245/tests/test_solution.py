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
