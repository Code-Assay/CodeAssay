import pytest

from src.solution import parse_accept_language


def test_rule08_whitespace_between_tag_and_semicolon_is_stripped():
    """Rule 8: Surrounding whitespace around [...] tags [...] is stripped"""
    assert parse_accept_language("pt-BR ;q=0.5,nl") == [("nl", 1.0), ("pt-br", 0.5)]
    assert parse_accept_language("da  ;q=0.2") == [("da", 0.2)]


def test_rule09_whitespace_before_the_q_parameter_is_stripped():
    """Rule 9: Surrounding whitespace around [...] the q-parameter is stripped"""
    assert parse_accept_language("es;  q=0.4") == [("es", 0.4)]
    assert parse_accept_language("it; q=0.7 ,ko") == [("ko", 1.0), ("it", 0.7)]


def test_rule13_wildcard_tag_is_kept():
    """Rule 13: the wildcard '*' is allowed and kept as '*'"""
    assert parse_accept_language("*") == [("*", 1.0)]
    assert parse_accept_language("*;q=0.5,da") == [("da", 1.0), ("*", 0.5)]


def test_rule16_q_value_that_is_no_number_raises():
    """Rule 16: its value must be a number [...] 'abc' are invalid -> ValueError"""
    for header in ("en;q=abc", "de;q=", "it;q=0.x"):
        with pytest.raises(ValueError):
            parse_accept_language(header)


def test_rule17_q_value_outside_zero_to_one_raises():
    """Rule 17: in the closed range 0..1"""
    for header in ("en;q=2", "en;q=1.001", "en;q=-0.5"):
        with pytest.raises(ValueError):
            parse_accept_language(header)


def test_rule21_entry_without_a_tag_raises():
    """Rule 21: An entry with an empty language tag [...] raises ValueError"""
    with pytest.raises(ValueError):
        parse_accept_language(";q=1")
    with pytest.raises(ValueError):
        parse_accept_language("fr,;q=0.2,de")


def test_rule23_two_parameters_in_one_entry_raise():
    """Rule 23: more than one ';' segment raises ValueError"""
    with pytest.raises(ValueError):
        parse_accept_language("en;q=0.5;q=0.7")
    with pytest.raises(ValueError):
        parse_accept_language("a;q=1;q=1,b")


def test_rule24_empty_header_returns_empty_list():
    """Rule 24: The empty [...] header returns []"""
    assert parse_accept_language("") == []


def test_rule25_header_of_whitespace_returns_empty_list():
    """Rule 25: whitespace-only header returns []"""
    assert parse_accept_language(" ") == []
    assert parse_accept_language(" \t ") == []


def test_rule26_worked_example():
    """Rule 26: Example: parse_accept_language('en-US,en;q=0.9,fr;q=0.8,de;q=0') -> [('en-us', 1.0), ('en', 0.9), ('fr', 0.8)]"""
    assert parse_accept_language("en-US,en;q=0.9,fr;q=0.8,de;q=0") == [("en-us", 1.0), ("en", 0.9), ("fr", 0.8)]
