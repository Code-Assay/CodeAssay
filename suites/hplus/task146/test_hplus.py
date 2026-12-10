from src.solution import wildcard_match


def test_rule01_pattern_must_cover_the_whole_text():
    """Rule 1: matches the ENTIRE text (fully anchored: both ends must align)"""
    assert wildcard_match("bc", "abcd") is False
    assert wildcard_match("ab", "abc") is False
    assert wildcard_match("bc", "abc") is False
    assert wildcard_match("b?d", "abcde") is False


def test_rule04_backslash_does_not_escape_a_wildcard():
    """Rule 4: There is no escaping [...] '*' and '?' are always wildcards even if you wanted them literal"""
    assert wildcard_match("\\*", "\\abc") is True
    assert wildcard_match("\\?", "\\z") is True
    assert wildcard_match("x\\?", "x?") is False


def test_rule05_square_brackets_are_ordinary_characters():
    """Rule 5: no character classes"""
    assert wildcard_match("[xy]", "x") is False
    assert wildcard_match("[xy]", "[xy]") is True
    assert wildcard_match("d[0-9]", "d7") is False


def test_rule07_letters_of_different_case_do_not_match():
    """Rule 7: Matching is case-sensitive"""
    assert wildcard_match("abc", "ABC") is False
    assert wildcard_match("R*d", "red") is False
    assert wildcard_match("?Q", "xq") is False


def test_rule10_single_star_matches_the_empty_string():
    """Rule 10: a pattern of just '*' matches any text including the empty string"""
    assert wildcard_match("*", "") is True
