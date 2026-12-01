# task306: Title Case with Small Words

## Description

Implement title_case(text: str, small_words: frozenset[str] = frozenset({'a', 'an', 'and', 'as', 'at', 'but', 'by', 'for', 'in', 'of', 'on', 'or', 'the', 'to'})) -> str. The text is split on whitespace runs, which are collapsed to single spaces in the result; empty or whitespace-only text returns ''. Each word is transformed as follows. A word whose letters are all uppercase and that has at least two letters is kept as it is (an acronym). Otherwise the word is lowercased and then capitalized: the first letter of the word, skipping any leading non-letter characters such as quotes or parentheses, is uppercased. A word in small_words (compared lowercased) stays lowercase unless it is the first word, the last word, or follows a word that ends with a colon. A word containing hyphens is split on the hyphens and each part is treated as its own word for capitalization, small-word parts staying lowercase except the first part of the first word and the last part of the last word, then rejoined with hyphens. Non-str input raises TypeError. Example: title_case('the lord of the rings: a tale of NASA and the state-of-the-art') == 'The Lord of the Rings: A Tale of NASA and the State-of-the-Art' and title_case("'hello world'") == "'Hello World'".

## Reference solution (src/solution.py)

```python
DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})


def _is_acronym(word: str) -> bool:
    letters = [ch for ch in word if ch.isalpha()]
    return len(letters) >= 2 and all(ch.isupper() for ch in letters)


def _capitalize(word: str) -> str:
    chars = list(word.lower())
    for i, ch in enumerate(chars):
        if ch.isalpha():
            chars[i] = ch.upper()
            break
    return "".join(chars)


def _transform(part: str, small_words, force_cap: bool) -> str:
    if _is_acronym(part):
        return part
    if not force_cap and part.lower() in small_words:
        return part.lower()
    return _capitalize(part)


def title_case(text: str, small_words=DEFAULT_SMALL) -> str:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    words = text.split()
    if not words:
        return ""
    out = []
    for index, word in enumerate(words):
        first = index == 0
        last = index == len(words) - 1
        after_colon = index > 0 and words[index - 1].endswith(":")
        parts = word.split("-")
        rendered = []
        for p_index, part in enumerate(parts):
            force = (first and p_index == 0) or (last and p_index == len(parts) - 1) or (after_colon and p_index == 0)
            rendered.append(_transform(part, small_words, force) if part else part)
        out.append("-".join(rendered))
    return " ".join(out)
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import title_case


def test_worked_examples():
    assert title_case("the lord of the rings: a tale of NASA and the state-of-the-art") == (
        "The Lord of the Rings: A Tale of NASA and the State-of-the-Art")
    assert title_case("'hello world'") == "'Hello World'"


def test_plain_words_are_capitalized_and_lowercased():
    assert title_case("hELLO wORLD") == "Hello World"


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        title_case(None)


def test_small_words_at_edges_are_capitalized():
    assert title_case("a tale of the end of") == "A Tale of the End Of"
    assert title_case("the") == "The"


def test_whitespace_collapsed_and_empty_input():
    assert title_case("  many   spaces\there ") == "Many Spaces Here"
    assert title_case("") == ""
    assert title_case("   ") == ""


def test_acronyms_kept_but_single_uppercase_letter_is_a_word():
    assert title_case("NASA and FBI report") == "NASA and FBI Report"
    assert title_case("plan X or plan Y") == "Plan X or Plan Y"
    assert title_case("plan A") == "Plan A"
    assert title_case("plan a b") == "Plan a B"
    assert title_case("I am here") == "I Am Here"


def test_hyphenated_words_and_small_parts():
    assert title_case("mother-in-law of the year") == "Mother-in-Law of the Year"
    assert title_case("a well-to-do man") == "A Well-to-Do Man"


def test_custom_small_words():
    assert title_case("war and peace", frozenset({"and"})) == "War and Peace"
    assert title_case("war and peace", frozenset()) == "War And Peace"


def test_word_after_colon_is_capitalized_even_if_small():
    assert title_case("title: the sequel") == "Title: The Sequel"
    assert title_case("title; the sequel") == "Title; the Sequel"


def test_leading_punctuation_skipped_when_capitalizing():
    assert title_case("(the) \"quoted\" word") == "(The) \"Quoted\" Word"
    assert title_case("...and more") == "...And More"


def test_hyphen_edge_cases():
    assert title_case("-dash first- last-") == "-Dash First- Last-"
    assert title_case("x-y-z") == "X-Y-Z"


def test_mixed_case_acronym_with_digits():
    assert title_case("using HTML5 tags") == "Using HTML5 Tags"
    assert title_case("using html5 tags") == "Using Html5 Tags"


def test_two_letter_acronyms_are_kept():
    assert title_case("the US and UK") == "The US and UK"
    assert title_case("an IT job") == "An IT Job"
```
