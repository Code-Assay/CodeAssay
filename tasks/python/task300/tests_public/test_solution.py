import pytest

from src.solution import split_words


def test_plain_whitespace_splitting():
    assert split_words("one  two\tthree\nfour") == ["one", "two", "three", "four"]


def test_empty_quotes_and_adjacent_pieces_join():
    assert split_words("'' \"\" a'b'c\"d\"e") == ["", "", "abcde"]


def test_trailing_backslash_raises_value_error():
    with pytest.raises(ValueError):
        split_words("abc\\")


def test_comment_rules():
    assert split_words("a # b c") == ["a"]
    assert split_words("a#b") == ["a#b"]
    assert split_words("'#x' \"#y\"") == ["#x", "#y"]
    assert split_words("# only\nafter") == ["after"]


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        split_words(b"a b")


def test_newline_inside_quotes_is_kept():
    assert split_words("'a\nb' \"c\nd\"") == ["a\nb", "c\nd"]
