from src.solution import count_occurrences, lcp_array, longest_repeated_substring, suffix_array


def test_rule06_leftmost_among_equally_long_repeats():
    """Rule 6: choosing the leftmost occurrence among equally long candidates"""
    assert longest_repeated_substring("zqzq-amam") == "zq"
    assert longest_repeated_substring("toto papa") == "to"
    assert longest_repeated_substring("mnmn kiki") == "mn"


def test_rule07_no_repeated_character_gives_empty_string():
    """Rule 7: or '' when no character repeats"""
    assert longest_repeated_substring("python") == ""
    assert longest_repeated_substring("x1y2") == ""


def test_rule12_suffix_array_of_empty_text():
    """Rule 12: an empty text returns [] from suffix_array"""
    assert suffix_array("") == []


def test_rule13_lcp_array_of_empty_text():
    """Rule 13: and lcp_array"""
    assert lcp_array("", []) == []


def test_rule14_longest_repeated_substring_of_empty_text():
    """Rule 14: '' from longest_repeated_substring"""
    assert longest_repeated_substring("") == ""


def test_rule15_count_occurrences_in_empty_text():
    """Rule 15: and 0 from count_occurrences"""
    assert count_occurrences("", "xyz") == 0
    assert count_occurrences("", "b") == 0
    assert count_occurrences("", "") == 0
