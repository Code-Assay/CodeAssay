import pytest

from src.solution import title_case


def test_plain_words_are_capitalized_and_lowercased():
    assert title_case("hELLO wORLD") == "Hello World"


def test_small_words_at_edges_are_capitalized():
    assert title_case("a tale of the end of") == "A Tale of the End Of"
    assert title_case("the") == "The"


def test_acronyms_kept_but_single_uppercase_letter_is_a_word():
    assert title_case("NASA and FBI report") == "NASA and FBI Report"
    assert title_case("plan X or plan Y") == "Plan X or Plan Y"
    assert title_case("plan A") == "Plan A"
    assert title_case("plan a b") == "Plan a B"
    assert title_case("I am here") == "I Am Here"


def test_custom_small_words():
    assert title_case("war and peace", frozenset({"and"})) == "War and Peace"
    assert title_case("war and peace", frozenset()) == "War And Peace"


def test_leading_punctuation_skipped_when_capitalizing():
    assert title_case("(the) \"quoted\" word") == "(The) \"Quoted\" Word"
    assert title_case("...and more") == "...And More"


def test_mixed_case_acronym_with_digits():
    assert title_case("using HTML5 tags") == "Using HTML5 Tags"
    assert title_case("using html5 tags") == "Using Html5 Tags"
