import pytest

from src.solution import find_rel, parse_link

PAGES = '<https://x/?page=2>; rel="next", <https://x/?page=9>; rel="last"'


def test_worked_examples():
    assert find_rel(PAGES, "last") == "https://x/?page=9"
    assert parse_link('<https://x/a>; rel="next prev"; title="a, b"') == [
        {"url": "https://x/a", "rel": ["next", "prev"], "title": "a, b"}
    ]


def test_missing_angle_brackets_raise_value_error():
    with pytest.raises(ValueError):
        parse_link('https://x/a; rel="next"')
    with pytest.raises(ValueError):
        parse_link('<https://x/a; rel="next"')


def test_comma_inside_url_does_not_split():
    assert parse_link("<https://x/a,b>; rel=next")[0]["url"] == "https://x/a,b"


def test_bare_parameter_and_unquoted_value():
    link = parse_link("<https://x/a>; crossorigin; type=text/css")[0]
    assert link["crossorigin"] is True
    assert link["type"] == "text/css"


def test_first_duplicate_parameter_wins_and_names_lowercased():
    link = parse_link('<https://x/a>; REL="a"; rel="b"')[0]
    assert link["rel"] == ["a"]


def test_whitespace_around_tokens_is_ignored():
    link = parse_link('  < https://x/a >  ;  rel = "next"  ')[0]
    assert link["url"] == " https://x/a "
    assert link["rel"] == ["next"]


def test_semicolon_inside_quoted_value_does_not_split():
    link = parse_link('<https://x/a>; title="a; b"; rel=next')[0]
    assert link["title"] == "a; b"
    assert link["rel"] == ["next"]


def test_empty_parameters_and_later_parameters_after_duplicate():
    link = parse_link('<https://x/a>; ; rel=next; rel=prev; title=""; type=t')[0]
    assert link["rel"] == ["next"]
    assert link["title"] == ""
    assert link["type"] == "t"
