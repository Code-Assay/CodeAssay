import random
import time

import pytest

from src.solution import count_occurrences, lcp_array, longest_repeated_substring, suffix_array


def test_suffix_array_matches_naive_sort():
    rng = random.Random(1)
    for _ in range(30):
        text = "".join(rng.choice("ab") for _ in range(rng.randint(1, 40)))
        assert suffix_array(text) == sorted(range(len(text)), key=lambda i: text[i:])


def test_empty_text_and_single_character():
    assert suffix_array("") == []
    assert lcp_array("", []) == []
    assert longest_repeated_substring("") == ""
    assert count_occurrences("", "a") == 0
    assert suffix_array("z") == [0]
    assert longest_repeated_substring("z") == ""


def test_no_repeat_gives_empty_string():
    assert longest_repeated_substring("abcdefg") == ""


def test_longest_repeat_prefers_leftmost_among_ties():
    assert longest_repeated_substring("xyxyabab") == "xy"
    assert longest_repeated_substring("abab") == "ab"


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


def test_single_character_lcp_and_earliest_start_among_equal_repeats():
    assert lcp_array("a", suffix_array("a")) == [0]
    assert longest_repeated_substring("abcXabcYdefZdef") == "abc"
    assert longest_repeated_substring("defZdefXabcYabc") == "def"
