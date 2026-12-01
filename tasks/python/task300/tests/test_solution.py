import pytest

from src.solution import split_words


def test_worked_example():
    text = 'a "b c" d\\ e ' + "'f\\g'" + " # comment"
    assert split_words(text) == ["a", "b c", "d e", "f\\g"]


def test_plain_whitespace_splitting():
    assert split_words("one  two\tthree\nfour") == ["one", "two", "three", "four"]


def test_unterminated_quotes_raise_value_error():
    with pytest.raises(ValueError):
        split_words("a 'b")
    with pytest.raises(ValueError):
        split_words('a "b')


def test_empty_quotes_and_adjacent_pieces_join():
    assert split_words("'' \"\" a'b'c\"d\"e") == ["", "", "abcde"]


def test_single_quotes_are_fully_literal():
    assert split_words("'a \"b\" \\ c'") == ['a "b" \\ c']


def test_trailing_backslash_raises_value_error():
    with pytest.raises(ValueError):
        split_words("abc\\")


def test_double_quote_escapes():
    assert split_words('"a\\"b" "c\\\\d" "e\\nf"') == ['a"b', "c\\d", "e\\nf"]


def test_comment_rules():
    assert split_words("a # b c") == ["a"]
    assert split_words("a#b") == ["a#b"]
    assert split_words("'#x' \"#y\"") == ["#x", "#y"]
    assert split_words("# only\nafter") == ["after"]


def test_empty_and_whitespace_only():
    assert split_words("") == []
    assert split_words("   \n\t ") == []


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        split_words(b"a b")


def test_backslash_outside_quotes_escapes_any_character():
    assert split_words("a\\'b c\\#d \\\\e") == ["a'b", "c#d", "\\e"]


def test_newline_inside_quotes_is_kept():
    assert split_words("'a\nb' \"c\nd\"") == ["a\nb", "c\nd"]


def test_comment_skip_backslash_word_edges_and_quote_ending_in_backslash():
    assert split_words("# a\nb") == ["b"]
    assert split_words("a\\b") == ["ab"]
    assert split_words("\\a b") == ["a", "b"]
    with pytest.raises(ValueError):
        split_words('"abc\\')
    with pytest.raises(ValueError):
        split_words('"a\\"')
