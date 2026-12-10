import pytest

from src.solution import parse_csv_line


def test_rule03_double_quote_as_delimiter_raises():
    """Rule 3: other than '"' (else raise ValueError)"""
    with pytest.raises(ValueError):
        parse_csv_line("x y z", delimiter='"')
    with pytest.raises(ValueError):
        parse_csv_line("", '"')


def test_rule09_character_after_closing_quote_raises():
    """Rule 9: After a closing quote the next character must be a delimiter or end-of-line, otherwise raise ValueError"""
    with pytest.raises(ValueError):
        parse_csv_line('"x"y,z')
    with pytest.raises(ValueError):
        parse_csv_line('p,"q" ,r')
    with pytest.raises(ValueError):
        parse_csv_line('"x",y', delimiter=";")


def test_rule12_whitespace_is_kept_in_every_field():
    """Rule 12: No trimming is done: all whitespace is preserved exactly"""
    assert parse_csv_line(" x\t,y  , z") == [" x\t", "y  ", " z"]
    assert parse_csv_line("   ") == ["   "]
    assert parse_csv_line("\tk ;m\t", delimiter=";") == ["\tk ", "m\t"]


def test_rule13_characters_outside_ascii():
    """Rule 13: matching is done on raw characters (Unicode-safe)"""
    # "naive" with a diaeresis, two CJK characters around a comma in quotes, a sharp s
    assert parse_csv_line('naïve,"日本,語",ß') == ["naïve", "日本,語", "ß"]
    # a fullwidth comma (U+FF0C) is another character than the delimiter ","
    assert parse_csv_line("ｘ，ｙ,z") == ["ｘ，ｙ", "z"]
    # a delimiter outside ASCII: the section sign
    assert parse_csv_line('α§"β§γ"§δ', delimiter="§") == ["α", "β§γ", "δ"]
