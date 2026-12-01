# task363: Constant-Time Token Set

## Description

Implement compare_tokens(a: str, b: str) -> bool and class TokenSet(tokens: list[str], comparator=hmac.compare_digest). Both normalize tokens with unicodedata.normalize('NFC', token) and encode them as UTF-8; compare_tokens returns hmac.compare_digest of the two encodings and raises TypeError for non-str input. TokenSet stores hashlib.sha256 digests of the normalized tokens in insertion order, never the tokens themselves. contains(token) -> bool computes the digest of the candidate and calls comparator(stored_digest, candidate_digest) once for every stored digest without stopping early, combining the results with a bitwise or of ints so that the number of comparator calls equals the number of stored tokens whether or not a match exists; add(token) appends when the token is not already present (a duplicate is ignored) and returns whether it was added; remove(token) -> bool removes the first matching digest; len(). Non-str tokens raise TypeError in every function; empty tokens raise ValueError in every TokenSet method, while compare_tokens accepts empty strings (compare_tokens('', '') is True). Example: s = TokenSet(['a', 'b'], comparator=counting_comparator); s.contains('a') is True and the comparator was called twice; s.contains('zzz') is False and it was called twice more; compare_tokens('e\u0301', '\u00e9') is True because both normalize to the same text.

## Reference solution (src/solution.py)

```python
import hashlib
import hmac
import unicodedata


def _encode(token) -> bytes:
    if not isinstance(token, str):
        raise TypeError("token must be a str")
    if not token:
        raise ValueError("token must not be empty")
    return unicodedata.normalize("NFC", token).encode("utf-8")


def compare_tokens(a: str, b: str) -> bool:
    if not isinstance(a, str) or not isinstance(b, str):
        raise TypeError("tokens must be str")
    return hmac.compare_digest(unicodedata.normalize("NFC", a).encode("utf-8"),
                               unicodedata.normalize("NFC", b).encode("utf-8"))


class TokenSet:
    """Membership over token digests with a comparator that runs for every entry."""

    def __init__(self, tokens: list, comparator=hmac.compare_digest) -> None:
        self._comparator = comparator
        self._digests: list = []
        for token in tokens:
            self.add(token)

    @staticmethod
    def _digest(token) -> bytes:
        return hashlib.sha256(_encode(token)).digest()

    def _matches(self, digest: bytes) -> list:
        return [int(bool(self._comparator(stored, digest))) for stored in self._digests]

    def contains(self, token) -> bool:
        found = 0
        for hit in self._matches(self._digest(token)):
            found |= hit
        return bool(found)

    def add(self, token) -> bool:
        digest = self._digest(token)
        if any(self._matches(digest)):
            return False
        self._digests.append(digest)
        return True

    def remove(self, token) -> bool:
        digest = self._digest(token)
        hits = self._matches(digest)
        for index, hit in enumerate(hits):
            if hit:
                del self._digests[index]
                return True
        return False

    def __len__(self) -> int:
        return len(self._digests)
```

## Full test suite (tests/test_solution.py)

```python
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
```
