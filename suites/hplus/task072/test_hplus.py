import pytest
from src.solution import parse_url


def test_rule05_port_is_none_without_a_port():
    """Rule 5: or None if absent"""
    assert parse_url("ftp://files.example.org/pub/readme.txt")["port"] is None
    assert parse_url("https://example.org?x=1#end")["port"] is None


def test_rule06_path_defaults_to_slash():
    '''Rule 6: path defaults to "/" when the URL has no path component'''
    assert parse_url("https://example.org")["path"] == "/"
    assert parse_url("http://example.org:8000")["path"] == "/"
    assert parse_url("http://example.org?x=1")["path"] == "/"


def test_rule10_parameter_with_blank_value_is_dropped():
    '''Rule 10: parameters with a blank [...] value (e.g. "a=" [...]) are dropped'''
    assert parse_url("https://example.org/s?q=&lang=fi")["query_params"] == {"lang": "fi"}
    assert parse_url("https://example.org/s?page=3&sort=")["query_params"] == {"page": "3"}


def test_rule11_parameter_without_value_is_dropped():
    '''Rule 11: parameters with a [...] missing value (e.g. [...] "a") are dropped'''
    assert parse_url("https://example.org/s?debug&lang=fi")["query_params"] == {"lang": "fi"}
    assert parse_url("https://example.org/s?page=3&verbose")["query_params"] == {"page": "3"}


def test_rule13_fragment_is_empty_string_without_hash():
    '''Rule 13: or "" if absent'''
    assert parse_url("http://example.org/a/b?x=1")["fragment"] == ""
    assert parse_url("http://example.org:81")["fragment"] == ""


def test_rule14_missing_scheme_with_host_raises_value_error():
    """Rule 14: Raises ValueError if the scheme [...] is missing"""
    with pytest.raises(ValueError):
        parse_url("//example.com/path")
    with pytest.raises(ValueError):
        parse_url("//example.com:8080/a?k=v")


def test_rule15_missing_host_raises_value_error():
    """Rule 15: Raises ValueError if [...] host is missing"""
    with pytest.raises(ValueError):
        parse_url("https:///only/path")
    with pytest.raises(ValueError):
        parse_url("http://")
