import pytest

from src.solution import combine, get_all, get_header, parse_headers


def test_repeated_names_are_kept_in_order_and_combined():
    headers = parse_headers(b"Accept: a\r\nX-Other: 1\r\naccept: b\r\n\r\n")
    assert headers == [("accept", "a"), ("x-other", "1"), ("accept", "b")]
    assert get_header(headers, "ACCEPT") == "a"
    assert get_all(headers, "Accept") == ["a", "b"]
    assert combine(headers) == {"accept": "a, b", "x-other": "1"}


def test_empty_block_returns_empty_list():
    assert parse_headers(b"\r\n") == []
    assert parse_headers(b"\r\nignored body") == []


def test_name_with_whitespace_raises_value_error():
    with pytest.raises(ValueError):
        parse_headers(b"Bad Name: x\r\n\r\n")
    with pytest.raises(ValueError):
        parse_headers(b": x\r\n\r\n")


def test_fold_before_any_header_raises_value_error():
    with pytest.raises(ValueError):
        parse_headers(b" folded\r\nHost: a\r\n\r\n")


def test_body_after_terminator_ignored_and_empty_value_allowed():
    raw = b"Empty:\r\nHost:   b   \r\n\r\nNot: a header\r\n"
    assert parse_headers(raw) == [("empty", ""), ("host", "b")]


def test_get_header_returns_none_when_absent():
    headers = [("host", "a")]
    assert get_header(headers, "x-missing") is None
    assert get_all(headers, "x-missing") == []
    assert get_header(headers, "HOST") == "a"
    assert combine([]) == {}


def test_bare_lf_or_cr_inside_a_line_raises_value_error():
    with pytest.raises(ValueError):
        parse_headers(b"Host: a\nX: b\r\n\r\n")
    with pytest.raises(ValueError):
        parse_headers(b"Host: a\rb\r\n\r\n")
