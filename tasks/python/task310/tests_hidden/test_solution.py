import pytest

from src.solution import split_sentences


def test_worked_examples():
    assert split_sentences("Dr. Smith paid 3.50 dollars. He left! Did he? Yes.") == [
        "Dr. Smith paid 3.50 dollars.", "He left!", "Did he?", "Yes."]
    assert split_sentences("J. R. R. Tolkien wrote it. Really") == ["J. R. R. Tolkien wrote it.", "Really"]


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        split_sentences(None)


def test_empty_and_whitespace_only():
    assert split_sentences("") == []
    assert split_sentences("  \n ") == []


def test_runs_of_terminals_and_opening_quotes_after():
    assert split_sentences('What?! "Really." (Yes.)') == ["What?!", '"Really."', "(Yes.)"]


def test_decimal_numbers_and_digit_start_of_sentence():
    assert split_sentences("Pi is 3.14. 2 is prime.") == ["Pi is 3.14.", "2 is prime."]


def test_abbreviation_with_leading_quote_and_multi_dot_abbreviation():
    assert split_sentences('"Mr. Jones" left. Ok.') == ['"Mr. Jones" left.', "Ok."]
    assert split_sentences("Use tools, e.g. pliers. Fine.") == ["Use tools, e.g. pliers.", "Fine."]


def test_initial_at_end_of_text_is_kept():
    assert split_sentences("Signed, J.") == ["Signed, J."]
