import pytest

from src.solution import parse_request_line, split_target


def test_example_from_description():
    expected = {"method": "GET", "target": "/a?b=1", "version": "HTTP/1.1"}
    assert parse_request_line(b"GET /a?b=1 HTTP/1.1\r\n") == expected
    assert split_target("/a?b=1#f") == {"path": "/a", "query": "b=1", "fragment": "f"}


def test_missing_crlf_raises_value_error():
    with pytest.raises(ValueError):
        parse_request_line(b"GET / HTTP/1.1")
    with pytest.raises(ValueError):
        parse_request_line(b"GET / HTTP/1.1\n")
    with pytest.raises(ValueError):
        parse_request_line(b"GET / HTTP/1.1\r")


def test_extra_spaces_raise_value_error():
    for bad in (b"GET  / HTTP/1.1\r\n", b"GET / HTTP/1.1 \r\n", b" GET / HTTP/1.1\r\n", b"GET / HTTP/1.1 x\r\n"):
        with pytest.raises(ValueError):
            parse_request_line(bad)


def test_invalid_method_raises_value_error():
    for bad in (b"get / HTTP/1.1\r\n", b"GET1 / HTTP/1.1\r\n", b"G-T / HTTP/1.1\r\n", b"Get / HTTP/1.1\r\n"):
        with pytest.raises(ValueError):
            parse_request_line(bad)


def test_options_asterisk_request_line():
    parsed = parse_request_line(b"OPTIONS * HTTP/1.0\r\n")
    assert parsed == {"method": "OPTIONS", "target": "*", "version": "HTTP/1.0"}
    assert split_target(parsed["target"]) == {"asterisk": True}


def test_target_is_kept_verbatim_with_empty_query_or_fragment():
    parsed = parse_request_line(b"GET /a%20b?x=1#f HTTP/1.1\r\n")
    assert parsed["target"] == "/a%20b?x=1#f"
    assert split_target("/a?") == {"path": "/a", "query": "", "fragment": ""}
    assert split_target("/a#") == {"path": "/a", "query": "", "fragment": ""}
    assert split_target("/a?#") == {"path": "/a", "query": "", "fragment": ""}


def test_missing_part_tab_and_non_bytes_raise():
    with pytest.raises(ValueError):
        parse_request_line(b"GET /\r\n")
    with pytest.raises(ValueError):
        parse_request_line(b"GET /a\tb HTTP/1.1\r\n")
    with pytest.raises(ValueError):
        parse_request_line("GET /\xe9 HTTP/1.1\r\n".encode("latin-1"))
    with pytest.raises(TypeError):
        parse_request_line("GET / HTTP/1.1\r\n")


def test_bytearray_and_newline_inside_method_are_rejected():
    with pytest.raises(TypeError):
        parse_request_line(bytearray(b"GET / HTTP/1.1\r\n"))
    with pytest.raises(ValueError):
        parse_request_line(b"GET\n / HTTP/1.1\r\n")
