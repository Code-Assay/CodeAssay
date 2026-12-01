# task310: Sentence Splitter

## Description

Implement split_sentences(text: str, abbreviations: frozenset[str] = frozenset({'mr', 'mrs', 'ms', 'dr', 'prof', 'sr', 'jr', 'st', 'vs', 'etc', 'e.g', 'i.e'})) -> list[str]. Scan the text left to right. A sentence ends at a run of one or more of the characters '.', '!' and '?', optionally followed by closing quotes or closing parentheses (any of " ' ) ]), when that run is followed by at least one whitespace character and then either the end of the text, an uppercase letter, a digit, or an opening quote or parenthesis (any of " ' ( [). A period does not end a sentence when the token immediately before it, lowercased and with any leading opening quotes or parentheses removed, is in abbreviations; when the period is between two digits (a decimal number); or when the token before it is a single uppercase letter (an initial). The final sentence ends at the end of the text even without terminal punctuation. Each sentence is stripped and its internal whitespace runs are collapsed to single spaces; empty sentences are dropped; empty or whitespace-only text returns []. Non-str input raises TypeError. Example: split_sentences('Dr. Smith paid 3.50 dollars. He left! Did he? Yes.') == ['Dr. Smith paid 3.50 dollars.', 'He left!', 'Did he?', 'Yes.'] and split_sentences('J. R. R. Tolkien wrote it. Really') == ['J. R. R. Tolkien wrote it.', 'Really'].

## Reference solution (src/solution.py)

```python
DEFAULT_ABBREVIATIONS = frozenset({"mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "vs", "etc", "e.g", "i.e"})
_TERMINALS = ".!?"
_CLOSERS = "\"')]"
_OPENERS = "\"'(["


def _token_before(text: str, index: int) -> str:
    start = index
    while start > 0 and not text[start - 1].isspace():
        start -= 1
    return text[start:index].lstrip(_OPENERS)


def _is_boundary(text: str, index: int, abbreviations) -> int | None:
    """Return the index just past the sentence end starting at a terminal, or None."""
    end = index
    while end < len(text) and text[end] in _TERMINALS:
        end += 1
    if text[index] == "." and end - index == 1:
        token = _token_before(text, index).lower()
        if token in abbreviations:
            return None
        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
            return None
        raw = _token_before(text, index)
        if len(raw) == 1 and raw.isupper():
            return None
    while end < len(text) and text[end] in _CLOSERS:
        end += 1
    if end >= len(text):
        return end
    if not text[end].isspace():
        return None
    after = end
    while after < len(text) and text[after].isspace():
        after += 1
    if after >= len(text) or text[after].isupper() or text[after].isdigit() or text[after] in _OPENERS:
        return end
    return None


def split_sentences(text: str, abbreviations=DEFAULT_ABBREVIATIONS) -> list:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    sentences = []
    start = 0
    i = 0
    while i < len(text):
        if text[i] in _TERMINALS:
            end = _is_boundary(text, i, abbreviations)
            if end is not None:
                sentences.append(text[start:end])
                start = end
                i = end
                continue
        i += 1
    sentences.append(text[start:])
    cleaned = [" ".join(s.split()) for s in sentences]
    return [s for s in cleaned if s]
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import split_sentences


def test_worked_examples():
    assert split_sentences("Dr. Smith paid 3.50 dollars. He left! Did he? Yes.") == [
        "Dr. Smith paid 3.50 dollars.", "He left!", "Did he?", "Yes."]
    assert split_sentences("J. R. R. Tolkien wrote it. Really") == ["J. R. R. Tolkien wrote it.", "Really"]


def test_simple_two_sentences_and_no_final_punctuation():
    assert split_sentences("One is here. Two is there") == ["One is here.", "Two is there"]


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        split_sentences(None)


def test_lowercase_after_period_does_not_split():
    assert split_sentences("this is v1. beta only. Done.") == ["this is v1. beta only.", "Done."]


def test_empty_and_whitespace_only():
    assert split_sentences("") == []
    assert split_sentences("  \n ") == []


def test_closing_quotes_and_parentheses_stay_with_sentence():
    assert split_sentences('He said "Go." Then (left.) Now.') == ['He said "Go."', "Then (left.)", "Now."]


def test_runs_of_terminals_and_opening_quotes_after():
    assert split_sentences('What?! "Really." (Yes.)') == ["What?!", '"Really."', "(Yes.)"]


def test_custom_abbreviations_and_case_insensitive_match():
    assert split_sentences("See fig. 2. Next.", frozenset({"fig"})) == ["See fig. 2.", "Next."]
    assert split_sentences("See FIG. 2. Next.", frozenset({"fig"})) == ["See FIG. 2.", "Next."]
    assert split_sentences("See fig. 2. Next.", frozenset()) == ["See fig.", "2.", "Next."]


def test_decimal_numbers_and_digit_start_of_sentence():
    assert split_sentences("Pi is 3.14. 2 is prime.") == ["Pi is 3.14.", "2 is prime."]


def test_whitespace_is_collapsed_inside_sentences():
    assert split_sentences("A   b\n c.  D e.") == ["A b c.", "D e."]


def test_abbreviation_with_leading_quote_and_multi_dot_abbreviation():
    assert split_sentences('"Mr. Jones" left. Ok.') == ['"Mr. Jones" left.', "Ok."]
    assert split_sentences("Use tools, e.g. pliers. Fine.") == ["Use tools, e.g. pliers.", "Fine."]


def test_terminal_at_end_without_space():
    assert split_sentences("Done.") == ["Done."]
    assert split_sentences("Done?!") == ["Done?!"]


def test_initial_at_end_of_text_is_kept():
    assert split_sentences("Signed, J.") == ["Signed, J."]


def test_non_period_terminals_ignore_abbreviations_and_edge_positions():
    assert split_sentences("Ask Dr! Now.") == ["Ask Dr!", "Now."]
    assert split_sentences("Version 3.") == ["Version 3."]
    assert split_sentences("Done. ") == ["Done."]
    assert split_sentences("! Fire.") == ["!", "Fire."]
```
