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


def test_worked_example():
    counter = Counting()
    s = TokenSet(["a", "b"], comparator=counter)
    counter.calls = 0
    assert s.contains("a") is True
    assert counter.calls == 2
    assert s.contains("zzz") is False
    assert counter.calls == 4
    assert compare_tokens("é", "é") is True


def test_compare_tokens_basic():
    assert compare_tokens("abc", "abc") is True
    assert compare_tokens("abc", "abd") is False
    assert compare_tokens("abc", "abcd") is False


def test_non_str_and_empty_tokens_raise():
    with pytest.raises(TypeError):
        compare_tokens("a", 1)
    s = TokenSet([])
    with pytest.raises(TypeError):
        s.add(b"x")
    with pytest.raises(ValueError):
        s.add("")
    with pytest.raises(ValueError):
        s.contains("")
    with pytest.raises(TypeError):
        TokenSet([None])


def test_stored_values_are_digests_not_tokens():
    seen = []

    def recording(stored, candidate):
        seen.append((stored, candidate))
        return hmac.compare_digest(stored, candidate)

    s = TokenSet(["secret"], comparator=recording)
    assert s.contains("secret") is True
    assert seen == [(hashlib.sha256(b"secret").digest(), hashlib.sha256(b"secret").digest())]
    assert b"secret" not in seen[0][0]


def test_add_returns_false_for_duplicates_and_normalized_duplicates():
    s = TokenSet([])
    assert s.add("café") is True
    assert s.add("café") is False
    assert len(s) == 1


def test_comparator_called_for_every_entry_even_after_match():
    counter = Counting()
    s = TokenSet(["x", "y", "z"], comparator=counter)
    counter.calls = 0
    assert s.contains("x") is True
    assert counter.calls == 3


def test_remove():
    s = TokenSet(["a", "b", "a2"])
    assert s.remove("b") is True
    assert s.remove("b") is False
    assert len(s) == 2 and s.contains("a") and not s.contains("b")


def test_empty_set_contains_nothing_and_calls_nothing():
    counter = Counting()
    s = TokenSet([], comparator=counter)
    assert s.contains("anything") is False
    assert counter.calls == 0
    assert len(s) == 0


def test_comparator_result_is_combined_not_short_circuited():
    seen = []

    def comparator(a, b):
        seen.append(a)
        return hmac.compare_digest(a, b)

    s = TokenSet(["p", "q"], comparator=comparator)
    seen.clear()
    s.contains("q")
    assert len(seen) == 2


def test_unicode_tokens_round_trip():
    s = TokenSet(["日本", "über"])
    assert s.contains("日本") and s.contains("über")
    assert len(s) == 2


def test_default_comparator_works_without_an_argument():
    s = TokenSet(["a"])
    assert s.contains("a") is True and s.contains("b") is False
    assert s.add("a") is False and s.remove("a") is True and len(s) == 0


def test_compare_tokens_rejects_a_single_non_str_argument():
    with pytest.raises(TypeError):
        compare_tokens(3, "abc")
    with pytest.raises(TypeError):
        compare_tokens("abc", b"abc")


def test_compare_tokens_accepts_empty_strings():
    assert compare_tokens("", "") is True
    assert compare_tokens("", "a") is False
