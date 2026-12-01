# task299: Suffix Array and Longest Repeat

## Description

Implement suffix_array(text: str) -> list[int], lcp_array(text: str, sa: list[int]) -> list[int], longest_repeated_substring(text: str) -> str, and count_occurrences(text: str, pattern: str) -> int. suffix_array returns the starting indices of all suffixes of text sorted lexicographically, computed by prefix doubling: rank each suffix by its first character, then repeatedly sort the suffixes by the pair (rank[i], rank[i + k]) with rank -1 past the end and double k until all ranks are distinct; a 20,000 character input must finish within 2 seconds, so do not compare whole suffixes. lcp_array returns, for each position j >= 1 in sa, the length of the longest common prefix of the suffixes sa[j - 1] and sa[j], with lcp[0] = 0, computed with Kasai's algorithm in linear time. longest_repeated_substring returns the longest substring that occurs at least twice, choosing the leftmost occurrence among equally long candidates, or '' when no character repeats. count_occurrences returns how many times pattern occurs in text (overlapping occurrences count) using two binary searches over the suffix array; an empty pattern returns 0. Non-str input raises TypeError; an empty text returns [] from suffix_array and lcp_array, '' from longest_repeated_substring, and 0 from count_occurrences. Example: suffix_array('banana') == [5, 3, 1, 0, 4, 2], lcp_array('banana', that) == [0, 1, 3, 0, 0, 2], longest_repeated_substring('banana') == 'ana', and count_occurrences('banana', 'ana') == 2.

## Reference solution (src/solution.py)

```python
def _check(text) -> None:
    if not isinstance(text, str):
        raise TypeError("text must be a str")


def suffix_array(text: str) -> list:
    _check(text)
    n = len(text)
    if n == 0:
        return []
    rank = [ord(ch) for ch in text]
    sa = list(range(n))
    k = 1
    while True:
        key = lambda i: (rank[i], rank[i + k] if i + k < n else -1)  # noqa: E731
        sa.sort(key=key)
        new_rank = [0] * n
        for j in range(1, n):
            new_rank[sa[j]] = new_rank[sa[j - 1]] + (1 if key(sa[j]) != key(sa[j - 1]) else 0)
        rank = new_rank
        if rank[sa[-1]] == n - 1:
            break
        k *= 2
    return sa


def lcp_array(text: str, sa: list) -> list:
    _check(text)
    n = len(text)
    if n == 0:
        return []
    pos = [0] * n
    for i, s in enumerate(sa):
        pos[s] = i
    lcp = [0] * n
    h = 0
    for i in range(n):
        if pos[i] == 0:
            h = 0
            continue
        j = sa[pos[i] - 1]
        while i + h < n and j + h < n and text[i + h] == text[j + h]:
            h += 1
        lcp[pos[i]] = h
        if h:
            h -= 1
    return lcp


def longest_repeated_substring(text: str) -> str:
    _check(text)
    sa = suffix_array(text)
    lcp = lcp_array(text, sa)
    best_len, best_start = 0, 0
    for j in range(1, len(sa)):
        start = min(sa[j - 1], sa[j])
        if lcp[j] > best_len or (lcp[j] == best_len and lcp[j] and start < best_start):
            best_len, best_start = lcp[j], start
    return text[best_start:best_start + best_len]


def count_occurrences(text: str, pattern: str) -> int:
    _check(text)
    _check(pattern)
    if not pattern or not text:
        return 0
    sa = suffix_array(text)
    m = len(pattern)

    def first_at_least(target: str) -> int:
        lo, hi = 0, len(sa)
        while lo < hi:
            mid = (lo + hi) // 2
            if text[sa[mid]:sa[mid] + m] < target:
                lo = mid + 1
            else:
                hi = mid
        return lo

    lo = first_at_least(pattern)
    hi = lo
    top = len(sa)
    while hi < top:
        mid = (hi + top) // 2
        if text[sa[mid]:sa[mid] + m] == pattern:
            hi = mid + 1
        else:
            top = mid
    return hi - lo
```

## Full test suite (tests/test_solution.py)

```python
import random
import time

import pytest

from src.solution import count_occurrences, lcp_array, longest_repeated_substring, suffix_array


def test_worked_examples():
    sa = suffix_array("banana")
    assert sa == [5, 3, 1, 0, 4, 2]
    assert lcp_array("banana", sa) == [0, 1, 3, 0, 0, 2]
    assert longest_repeated_substring("banana") == "ana"
    assert count_occurrences("banana", "ana") == 2


def test_suffix_array_matches_naive_sort():
    rng = random.Random(1)
    for _ in range(30):
        text = "".join(rng.choice("ab") for _ in range(rng.randint(1, 40)))
        assert suffix_array(text) == sorted(range(len(text)), key=lambda i: text[i:])


def test_non_str_input_raises_type_error():
    with pytest.raises(TypeError):
        suffix_array(b"abc")
    with pytest.raises(TypeError):
        count_occurrences("abc", 5)


def test_empty_text_and_single_character():
    assert suffix_array("") == []
    assert lcp_array("", []) == []
    assert longest_repeated_substring("") == ""
    assert count_occurrences("", "a") == 0
    assert suffix_array("z") == [0]
    assert longest_repeated_substring("z") == ""


def test_lcp_matches_naive_computation():
    rng = random.Random(2)
    for _ in range(30):
        text = "".join(rng.choice("abc") for _ in range(rng.randint(2, 30)))
        sa = suffix_array(text)
        naive = [0]
        for j in range(1, len(sa)):
            a, b = text[sa[j - 1]:], text[sa[j]:]
            h = 0
            while h < min(len(a), len(b)) and a[h] == b[h]:
                h += 1
            naive.append(h)
        assert lcp_array(text, sa) == naive


def test_no_repeat_gives_empty_string():
    assert longest_repeated_substring("abcdefg") == ""


def test_count_occurrences_overlapping_and_absent():
    assert count_occurrences("aaaa", "aa") == 3
    assert count_occurrences("abcabc", "abc") == 2
    assert count_occurrences("abcabc", "abd") == 0
    assert count_occurrences("abc", "abcd") == 0
    assert count_occurrences("abc", "") == 0


def test_longest_repeat_prefers_leftmost_among_ties():
    assert longest_repeated_substring("xyxyabab") == "xy"
    assert longest_repeated_substring("abab") == "ab"


def test_all_same_characters():
    assert suffix_array("aaaa") == [3, 2, 1, 0]
    assert lcp_array("aaaa", [3, 2, 1, 0]) == [0, 1, 2, 3]
    assert longest_repeated_substring("aaaa") == "aaa"
    assert count_occurrences("aaaa", "a") == 4


def test_large_input_is_fast():
    rng = random.Random(3)
    text = "".join(rng.choice("acgt") for _ in range(20_000))
    start = time.perf_counter()
    sa = suffix_array(text)
    lcp = lcp_array(text, sa)
    assert time.perf_counter() - start < 2.0
    assert len(sa) == 20_000 and max(lcp) >= 5
    overlapping = sum(1 for i in range(len(text) - 3) if text[i:i + 4] == "acgt")
    assert count_occurrences(text, "acgt") == overlapping


def test_unicode_text():
    assert suffix_array("héé") == [0, 2, 1]
    assert longest_repeated_substring("héé") == "é"


def test_single_character_lcp_and_earliest_start_among_equal_repeats():
    assert lcp_array("a", suffix_array("a")) == [0]
    assert longest_repeated_substring("abcXabcYdefZdef") == "abc"
    assert longest_repeated_substring("defZdefXabcYabc") == "def"
```
