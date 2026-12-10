import pytest

from src.solution import parse_request_line, split_target


def test_rule01_two_final_bytes_other_than_crlf_raise_value_error():
    """Rule 1: must end with exactly the two bytes CRLF [...] (ValueError otherwise"""
    for bad in (b"GET / HTTP/1.1\n\n", b"GET / HTTP/1.1\n\r", b"GET / HTTP/1.1\r\r"):
        with pytest.raises(ValueError):
            parse_request_line(bad)


def test_rule03_values_of_other_types_raise_type_error():
    """Rule 3: a value that is not bytes [...] raises TypeError"""
    for bad in (None, 17, [b"GET / HTTP/1.1\r\n"]):
        with pytest.raises(TypeError):
            parse_request_line(bad)


def test_rule10_empty_method_raises_value_error():
    """Rule 10: one or more"""
    for bad in (b" / HTTP/1.1\r\n", b" /index.html HTTP/1.0\r\n"):
        with pytest.raises(ValueError):
            parse_request_line(bad)


def test_rule12_empty_target_raises_value_error():
    """Rule 12: the request target must be non-empty [...] any other value raises ValueError"""
    for bad in (b"GET  HTTP/1.1\r\n", b"POST  HTTP/1.0\r\n"):
        with pytest.raises(ValueError):
            parse_request_line(bad)


def test_rule14_other_versions_raise_value_error():
    """Rule 14: the version must be exactly 'HTTP/1.0' or 'HTTP/1.1'; any other value raises ValueError"""
    for bad in (b"GET / HTTP/1.11\r\n", b"GET / HTTP/0.9\r\n", b"GET / HTTP/3\r\n", b"GET / HTTPS/1.1\r\n", b"GET / 1.1\r\n"):
        with pytest.raises(ValueError):
            parse_request_line(bad)


def test_rule18_fragment_starts_after_the_first_hash():
    """Rule 18: the fragment is the text after the first '#'"""
    assert split_target("/doc#one#two")["fragment"] == "one#two"
    assert split_target("/x?k=v#a#b#c")["fragment"] == "a#b#c"
    assert split_target("/x#a?b")["fragment"] == "a?b"


def test_rule20_query_starts_after_the_first_question_mark():
    """Rule 20: the query is the text between the first '?' and the fragment"""
    assert split_target("/search?q=a?b")["query"] == "q=a?b"
    assert split_target("/s?x?y?z#top")["query"] == "x?y?z"


def test_rule22_http_target_is_absolute_form():
    """Rule 22: a target starting with 'http://' [...] is absolute-form and returns {'absolute': target}"""
    assert split_target("http://example.org/index.html") == {"absolute": "http://example.org/index.html"}
    assert split_target("http://10.0.0.1:8080/a?b#c") == {"absolute": "http://10.0.0.1:8080/a?b#c"}


def test_rule23_https_target_is_absolute_form():
    """Rule 23: or 'https://'"""
    assert split_target("https://example.org/") == {"absolute": "https://example.org/"}
    assert split_target("https://example.org/a/b?c=d#e") == {"absolute": "https://example.org/a/b?c=d#e"}


def test_rule24_scheme_with_uppercase_letters_is_not_absolute_form():
    """Rule 24: (lowercase)"""
    for bad in ("HTTPS://example.org/", "Http://example.org/", "hTTp://h/"):
        with pytest.raises(ValueError):
            split_target(bad)


def test_rule25_target_without_colon_raises_value_error():
    """Rule 25: otherwise the target must be authority-form 'host:port' [...] any other target raises ValueError"""
    for bad in ("localhost", "example.org", "8080", "?q=1"):
        with pytest.raises(ValueError):
            split_target(bad)


def test_rule26_empty_host_raises_value_error():
    """Rule 26: with a non-empty host"""
    for bad in (":8080", ":0"):
        with pytest.raises(ValueError):
            split_target(bad)


def test_rule27_second_colon_raises_value_error():
    """Rule 27: without ':'"""
    for bad in ("a:b:80", "example.com:80:8080"):
        with pytest.raises(ValueError):
            split_target(bad)


def test_rule28_port_with_other_characters_raises_value_error():
    """Rule 28: a port made only of digits"""
    for bad in ("h:+80", "h:-5", "h:4_4", "h:8o"):
        with pytest.raises(ValueError):
            split_target(bad)


def test_rule29_port_above_65535_raises_value_error():
    """Rule 29: with a value from 0 to 65535"""
    for bad in ("localhost:65536", "h:70000", "h:4294967296"):
        with pytest.raises(ValueError):
            split_target(bad)


def test_rule30_authority_form_returns_host_and_integer_port():
    """Rule 30: returning {'host': host, 'port': int}"""
    assert split_target("proxy.internal:3128") == {"host": "proxy.internal", "port": 3128}
    assert split_target("h:7") == {"host": "h", "port": 7}
