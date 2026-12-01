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
