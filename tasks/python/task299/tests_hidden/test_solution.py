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


def test_non_str_input_raises_type_error():
    with pytest.raises(TypeError):
        suffix_array(b"abc")
    with pytest.raises(TypeError):
        count_occurrences("abc", 5)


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


def test_count_occurrences_overlapping_and_absent():
    assert count_occurrences("aaaa", "aa") == 3
    assert count_occurrences("abcabc", "abc") == 2
    assert count_occurrences("abcabc", "abd") == 0
    assert count_occurrences("abc", "abcd") == 0
    assert count_occurrences("abc", "") == 0


def test_all_same_characters():
    assert suffix_array("aaaa") == [3, 2, 1, 0]
    assert lcp_array("aaaa", [3, 2, 1, 0]) == [0, 1, 2, 3]
    assert longest_repeated_substring("aaaa") == "aaa"
    assert count_occurrences("aaaa", "a") == 4


def test_unicode_text():
    assert suffix_array("héé") == [0, 2, 1]
    assert longest_repeated_substring("héé") == "é"
