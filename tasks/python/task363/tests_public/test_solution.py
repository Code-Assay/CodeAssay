import hashlib
import hmac

import pytest

from src.solution import TokenSet, compare_tokens


class Counting:
    def __init__(self):
        self.calls = 0

    def __call__(self, a, b):
        self.calls += 1
        return hmac.compare_digest(a, b)


def test_compare_tokens_basic():
    assert compare_tokens("abc", "abc") is True
    assert compare_tokens("abc", "abd") is False
    assert compare_tokens("abc", "abcd") is False


def test_stored_values_are_digests_not_tokens():
    seen = []

    def recording(stored, candidate):
        seen.append((stored, candidate))
        return hmac.compare_digest(stored, candidate)

    s = TokenSet(["secret"], comparator=recording)
    assert s.contains("secret") is True
    assert seen == [(hashlib.sha256(b"secret").digest(), hashlib.sha256(b"secret").digest())]
    assert b"secret" not in seen[0][0]


def test_comparator_called_for_every_entry_even_after_match():
    counter = Counting()
    s = TokenSet(["x", "y", "z"], comparator=counter)
    counter.calls = 0
    assert s.contains("x") is True
    assert counter.calls == 3


def test_empty_set_contains_nothing_and_calls_nothing():
    counter = Counting()
    s = TokenSet([], comparator=counter)
    assert s.contains("anything") is False
    assert counter.calls == 0
    assert len(s) == 0


def test_unicode_tokens_round_trip():
    s = TokenSet(["日本", "über"])
    assert s.contains("日本") and s.contains("über")
    assert len(s) == 2


def test_compare_tokens_rejects_a_single_non_str_argument():
    with pytest.raises(TypeError):
        compare_tokens(3, "abc")
    with pytest.raises(TypeError):
        compare_tokens("abc", b"abc")
