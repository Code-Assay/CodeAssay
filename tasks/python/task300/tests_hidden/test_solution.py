import pytest

from src.solution import split_words


def test_worked_example():
    text = 'a "b c" d\\ e ' + "'f\\g'" + " # comment"
    assert split_words(text) == ["a", "b c", "d e", "f\\g"]


def test_unterminated_quotes_raise_value_error():
    with pytest.raises(ValueError):
        split_words("a 'b")
    with pytest.raises(ValueError):
        split_words('a "b')


def test_single_quotes_are_fully_literal():
    assert split_words("'a \"b\" \\ c'") == ['a "b" \\ c']


def test_double_quote_escapes():
    assert split_words('"a\\"b" "c\\\\d" "e\\nf"') == ['a"b', "c\\d", "e\\nf"]


def test_empty_and_whitespace_only():
    assert split_words("") == []
    assert split_words("   \n\t ") == []


def test_backslash_outside_quotes_escapes_any_character():
    assert split_words("a\\'b c\\#d \\\\e") == ["a'b", "c#d", "\\e"]


def test_comment_skip_backslash_word_edges_and_quote_ending_in_backslash():
    assert split_words("# a\nb") == ["b"]
    assert split_words("a\\b") == ["ab"]
    assert split_words("\\a b") == ["a", "b"]
    with pytest.raises(ValueError):
        split_words('"abc\\')
    with pytest.raises(ValueError):
        split_words('"a\\"')
