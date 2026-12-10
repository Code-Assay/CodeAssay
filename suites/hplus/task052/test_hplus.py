from src.solution import find_anagram_pairs


def test_rule02_pair_is_listed_once_when_a_word_repeats():
    """Rule 2: unique"""
    assert find_anagram_pairs(["listen", "silent", "listen"]).count(("listen", "silent")) == 1
    assert find_anagram_pairs(["dog", "god", "dog", "god"]).count(("dog", "god")) == 1


def test_rule03_identical_words_are_not_paired_with_themselves():
    """Rule 3: DISTINCT words [...] Identical words (e.g. duplicates in the input) are never paired with themselves"""
    assert ("stop", "stop") not in find_anagram_pairs(["stop", "pots", "stop"])
    assert find_anagram_pairs(["abc", "abc"]) == []
    assert find_anagram_pairs(["noon", "noon", "noon"]) == []


def test_rule05_words_that_differ_in_case_are_not_anagrams():
    '''Rule 5: Comparison is case-sensitive (characters must match exactly, so "Tea" and "eat" are not anagrams)'''
    assert find_anagram_pairs(["Listen", "silent"]) == []
    assert find_anagram_pairs(["dusty", "STUDY", "night"]) == []
    assert find_anagram_pairs(["Stop", "stop"]) == []
