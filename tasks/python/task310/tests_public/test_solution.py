import pytest

from src.solution import split_sentences


def test_simple_two_sentences_and_no_final_punctuation():
    assert split_sentences("One is here. Two is there") == ["One is here.", "Two is there"]


def test_lowercase_after_period_does_not_split():
    assert split_sentences("this is v1. beta only. Done.") == ["this is v1. beta only.", "Done."]


def test_closing_quotes_and_parentheses_stay_with_sentence():
    assert split_sentences('He said "Go." Then (left.) Now.') == ['He said "Go."', "Then (left.)", "Now."]


def test_custom_abbreviations_and_case_insensitive_match():
    assert split_sentences("See fig. 2. Next.", frozenset({"fig"})) == ["See fig. 2.", "Next."]
    assert split_sentences("See FIG. 2. Next.", frozenset({"fig"})) == ["See FIG. 2.", "Next."]
    assert split_sentences("See fig. 2. Next.", frozenset()) == ["See fig.", "2.", "Next."]


def test_whitespace_is_collapsed_inside_sentences():
    assert split_sentences("A   b\n c.  D e.") == ["A b c.", "D e."]


def test_terminal_at_end_without_space():
    assert split_sentences("Done.") == ["Done."]
    assert split_sentences("Done?!") == ["Done?!"]


def test_non_period_terminals_ignore_abbreviations_and_edge_positions():
    assert split_sentences("Ask Dr! Now.") == ["Ask Dr!", "Now."]
    assert split_sentences("Version 3.") == ["Version 3."]
    assert split_sentences("Done. ") == ["Done."]
    assert split_sentences("! Fire.") == ["!", "Fire."]
