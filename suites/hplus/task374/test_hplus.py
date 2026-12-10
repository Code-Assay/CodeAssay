import pytest

from src.solution import combine, get_all, get_header, parse_headers


def test_rule02_get_all_returns_a_list():
    """Rule 2: get_all(headers: list[tuple[str, str]], name: str) -> list[str]"""
    headers = [("via", "p1"), ("age", "7"), ("via", "p2")]
    assert isinstance(get_all(headers, "via"), list)
    assert isinstance(get_all(headers, "age"), list)


def test_rule04_text_after_the_empty_line_is_ignored():
    """Rule 4: anything after the terminating empty line is ignored"""
    assert parse_headers(b"Server: s1\r\n\r\nAge: 3\r\n\r\n") == [("server", "s1")]
    assert parse_headers(b"Via: p\r\n\r\n<html>body</html>") == [("via", "p")]


def test_rule07_whitespace_around_the_name_is_removed():
    """Rule 7: the name is the text before the first colon with surrounding whitespace removed"""
    assert parse_headers(b"Host : a\r\n\r\n") == [("host", "a")]
    assert parse_headers(b"X-Id\t: 7\r\nAge  : 2\r\n\r\n") == [("x-id", "7"), ("age", "2")]


def test_rule17_fold_line_before_any_field_raises_value_error():
    """Rule 17: It raises ValueError [...] when a fold line appears before any header field"""
    with pytest.raises(ValueError):
        parse_headers(b" first\r\nVia: p\r\n\r\n")
    with pytest.raises(ValueError):
        parse_headers(b"\tcontinued\r\nAge: 1\r\n\r\n")


def test_rule18_bare_cr_inside_a_line_raises_value_error():
    """Rule 18: It raises ValueError [...] when a line contains a bare CR"""
    with pytest.raises(ValueError):
        parse_headers(b"Via: one\rtwo\r\n\r\n")
    with pytest.raises(ValueError):
        parse_headers(b"Age: 1\r\nVia: p\rq\r\n\r\n")


def test_rule19_bare_lf_inside_a_line_raises_value_error():
    """Rule 19: It raises ValueError [...] when a line contains a bare [...] LF"""
    with pytest.raises(ValueError):
        parse_headers(b"Via: one\ntwo\r\n\r\n")
    with pytest.raises(ValueError):
        parse_headers(b"Age: 1\r\nVia: p\nq\r\n\r\n")


def test_rule20_empty_name_raises_value_error():
    """Rule 20: or when a name, after the surrounding whitespace has been removed, is empty"""
    with pytest.raises(ValueError):
        parse_headers(b":v\r\n\r\n")
    with pytest.raises(ValueError):
        parse_headers(b"Age: 1\r\n: 5\r\n\r\n")


def test_rule22_block_that_starts_with_the_empty_line_returns_empty_list():
    """Rule 22: A block that starts with the terminating empty line returns an empty list"""
    assert parse_headers(b"\r\n") == []
    assert parse_headers(b"\r\n\r\n") == []


def test_rule23_get_header_returns_the_value_of_the_first_match():
    """Rule 23: get_header returns the value of the first pair whose name equals name"""
    headers = [("via", "p1"), ("age", "7"), ("via", "p2"), ("via", "p3")]
    assert get_header(headers, "via") == "p1"
    assert get_header(headers, "age") == "7"


def test_rule24_names_are_compared_without_regard_to_case():
    """Rule 24: whose name equals name case-insensitively"""
    headers = [("content-type", "text/plain"), ("etag", "x1")]
    assert get_header(headers, "Content-Type") == "text/plain"
    assert get_header(headers, "ETAG") == "x1"
    assert list(get_all(headers, "ETag")) == ["x1"]
    assert get_header([("Content-Type", "text/plain")], "content-type") == "text/plain"


def test_rule25_get_header_returns_none_without_a_match():
    """Rule 25: or None when there is none"""
    assert get_header([("via", "p1"), ("age", "7")], "etag") is None
    assert get_header([], "via") is None


def test_rule26_get_all_returns_every_matching_value():
    """Rule 26: get_all returns the values of all such pairs"""
    headers = [("via", "p1"), ("age", "7"), ("via", "p2"), ("via", "p3")]
    assert sorted(get_all(headers, "via")) == ["p1", "p2", "p3"]
    assert list(get_all(headers, "age")) == ["7"]


def test_rule27_get_all_keeps_the_order_of_the_pairs():
    """Rule 27: get_all returns the values of all such pairs in order"""
    headers = [("via", "p3"), ("age", "7"), ("via", "p1"), ("via", "p2")]
    assert list(get_all(headers, "via")) == ["p3", "p1", "p2"]


def test_rule29_combine_joins_the_values_of_a_repeated_name():
    """Rule 29: repeated names are joined"""
    result = combine([("via", "p1"), ("age", "7"), ("via", "p2")])
    assert "p1" in result["via"]
    assert "p2" in result["via"]


def test_rule30_repeated_names_are_joined_with_comma_and_space():
    """Rule 30: joined with ', '"""
    result = combine([("warning", "w1"), ("age", "7"), ("warning", "w2")])
    assert result["warning"] in ("w1, w2", "w2, w1")


def test_rule31_repeated_names_are_joined_in_order():
    """Rule 31: repeated names are joined with ', ' in order"""
    result = combine([("via", "p3"), ("age", "7"), ("via", "p1"), ("via", "p2")])
    value = result["via"]
    assert value.index("p3") < value.index("p1") < value.index("p2")
