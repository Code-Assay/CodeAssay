import pytest

from src.solution import find_rel, parse_link


def test_rule03_link_without_parameters():
    """Rule 3: followed by zero or more parameters"""
    links = parse_link("<https://example.org/only>")
    assert len(links) == 1
    assert links[0] == {"url": "https://example.org/only"}
    links = parse_link('<https://example.org/a>, <https://example.org/b>; rel="up"')
    assert len(links) == 2
    assert links[0] == {"url": "https://example.org/a"}


def test_rule17_text_before_the_first_semicolon_raises_value_error():
    """Rule 17: Any text between the closing angle bracket and the first semicolon other than whitespace raises ValueError"""
    for header in (
        '<https://example.org/a> extra; rel="next"',
        "<https://example.org/a>=1; type=t",
        '<https://example.org/a>"q"; rel=up',
    ):
        with pytest.raises(ValueError):
            parse_link(header)


def test_rule18_empty_header_returns_empty_list():
    """Rule 18: An empty [...] header returns []"""
    assert parse_link("") == []


def test_rule19_header_of_tabs_and_newlines_returns_empty_list():
    """Rule 19: or whitespace-only header returns []"""
    assert parse_link("\t") == []
    assert parse_link(" \n \t ") == []


def test_rule20_link_that_does_not_start_with_angle_bracket_raises_value_error():
    """Rule 20: A link that does not start with '<' [...] raises ValueError"""
    for header in (
        'x<https://example.org/a>; rel="next"',
        '<https://example.org/a>; rel="next", https://example.org/b>; rel="prev"',
    ):
        with pytest.raises(ValueError):
            parse_link(header)


def test_rule22_unbalanced_double_quote_raises_value_error():
    """Rule 22: an unbalanced double quote [...] raises ValueError"""
    for header in (
        '<https://example.org/a>; rel="next',
        '<https://example.org/a>; title="a"; type="b',
        '<https://example.org/a>; rel=next"',
    ):
        with pytest.raises(ValueError):
            parse_link(header)


def test_rule23_parameter_with_empty_name_raises_value_error():
    """Rule 23: or a parameter with an empty name raises ValueError"""
    for header in (
        '<https://example.org/a>; rel=next; ="x"',
        "<https://example.org/a>;  = y",
    ):
        with pytest.raises(ValueError):
            parse_link(header)


def test_rule25_find_rel_returns_the_first_of_several_matching_links():
    """Rule 25: the url of the first link"""
    header = (
        '<https://example.org/1>; rel="alternate", '
        '<https://example.org/2>; rel="alternate", '
        '<https://example.org/3>; rel="alternate"'
    )
    assert find_rel(header, "alternate") == "https://example.org/1"
    header = (
        '<https://example.org/a>; rel="up", '
        '<https://example.org/b>; rel="next", '
        '<https://example.org/c>; rel="next"'
    )
    assert find_rel(header, "next") == "https://example.org/b"


def test_rule26_find_rel_ignores_case_of_the_rel_in_the_header():
    """Rule 26: compared case-insensitively"""
    header = '<https://example.org/a>; rel="Start", <https://example.org/b>; rel="LICENSE"'
    assert find_rel(header, "start") == "https://example.org/a"
    assert find_rel(header, "License") == "https://example.org/b"


def test_rule27_find_rel_returns_none_when_no_link_matches():
    """Rule 27: or None"""
    header = '<https://example.org/a>; rel="up", <https://example.org/b>; title="next"'
    assert find_rel(header, "next") is None
    assert find_rel('<https://example.org/a>; type="text/html"', "up") is None
