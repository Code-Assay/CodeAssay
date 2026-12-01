import pytest

from src.solution import parse_request_line, split_target


def test_connect_with_authority_form_target():
    line = b"CONNECT example.com:443 HTTP/1.1\r\n"
    parsed = parse_request_line(line)
    assert parsed == {"method": "CONNECT", "target": "example.com:443", "version": "HTTP/1.1"}
    assert split_target(parsed["target"]) == {"host": "example.com", "port": 443}


def test_origin_form_without_query_or_fragment():
    assert split_target("/") == {"path": "/", "query": "", "fragment": ""}
    assert split_target("/a/b") == {"path": "/a/b", "query": "", "fragment": ""}
    assert split_target("/a#f") == {"path": "/a", "query": "", "fragment": "f"}


def test_asterisk_and_absolute_forms():
    assert split_target("*") == {"asterisk": True}
    assert split_target("http://h/p?q#f") == {"absolute": "http://h/p?q#f"}
    assert split_target("https://h:8443/") == {"absolute": "https://h:8443/"}


def test_version_must_be_1_0_or_1_1():
    assert parse_request_line(b"GET / HTTP/1.0\r\n")["version"] == "HTTP/1.0"
    for bad in (b"GET / HTTP/2.0\r\n", b"GET / HTTP/1.2\r\n", b"GET / http/1.1\r\n", b"GET / HTTP/1\r\n", b"GET / HTTP/1.1.1\r\n"):
        with pytest.raises(ValueError):
            parse_request_line(bad)


def test_port_boundaries_in_authority_form():
    assert split_target("h:0") == {"host": "h", "port": 0}
    assert split_target("h:65535") == {"host": "h", "port": 65535}
    with pytest.raises(ValueError):
        split_target("h:65536")
    with pytest.raises(ValueError):
        split_target("h:")
    with pytest.raises(ValueError):
        split_target(":80")


def test_fragment_may_contain_question_mark():
    assert split_target("/p#f?x") == {"path": "/p", "query": "", "fragment": "f?x"}
    assert split_target("/p?a=1&b=2#s#t") == {"path": "/p", "query": "a=1&b=2", "fragment": "s#t"}
    assert split_target("/p?a?b") == {"path": "/p", "query": "a?b", "fragment": ""}


def test_unclassifiable_targets_raise_value_error():
    for bad in ("HTTP://x", "ftp://x", "host", "host:abc", "host:1:2", "", "host:-1", "h:1 "):
        with pytest.raises(ValueError):
            split_target(bad)
