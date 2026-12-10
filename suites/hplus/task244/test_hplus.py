import pytest

from src.solution import matches, parse_etags


def test_rule08_star_header_parses_to_the_wildcard_pair():
    """Rule 8: and returns [(False, '*')] for '*'"""
    assert parse_etags("*") == [(False, "*")]


def test_rule09_comma_inside_the_quotes_belongs_to_the_tag():
    """Rule 9: A comma inside the quotes is part of the opaque text"""
    assert parse_etags('"v1,gzip"') == [(False, "v1,gzip")]
    assert parse_etags('"x,y,z", W/"p,q"') == [(False, "x,y,z"), (True, "p,q")]
    assert parse_etags('","') == [(False, ",")]


def test_rule11_empty_header_raises_value_error():
    """Rule 11: It raises ValueError for an empty header"""
    with pytest.raises(ValueError):
        parse_etags("")


def test_rule14_prefix_other_than_the_weak_marker_raises_value_error():
    """Rule 14: It raises ValueError for [...] a prefix other than 'W/'"""
    for bad in ('X/"a"', 'w"a"', 'weak/"a"', '"a", V/"b"'):
        with pytest.raises(ValueError):
            parse_etags(bad)


def test_rule15_star_among_tags_raises_value_error():
    """Rule 15: It raises ValueError for [...] or '*' mixed with tags"""
    for bad in ('"a", *', '"a", *, "b"', 'W/"a", *'):
        with pytest.raises(ValueError):
            parse_etags(bad)


def test_rule19_strong_comparison_needs_equal_opaque_parts():
    """Rule 19: With strong True, two tags match only when [...] their opaque parts are equal"""
    assert matches('"a"', '"b"', strong=True) is False
    assert matches('"v1", "v2"', '"v3"', strong=True) is False
    assert matches('""', '"a"', strong=True) is False
