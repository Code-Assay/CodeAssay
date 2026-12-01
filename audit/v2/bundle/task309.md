# task309: Damerau-Levenshtein Distance

## Description

Implement osa_distance(a: str, b: str) -> int, similarity(a: str, b: str) -> float, and closest(word: str, candidates: list[str], max_distance: int) -> list[str]. osa_distance is the optimal string alignment distance: the minimum number of single-character insertions, deletions, substitutions, and transpositions of two adjacent characters needed to turn a into b, under the restriction that no substring is edited more than once, so osa_distance('ca', 'abc') is 3 rather than the unrestricted Damerau value 2; compute it with the standard dynamic programming table that adds the transposition case when a[i-1] == b[j-2] and a[i-2] == b[j-1]. similarity returns 1 - distance / max(len(a), len(b)) rounded to 4 decimals, and 1.0 when both strings are empty. closest returns the candidates whose distance to word is at most max_distance, ordered by distance and then by their original position, without duplicates removed. Non-str inputs raise TypeError in every function, checked before anything else, so similarity([], []) and closest(None, [], 1) raise TypeError rather than returning a value; max_distance < 0 (or bool) raises ValueError. Example: osa_distance('kitten', 'sitting') == 3, osa_distance('abcd', 'acbd') == 1, osa_distance('ca', 'abc') == 3, similarity('kitten', 'sitting') == 0.5714, closest('helo', ['hello', 'help', 'halo', 'world'], 1) == ['hello', 'help', 'halo'].

## Reference solution (src/solution.py)

```python
def osa_distance(a: str, b: str) -> int:
    if not isinstance(a, str) or not isinstance(b, str):
        raise TypeError("inputs must be str")
    n, m = len(a), len(b)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[n][m]


def similarity(a: str, b: str) -> float:
    if not isinstance(a, str) or not isinstance(b, str):
        raise TypeError("inputs must be str")
    longest = max(len(a), len(b))
    if longest == 0:
        return 1.0
    return round(1 - osa_distance(a, b) / longest, 4)


def closest(word: str, candidates: list, max_distance: int) -> list:
    if isinstance(max_distance, bool) or not isinstance(max_distance, int) or max_distance < 0:
        raise ValueError("max_distance must be a non-negative int")
    if not isinstance(word, str) or not isinstance(candidates, list) or any(not isinstance(c, str) for c in candidates):
        raise TypeError("word must be a str and candidates a list of str")
    scored = []
    for index, candidate in enumerate(candidates):
        distance = osa_distance(word, candidate)
        if distance <= max_distance:
            scored.append((distance, index, candidate))
    scored.sort(key=lambda item: (item[0], item[1]))
    return [candidate for _, _, candidate in scored]
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import closest, osa_distance, similarity


def test_worked_examples():
    assert osa_distance("kitten", "sitting") == 3
    assert osa_distance("abcd", "acbd") == 1
    assert osa_distance("ca", "abc") == 3
    assert similarity("kitten", "sitting") == 0.5714
    assert closest("helo", ["hello", "help", "halo", "world"], 1) == ["hello", "help", "halo"]


def test_identical_and_empty_strings():
    assert osa_distance("abc", "abc") == 0
    assert osa_distance("", "abc") == 3
    assert osa_distance("abc", "") == 3
    assert osa_distance("", "") == 0


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        osa_distance("a", 1)
    with pytest.raises(TypeError):
        osa_distance(None, "a")


def test_transposition_counts_as_one():
    assert osa_distance("ab", "ba") == 1
    assert osa_distance("abcdef", "abdcef") == 1
    assert osa_distance("abcdef", "abdcfe") == 2


def test_similarity_edges():
    assert similarity("", "") == 1.0
    assert similarity("a", "") == 0.0
    assert similarity("abc", "abc") == 1.0
    assert similarity("ab", "ba") == 0.5


def test_negative_or_bool_max_distance_raises():
    with pytest.raises(ValueError):
        closest("a", ["a"], -1)
    with pytest.raises(ValueError):
        closest("a", ["a"], True)


def test_symmetry_and_osa_restriction_can_break_the_triangle_inequality():
    assert osa_distance("ca", "ac") == 1 and osa_distance("ac", "abc") == 1
    assert osa_distance("ca", "abc") == 3


def test_symmetry_and_triangle_inequality_on_the_sample_vocabulary():
    words = ["cat", "act", "tack", "", "ta", "ctaa"]
    for x in words:
        for y in words:
            assert osa_distance(x, y) == osa_distance(y, x)
            for z in words:
                assert osa_distance(x, z) <= osa_distance(x, y) + osa_distance(y, z)


def test_closest_orders_by_distance_then_position_and_keeps_duplicates():
    assert closest("abc", ["abd", "abc", "xbc", "abc", "zzz"], 1) == ["abc", "abc", "abd", "xbc"]
    assert closest("abc", ["zzz"], 0) == []
    assert closest("abc", [], 5) == []


def test_substitution_insertion_deletion_boundaries():
    assert osa_distance("abc", "abd") == 1
    assert osa_distance("abc", "abcd") == 1
    assert osa_distance("abcd", "abc") == 1
    assert osa_distance("abc", "xyz") == 3


def test_restricted_edit_examples():
    assert osa_distance("ca", "abc") == 3
    assert osa_distance("abc", "ca") == 3


def test_unicode_characters():
    assert osa_distance("café", "cafe") == 1
    assert osa_distance("naïve", "naive") == 1


def test_max_distance_zero_returns_exact_matches_only():
    assert closest("x", ["x", "y", "x"], 0) == ["x", "x"]


def test_sequence_input_is_rejected_and_repeated_characters_do_not_transpose():
    with pytest.raises(TypeError):
        osa_distance("ab", ["a", "b"])
    with pytest.raises(TypeError):
        osa_distance(["a", "b"], "ab")
    assert osa_distance("xxx", "x") == 2
    assert osa_distance("x", "xxx") == 2
    assert osa_distance("abab", "ab") == 2


def test_every_entry_point_validates_types_even_on_empty_input():
    with pytest.raises(TypeError):
        similarity([], [])
    with pytest.raises(TypeError):
        closest(None, [], 1)
    with pytest.raises(TypeError):
        closest("a", ["a", 3], 1)
```
