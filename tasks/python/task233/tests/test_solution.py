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


def test_example_from_description():
    assert sha1_prefix("password") == (PREFIX, SUFFIX)
    lookup = make_lookup([SUFFIX + ":3861493", "0" * 35 + ":1"], [])
    assert is_breached("password", lookup) == 3861493


def test_no_match_returns_zero():
    lookup = make_lookup(["0" * 35 + ":1", "F" * 35 + ":22"], [])
    assert is_breached("password", lookup) == 0


def test_only_five_char_prefix_is_passed():
    calls = []
    is_breached("password", make_lookup([], calls))
    assert calls == [PREFIX]
    assert len(calls[0]) == 5


def test_empty_password_raises_before_lookup():
    calls = []
    with pytest.raises(ValueError):
        is_breached("", make_lookup([SUFFIX + ":1"], calls))
    assert calls == []


def test_suffix_match_is_case_insensitive():
    lookup = make_lookup([SUFFIX.lower() + ":7"], [])
    assert is_breached("password", lookup) == 7


def test_malformed_count_raises_even_on_non_matching_line():
    with pytest.raises(ValueError):
        is_breached("password", make_lookup(["0" * 35 + ":many", SUFFIX + ":5"], []))
    with pytest.raises(ValueError):
        is_breached("password", make_lookup([SUFFIX + ":"], []))
    with pytest.raises(ValueError):
        is_breached("password", make_lookup([SUFFIX + "12"], []))


def test_whitespace_and_blank_lines_are_tolerated():
    lookup = make_lookup(["\r\n", "  " + SUFFIX + ":12\r\n", ""], [])
    assert is_breached("password", lookup) == 12


def test_lookup_exception_propagates():
    def boom(prefix):
        raise ConnectionError("offline")
    with pytest.raises(ConnectionError):
        is_breached("password", boom)


def test_first_matching_line_wins_and_prefix_is_uppercase_hex():
    lookup = make_lookup([SUFFIX + ":2", SUFFIX + ":9"], [])
    assert is_breached("password", lookup) == 2
    p, s = sha1_prefix("Passw0rd!")
    assert len(p) == 5 and len(s) == 35
    assert (p + s) == (p + s).upper()
    assert all(c in "0123456789ABCDEF" for c in p + s)


def test_non_str_password_raises_type_error():
    with pytest.raises(TypeError):
        sha1_prefix(b"password")
    with pytest.raises(TypeError):
        is_breached(None, lambda prefix: [])


def test_unicode_password_uses_utf8():
    p, s = sha1_prefix("pässword")
    lookup = make_lookup([s + ":4"], [])
    assert is_breached("pässword", lookup) == 4
    assert (p, s) != sha1_prefix("password")


def test_non_ascii_digits_in_count_are_malformed():
    calls = []
    lookup = make_lookup(["00000AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA:١٢"], calls)
    with pytest.raises(ValueError):
        is_breached("password", lookup)


def test_malformed_line_after_the_matching_line_still_raises():
    prefix, suffix = sha1_prefix("password")
    lines = [suffix + ":3", "not a range line"]
    with pytest.raises(ValueError):
        is_breached("password", lambda p: lines)
