import pytest

from src.solution import is_breached, sha1_prefix

# Published SHA-1 of "password": 5BAA61E4C9B93F3F0682250B6CF8331B7EE68FD8
PREFIX = "5BAA6"
SUFFIX = "1E4C9B93F3F0682250B6CF8331B7EE68FD8"


def make_lookup(lines, calls):
    def lookup(prefix):
        calls.append(prefix)
        return list(lines)
    return lookup


def test_no_match_returns_zero():
    lookup = make_lookup(["0" * 35 + ":1", "F" * 35 + ":22"], [])
    assert is_breached("password", lookup) == 0


def test_empty_password_raises_before_lookup():
    calls = []
    with pytest.raises(ValueError):
        is_breached("", make_lookup([SUFFIX + ":1"], calls))
    assert calls == []


def test_malformed_count_raises_even_on_non_matching_line():
    with pytest.raises(ValueError):
        is_breached("password", make_lookup(["0" * 35 + ":many", SUFFIX + ":5"], []))
    with pytest.raises(ValueError):
        is_breached("password", make_lookup([SUFFIX + ":"], []))
    with pytest.raises(ValueError):
        is_breached("password", make_lookup([SUFFIX + "12"], []))


def test_lookup_exception_propagates():
    def boom(prefix):
        raise ConnectionError("offline")
    with pytest.raises(ConnectionError):
        is_breached("password", boom)


def test_non_str_password_raises_type_error():
    with pytest.raises(TypeError):
        sha1_prefix(b"password")
    with pytest.raises(TypeError):
        is_breached(None, lambda prefix: [])


def test_non_ascii_digits_in_count_are_malformed():
    calls = []
    lookup = make_lookup(["00000AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA:١٢"], calls)
    with pytest.raises(ValueError):
        is_breached("password", lookup)
