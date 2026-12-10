import hashlib

import pytest

from src.solution import is_breached, sha1_prefix


def suffix_of(password):
    return hashlib.sha1(password.encode("utf-8")).hexdigest().upper()[5:]


def test_rule03_digest_is_taken_from_the_utf8_bytes():
    """Rule 3: of the UTF-8 encoding of `password`"""
    # SHA-1 of the UTF-8 bytes, computed with hashlib and with the shasum tool
    assert sha1_prefix("grüße") == ("CD56C", "B0AC45690731AFED77FF66655DFDF8576DA")
    assert sha1_prefix("señor-2024") == ("35C41", "4E96AA1A4E747FABA5BD6F5562455FFC758")
    assert sha1_prefix("пароль") == ("5670B", "4358AE287FE8E74C2FF6F6293F905409077")


def test_rule08_lookup_may_return_a_generator_or_an_iterator():
    """Rule 8: range_lookup returns an iterable of strings"""
    suffix = suffix_of("hunter2")

    def generator_lookup(prefix):
        yield "0" * 35 + ":4"
        yield suffix + ":17"

    assert is_breached("hunter2", generator_lookup) == 17
    assert is_breached("hunter2", lambda prefix: iter(["F" * 35 + ":2", suffix + ":8"])) == 8


def test_rule11_empty_count_raises_value_error():
    """Rule 11: COUNT is a string of one or more [...] digits"""
    suffix = suffix_of("hunter2")
    with pytest.raises(ValueError):
        is_breached("hunter2", lambda prefix: [suffix + ":"])
    with pytest.raises(ValueError):
        is_breached("hunter2", lambda prefix: ["A" * 35 + ":6", suffix + ":"])


def test_rule12_unicode_digits_in_count_raise_value_error():
    """Rule 12: ASCII decimal digits 0-9 (other Unicode digits are malformed)"""
    suffix = suffix_of("hunter2")
    # fullwidth digits, Devanagari digits, an ASCII digit followed by an Arabic-Indic digit
    for count in ("４２", "१७", "5٥"):
        with pytest.raises(ValueError):
            is_breached("hunter2", lambda prefix: [suffix + ":" + count])


def test_rule14_count_with_sign_or_underscore_raises_value_error():
    """Rule 14: or whose COUNT is not all decimal digits raises ValueError"""
    suffix = suffix_of("hunter2")
    for count in ("+5", "-5", "1_000", "3.0"):
        with pytest.raises(ValueError):
            is_breached("hunter2", lambda prefix: [suffix + ":" + count])


def test_rule19_no_matching_line_returns_zero():
    """Rule 19: and 0 when no line matches"""
    assert is_breached("hunter2", lambda prefix: []) == 0
    other = suffix_of("hunter3")
    assert is_breached("hunter2", lambda prefix: ["A" * 35 + ":8", other + ":15"]) == 0


def test_rule20_empty_password_raises_value_error():
    """Rule 20: An empty password raises ValueError"""
    with pytest.raises(ValueError):
        is_breached("", lambda prefix: [])
    with pytest.raises(ValueError):
        is_breached("", lambda prefix: [suffix_of("") + ":6"])


def test_rule21_empty_password_makes_no_lookup():
    """Rule 21: before any lookup"""
    calls = []

    def lookup(prefix):
        calls.append(prefix)
        return []

    with pytest.raises(ValueError):
        is_breached("", lookup)
    assert calls == []


def test_rule22_password_that_is_not_a_str_raises_type_error():
    """Rule 22: A password that is not a str raises TypeError"""
    for bad in (12345, b"hunter2", ["hunter2"], 3.5):
        with pytest.raises(TypeError):
            is_breached(bad, lambda prefix: [])


def test_rule23_exception_of_the_lookup_propagates_unchanged():
    """Rule 23: If range_lookup raises, the exception propagates unchanged"""

    class LookupDown(Exception):
        pass

    error = LookupDown("service down")

    def failing(prefix):
        raise error

    with pytest.raises(LookupDown) as info:
        is_breached("hunter2", failing)
    assert info.value is error

    def timing_out(prefix):
        raise TimeoutError("no answer")

    with pytest.raises(TimeoutError):
        is_breached("hunter2", timing_out)
