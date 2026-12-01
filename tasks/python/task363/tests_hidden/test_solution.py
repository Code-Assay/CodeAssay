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


def test_add_returns_false_for_duplicates_and_normalized_duplicates():
    s = TokenSet([])
    assert s.add("café") is True
    assert s.add("café") is False
    assert len(s) == 1


def test_remove():
    s = TokenSet(["a", "b", "a2"])
    assert s.remove("b") is True
    assert s.remove("b") is False
    assert len(s) == 2 and s.contains("a") and not s.contains("b")


def test_comparator_result_is_combined_not_short_circuited():
    seen = []

    def comparator(a, b):
        seen.append(a)
        return hmac.compare_digest(a, b)

    s = TokenSet(["p", "q"], comparator=comparator)
    seen.clear()
    s.contains("q")
    assert len(seen) == 2


def test_default_comparator_works_without_an_argument():
    s = TokenSet(["a"])
    assert s.contains("a") is True and s.contains("b") is False
    assert s.add("a") is False and s.remove("a") is True and len(s) == 0


def test_compare_tokens_accepts_empty_strings():
    assert compare_tokens("", "") is True
    assert compare_tokens("", "a") is False
