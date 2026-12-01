# task233: Breached Password Prefix Check

## Description

In src/solution.py implement the k-anonymity range check used by password breach APIs, using only the Python standard library (hashlib). `sha1_prefix(password: str) -> tuple[str, str]` computes the SHA-1 hex digest of the UTF-8 encoding of `password`, converts it to uppercase, and returns (the first 5 characters, the remaining 35 characters). `is_breached(password: str, range_lookup) -> int` calls range_lookup(prefix) exactly once with the 5 character prefix as its only argument; the full hash and the suffix must never be passed to range_lookup. range_lookup returns an iterable of strings; each string is stripped of leading and trailing whitespace, blank strings are skipped, and every remaining line must have the form "SUFFIX:COUNT" where COUNT is a string of one or more ASCII decimal digits 0-9 (other Unicode digits are malformed). A line with no ":" or whose COUNT is not all decimal digits raises ValueError, even when it is not the matching line. The function returns int(COUNT) of the first line whose SUFFIX equals the password's suffix when both are compared in uppercase, and 0 when no line matches. An empty password raises ValueError before any lookup. A password that is not a str raises TypeError. If range_lookup raises, the exception propagates unchanged. Example: sha1_prefix("password") returns ("5BAA6", "1E4C9B93F3F0682250B6CF8331B7EE68FD8"), and with a range_lookup that returns ["1E4C9B93F3F0682250B6CF8331B7EE68FD8:3861493", "00000000000000000000000000000000000:1"] is_breached("password", range_lookup) returns 3861493.

## Reference solution (src/solution.py)

```python
"""k-anonymity password breach check over SHA-1 prefixes."""

import hashlib


def sha1_prefix(password: str) -> tuple:
    if not isinstance(password, str):
        raise TypeError("password must be str")
    digest = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
    return digest[:5], digest[5:]


def _parse_line(line: str) -> tuple:
    if ":" not in line:
        raise ValueError("malformed range line: " + line)
    suffix, count = line.split(":", 1)
    if not count.isdigit() or not count.isascii():
        raise ValueError("malformed count: " + count)
    return suffix.upper(), int(count)


def is_breached(password: str, range_lookup) -> int:
    if not isinstance(password, str):
        raise TypeError("password must be str")
    if password == "":
        raise ValueError("password must not be empty")
    prefix, suffix = sha1_prefix(password)
    result = 0
    found = False
    for raw in range_lookup(prefix):
        line = raw.strip()
        if not line:
            continue
        line_suffix, count = _parse_line(line)
        if not found and line_suffix == suffix:
            result = count
            found = True
    return result
```

## Full test suite (tests/test_solution.py)

```python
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
```
