import pytest

from src.solution import combine, get_all, get_header, parse_headers


def test_example_from_description():
    raw = b"Host: a\r\nX-Long: one\r\n two\r\n\r\n"
    assert parse_headers(raw) == [("host", "a"), ("x-long", "one two")]


def test_missing_terminating_empty_line_raises_value_error():
    with pytest.raises(ValueError):
        parse_headers(b"Host: a\r\n")
    with pytest.raises(ValueError):
        parse_headers(b"Host: a")


def test_line_without_colon_raises_value_error():
    with pytest.raises(ValueError):
        parse_headers(b"Host a\r\n\r\n")


def test_multiple_folds_with_tabs_join_with_single_space():
    raw = b"X: one\r\n\t  two  \r\n   three\r\nY:z\r\n\r\n"
    assert parse_headers(raw) == [("x", "one two three"), ("y", "z")]


def test_combine_keeps_set_cookie_as_list():
    headers = [("Set-Cookie", "a=1"), ("set-cookie", "b=2"), ("x", "1")]
    assert combine(headers) == {"set-cookie": ["a=1", "b=2"], "x": "1"}
    assert combine([("Set-Cookie", "only")]) == {"set-cookie": ["only"]}


def test_non_token_character_in_name_raises_value_error():
    with pytest.raises(ValueError):
        parse_headers(b"X(y): 1\r\n\r\n")
    with pytest.raises(ValueError):
        parse_headers(b'X"y": 1\r\n\r\n')


def test_bytes_are_decoded_as_latin1_and_token_names_pass():
    raw = b"X-Name: caf\xe9\r\nA!#$%&'*+-.^_`|~1: v\r\n\r\n"
    assert parse_headers(raw) == [("x-name", "caf\xe9"), ("a!#$%&'*+-.^_`|~1", "v")]


def test_values_may_contain_colons():
    headers = parse_headers(b"Host: example.com:8080\r\nDate: Mon, 01 Jan 2024 00:00:00 GMT\r\n\r\n")
    assert headers == [("host", "example.com:8080"), ("date", "Mon, 01 Jan 2024 00:00:00 GMT")]
