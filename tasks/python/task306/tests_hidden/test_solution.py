import pytest

from src.solution import title_case


def test_worked_examples():
    assert title_case("the lord of the rings: a tale of NASA and the state-of-the-art") == (
        "The Lord of the Rings: A Tale of NASA and the State-of-the-Art")
    assert title_case("'hello world'") == "'Hello World'"


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        title_case(None)


def test_whitespace_collapsed_and_empty_input():
    assert title_case("  many   spaces\there ") == "Many Spaces Here"
    assert title_case("") == ""
    assert title_case("   ") == ""


def test_hyphenated_words_and_small_parts():
    assert title_case("mother-in-law of the year") == "Mother-in-Law of the Year"
    assert title_case("a well-to-do man") == "A Well-to-Do Man"


def test_word_after_colon_is_capitalized_even_if_small():
    assert title_case("title: the sequel") == "Title: The Sequel"
    assert title_case("title; the sequel") == "Title; the Sequel"


def test_hyphen_edge_cases():
    assert title_case("-dash first- last-") == "-Dash First- Last-"
    assert title_case("x-y-z") == "X-Y-Z"


def test_two_letter_acronyms_are_kept():
    assert title_case("the US and UK") == "The US and UK"
    assert title_case("an IT job") == "An IT Job"
