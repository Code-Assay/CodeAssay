import pytest

from src.solution import decode_chunked


def test_worked_example_two_chunks():
    assert decode_chunked(b"4\r\nWiki\r\n5\r\npedia\r\n0\r\n\r\n") == (b"Wikipedia", {})


def test_missing_zero_chunk_raises_value_error():
    with pytest.raises(ValueError):
        decode_chunked(b"4\r\nWiki\r\n")


def test_missing_final_crlf_raises_value_error():
    with pytest.raises(ValueError):
        decode_chunked(b"1\r\nx\r\n0\r\n")


def test_truncated_data_raises_value_error():
    with pytest.raises(ValueError):
        decode_chunked(b"5\r\nab")
    with pytest.raises(ValueError):
        decode_chunked(b"-1\r\nab\r\n0\r\n\r\n")


def test_multiple_trailers_and_trailing_garbage_ignored():
    body = b"2\r\nhi\r\n0\r\nA: 1\r\nB:two \r\n\r\nGARBAGE"
    assert decode_chunked(body) == (b"hi", {"a": "1", "b": "two"})


def test_empty_payload_with_only_last_chunk():
    assert decode_chunked(b"0\r\n\r\n") == (b"", {})


def test_chunk_data_may_contain_crlf_bytes():
    assert decode_chunked(b"4\r\na\r\nb\r\n0\r\n\r\n") == (b"a\r\nb", {})


def test_bytearray_body_raises_type_error():
    with pytest.raises(TypeError):
        decode_chunked(bytearray(b"0\r\n\r\n"))
